"""API de données dynamiques — jeux API-first et requêtes tabulaires."""

from __future__ import annotations

import csv
import io
import json
from typing import Any

import httpx
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.services import dataset_service as ds_service
from app.services import organization_service as org_service
from app.services.resource_service import get_published_dataset, preview_resource_content
from app.services.storage_service import download_object_bytes

VIRTUAL_CATALOG_SLUGS = {
    "catalogue-organisations": "organizations",
    "catalogue-thematiques": "themes",
    "catalogue-datasets": "datasets",
}


async def _virtual_catalog(
    db: AsyncSession, kind: str, page: int, page_size: int
) -> dict[str, Any]:
    if kind == "organizations":
        orgs, total = await org_service.list_organizations(db, page, page_size)
        items = [org_service.serialize_org(o) for o in orgs]
        columns = ["id", "name", "slug", "org_type", "dataset_count"]
        rows = [
            {
                "id": str(item.id),
                "name": item.name,
                "slug": item.slug,
                "org_type": item.org_type,
                "dataset_count": item.dataset_count,
            }
            for item in items
        ]
        return {"items": rows, "total": total, "columns": columns}

    if kind == "themes":
        themes = await ds_service.list_themes(db)
        total = len(themes)
        start = (page - 1) * page_size
        chunk = themes[start : start + page_size]
        items = [{"id": t.id, "name": t.name, "slug": t.slug, "description": t.description} for t in chunk]
        return {"items": items, "total": total, "columns": ["id", "name", "slug", "description"]}

    datasets, total = await ds_service.list_datasets(
        db,
        page,
        page_size,
        status="published",
        user=None,
        scope_mine=False,
        is_platform_admin=False,
    )
    items = []
    for d in datasets:
        serialized = ds_service.serialize_dataset(d)
        items.append(
            {
                "id": str(serialized.id),
                "slug": serialized.slug,
                "title": serialized.title,
                "organization": serialized.organization_name,
                "updated_at": serialized.updated_at.isoformat() if serialized.updated_at else None,
            }
        )
    return {"items": items, "total": total, "columns": ["id", "slug", "title", "organization", "updated_at"]}


def _apply_filters(rows: list[dict], filters: dict[str, str]) -> list[dict]:
    if not filters:
        return rows
    result = []
    for row in rows:
        match = all(str(row.get(col, "")).lower() == val.lower() for col, val in filters.items())
        if match:
            result.append(row)
    return result


def _paginate(items: list[dict], page: int, page_size: int) -> tuple[list[dict], int]:
    total = len(items)
    start = (page - 1) * page_size
    return items[start : start + page_size], total


async def _load_tabular_rows(dataset, resource) -> tuple[list[dict], list[str]]:
    if resource.resource_type == "api" and resource.external_url:
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            response = await client.get(resource.external_url)
            if response.status_code >= 400:
                raise HTTPException(status_code=502, detail="API distante indisponible")
            content = response.content
    elif resource.resource_type == "url" and resource.external_url:
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            response = await client.get(resource.external_url)
            content = response.content
    elif resource.storage_url:
        content = download_object_bytes(resource.storage_url)
    else:
        raise HTTPException(status_code=404, detail="Aucune source de données API")

    preview = preview_resource_content(content, resource.format, limit=10000)
    if preview.get("type") == "table":
        headers = preview["headers"]
        rows = [dict(zip(headers, row, strict=False)) for row in preview["rows"]]
        return rows, headers
    if preview.get("type") == "json":
        data = preview.get("data")
        if isinstance(data, list) and data and isinstance(data[0], dict):
            headers = list(data[0].keys())
            return data, headers
        return [{"value": data}], ["value"]
    raise HTTPException(status_code=400, detail="Format non queryable via API")


async def query_dataset_data(
    db: AsyncSession,
    slug: str,
    page: int = 1,
    page_size: int = 50,
    filters: dict[str, str] | None = None,
) -> dict[str, Any]:
    filters = filters or {}

    if slug in VIRTUAL_CATALOG_SLUGS:
        result = await _virtual_catalog(db, VIRTUAL_CATALOG_SLUGS[slug], page, page_size)
        filtered = _apply_filters(result["items"], filters)
        items, total = _paginate(filtered, page, page_size)
        return {
            "items": items,
            "total": total if filters else result["total"],
            "page": page,
            "page_size": page_size,
            "columns": result.get("columns"),
        }

    dataset = await get_published_dataset(db, slug)
    resource = None
    for r in dataset.resources or []:
        if r.format.lower() in ("csv", "json") or r.resource_type == "api":
            resource = r
            break
    if resource is None:
        raise HTTPException(
            status_code=404,
            detail="Ce jeu ne propose pas d'accès API de données. "
            "Formats supportés : CSV, JSON ou ressource type api.",
        )

    rows, columns = await _load_tabular_rows(dataset, resource)
    rows = _apply_filters(rows, filters)
    items, total = _paginate(rows, page, page_size)
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "columns": columns,
    }
