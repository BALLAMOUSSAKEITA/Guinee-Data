import csv
import io
import json
import uuid

import httpx
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.rate_limit import InMemoryRateLimiter
from app.models import Dataset, DownloadEvent, Resource, ResourceVersion
from app.schemas.dataset import DatasetStatus
from app.services.storage_service import (
    download_object_bytes,
    generate_presigned_download_url,
)

_view_limiter = InMemoryRateLimiter()
VIEW_WINDOW_SECONDS = 86400  # 24 h


async def get_published_dataset(db: AsyncSession, slug: str) -> Dataset:
    from app.services.dataset_service import _get_dataset_by_slug

    dataset = await _get_dataset_by_slug(db, slug)
    if dataset is None or dataset.status != DatasetStatus.PUBLISHED.value:
        raise HTTPException(status_code=404, detail="Jeu de données introuvable")
    return dataset


async def _get_resource(
    db: AsyncSession, slug: str, resource_id: uuid.UUID
) -> tuple[Dataset, Resource]:
    dataset = await get_published_dataset(db, slug)
    resource = await db.get(Resource, resource_id)
    if resource is None or resource.dataset_id != dataset.id:
        raise HTTPException(status_code=404, detail="Ressource introuvable")
    return dataset, resource


async def record_view(db: AsyncSession, slug: str, viewer_key: str, ip: str | None = None) -> int:
    key = f"view:{slug}:{viewer_key}"
    if _view_limiter.is_allowed(key, limit=1, window_seconds=VIEW_WINDOW_SECONDS):
        dataset = await get_published_dataset(db, slug)
        dataset.view_count += 1
        from app.services.analytics_service import track_event, EVENT_VIEW

        await track_event(db, EVENT_VIEW, {"dataset_slug": slug}, ip, commit=False)
        await db.commit()
        await db.refresh(dataset)
        return dataset.view_count
    dataset = await get_published_dataset(db, slug)
    return dataset.view_count


async def get_download_url(
    db: AsyncSession,
    slug: str,
    resource_id: uuid.UUID,
    version_id: uuid.UUID | None = None,
    ip: str | None = None,
) -> tuple[str, str]:
    dataset, resource = await _get_resource(db, slug, resource_id)

    if version_id:
        version = await db.scalar(
            select(ResourceVersion).where(
                ResourceVersion.id == version_id,
                ResourceVersion.resource_id == resource_id,
            )
        )
        if version is None:
            raise HTTPException(status_code=404, detail="Version introuvable")
        url = generate_presigned_download_url(version.storage_url)
        filename = f"{resource.title}-v{version.version_number}.{resource.format}"
        dataset.download_count += 1
        db.add(DownloadEvent(dataset_id=dataset.id))
        from app.services.analytics_service import track_event, EVENT_DOWNLOAD

        await track_event(
            db,
            EVENT_DOWNLOAD,
            {"dataset_slug": slug, "resource_id": str(resource_id), "version_id": str(version_id)},
            ip,
            commit=False,
        )
        await db.commit()
        return url, filename

    if resource.resource_type == "url" and resource.external_url:
        dataset.download_count += 1
        db.add(DownloadEvent(dataset_id=dataset.id))
        from app.services.analytics_service import track_event, EVENT_DOWNLOAD

        await track_event(db, EVENT_DOWNLOAD, {"dataset_slug": slug, "resource_id": str(resource_id)}, ip, commit=False)
        await db.commit()
        return resource.external_url, f"{resource.title}.{resource.format}"

    if not resource.storage_url:
        raise HTTPException(status_code=404, detail="Fichier non disponible")

    dataset.download_count += 1
    db.add(DownloadEvent(dataset_id=dataset.id))
    from app.services.analytics_service import track_event, EVENT_DOWNLOAD

    await track_event(db, EVENT_DOWNLOAD, {"dataset_slug": slug, "resource_id": str(resource_id)}, ip, commit=False)
    await db.commit()
    url = generate_presigned_download_url(resource.storage_url)
    return url, f"{resource.title}.{resource.format}"


def preview_resource_content(content: bytes, fmt: str, limit: int = 20) -> dict:
    fmt = fmt.lower()
    if fmt == "csv":
        text = content.decode("utf-8", errors="replace")
        reader = csv.reader(io.StringIO(text))
        rows = []
        headers = next(reader, None) or []
        for i, row in enumerate(reader):
            if i >= limit:
                break
            rows.append(row)
        return {"type": "table", "headers": headers, "rows": rows}

    if fmt == "json":
        data = json.loads(content.decode("utf-8", errors="replace"))
        if isinstance(data, list):
            sample = data[:limit]
            if sample and isinstance(sample[0], dict):
                headers = list(sample[0].keys())
                rows = [[str(item.get(h, "")) for h in headers] for item in sample]
                return {"type": "table", "headers": headers, "rows": rows}
            return {"type": "json", "data": sample}
        return {"type": "json", "data": data}

    if fmt == "geojson":
        data = json.loads(content.decode("utf-8", errors="replace"))
        features = data.get("features", [])[:limit] if isinstance(data, dict) else []
        return {"type": "geojson", "feature_count": len(data.get("features", [])) if isinstance(data, dict) else 0, "sample": features}

    raise HTTPException(
        status_code=400,
        detail=f"Aperçu non disponible pour le format {fmt.upper()}",
    )


async def preview_resource(
    db: AsyncSession, slug: str, resource_id: uuid.UUID, row_limit: int = 20
) -> dict:
    _dataset, resource = await _get_resource(db, slug, resource_id)

    if resource.resource_type == "url":
        if not resource.external_url:
            raise HTTPException(status_code=404, detail="URL non disponible")
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            response = await client.get(resource.external_url)
            if response.status_code >= 400:
                raise HTTPException(status_code=400, detail="Impossible de récupérer la ressource distante")
            content = response.content
    elif resource.storage_url:
        try:
            content = download_object_bytes(resource.storage_url)
        except Exception as exc:
            raise HTTPException(status_code=503, detail="Stockage temporairement indisponible") from exc
    else:
        raise HTTPException(status_code=404, detail="Fichier non disponible")

    return preview_resource_content(content, resource.format, row_limit)
