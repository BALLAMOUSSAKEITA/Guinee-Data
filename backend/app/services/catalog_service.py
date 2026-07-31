import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import exists, func, or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Dataset, Organization, Resource, Theme
from app.schemas.dataset import DatasetStatus


async def update_search_vector(db: AsyncSession, dataset_id: uuid.UUID) -> None:
    await db.execute(
        text("""
            UPDATE datasets SET search_vector =
                to_tsvector('french',
                    coalesce(title, '') || ' ' ||
                    coalesce(description, '') || ' ' ||
                    coalesce(array_to_string(keywords, ' '), '')
                )
            WHERE id = :id
        """),
        {"id": dataset_id},
    )


async def search_catalog(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 20,
    q: str | None = None,
    theme_slug: str | None = None,
    organization_id: uuid.UUID | None = None,
    resource_format: str | None = None,
    updated_since: str | None = None,
    sort: str = "updated_at",
    bbox: str | None = None,
) -> tuple[list[Dataset], int]:
    filters = [Dataset.status == DatasetStatus.PUBLISHED.value]

    if organization_id:
        filters.append(Dataset.organization_id == organization_id)

    if theme_slug:
        filters.append(
            Dataset.themes.any(Theme.slug == theme_slug)
        )

    if resource_format:
        filters.append(
            exists(
                select(Resource.id).where(
                    Resource.dataset_id == Dataset.id,
                    Resource.format == resource_format.lower(),
                )
            )
        )

    if updated_since:
        now = datetime.now(timezone.utc)
        deltas = {"week": timedelta(days=7), "month": timedelta(days=30), "year": timedelta(days=365)}
        delta = deltas.get(updated_since)
        if delta:
            filters.append(Dataset.updated_at >= now - delta)

    bbox_params: dict | None = None
    if bbox and bbox.strip():
        from app.utils.geo import parse_bbox_param

        try:
            lon_min, lat_min, lon_max, lat_max = parse_bbox_param(bbox)
        except ValueError as exc:
            from fastapi import HTTPException

            raise HTTPException(status_code=400, detail=str(exc)) from exc
        bbox_params = {
            "lon_min": lon_min,
            "lat_min": lat_min,
            "lon_max": lon_max,
            "lat_max": lat_max,
        }
        filters.append(
            text("""
                datasets.bbox_min_lon IS NOT NULL AND
                ST_Intersects(
                    ST_MakeEnvelope(:lon_min, :lat_min, :lon_max, :lat_max, 4326),
                    ST_MakeEnvelope(
                        datasets.bbox_min_lon, datasets.bbox_min_lat,
                        datasets.bbox_max_lon, datasets.bbox_max_lat, 4326
                    )
                )
            """).bindparams(**bbox_params)
        )

    rank_expr = None
    if q and q.strip():
        ts_query = func.plainto_tsquery("french", q.strip())
        filters.append(
            or_(
                Dataset.search_vector.op("@@")(ts_query),
                Dataset.title.ilike(f"%{q.strip()}%"),
                Dataset.description.ilike(f"%{q.strip()}%"),
            )
        )
        rank_expr = func.ts_rank(Dataset.search_vector, ts_query)

    count_q = select(func.count(Dataset.id)).select_from(Dataset)
    if theme_slug:
        count_q = count_q.join(Dataset.themes)
    if filters:
        count_q = count_q.where(*filters)
    total = await db.scalar(count_q) or 0

    query = select(Dataset).options(
        selectinload(Dataset.themes),
        selectinload(Dataset.resources),
        selectinload(Dataset.license),
        selectinload(Dataset.organization),
    )
    if theme_slug:
        query = query.join(Dataset.themes)
    if filters:
        query = query.where(*filters)

    if sort == "relevance" and rank_expr is not None:
        query = query.order_by(rank_expr.desc(), Dataset.updated_at.desc())
    else:
        query = query.order_by(Dataset.updated_at.desc())

    result = await db.execute(query.offset((page - 1) * page_size).limit(page_size))
    return list(result.scalars().unique().all()), total


async def get_theme_facets(db: AsyncSession) -> list[dict]:
    result = await db.execute(
        text("""
            SELECT t.id, t.name, t.slug, COUNT(dt.dataset_id) AS count
            FROM themes t
            LEFT JOIN dataset_themes dt ON dt.theme_id = t.id
            LEFT JOIN datasets d ON d.id = dt.dataset_id AND d.status = :status
            GROUP BY t.id, t.name, t.slug
            ORDER BY t.name
        """),
        {"status": DatasetStatus.PUBLISHED.value},
    )
    return [
        {"id": row.id, "name": row.name, "slug": row.slug, "count": row.count}
        for row in result.fetchall()
    ]


async def get_format_facets(db: AsyncSession) -> list[dict]:
    result = await db.execute(
        text("""
            SELECT r.format, COUNT(DISTINCT d.id) AS count
            FROM resources r
            JOIN datasets d ON d.id = r.dataset_id AND d.status = :status
            GROUP BY r.format
            ORDER BY count DESC
        """),
        {"status": DatasetStatus.PUBLISHED.value},
    )
    return [{"format": row.format, "count": row.count} for row in result.fetchall()]


async def get_catalog_stats(db: AsyncSession) -> dict:
    from app.services.cache_service import cache_get, cache_set

    cached = cache_get("catalog:stats")
    if cached is not None:
        return cached

    datasets = await db.scalar(
        select(func.count(Dataset.id)).where(Dataset.status == DatasetStatus.PUBLISHED.value)
    )
    orgs = await db.scalar(
        select(func.count(Organization.id)).where(Organization.status == "active")
    )
    downloads = await db.scalar(
        select(func.coalesce(func.sum(Dataset.download_count), 0)).where(
            Dataset.status == DatasetStatus.PUBLISHED.value
        )
    )
    views = await db.scalar(
        select(func.coalesce(func.sum(Dataset.view_count), 0)).where(
            Dataset.status == DatasetStatus.PUBLISHED.value
        )
    )
    data = {
        "datasets": int(datasets or 0),
        "organizations": int(orgs or 0),
        "downloads": int(downloads or 0),
        "views": int(views or 0),
    }
    cache_set("catalog:stats", data)
    return data


async def get_geo_datasets(db: AsyncSession) -> list[dict]:
    result = await db.execute(
        select(Dataset.slug, Dataset.title, Dataset.bbox_min_lon, Dataset.bbox_min_lat, Dataset.bbox_max_lon, Dataset.bbox_max_lat)
        .where(
            Dataset.status == DatasetStatus.PUBLISHED.value,
            Dataset.bbox_min_lon.isnot(None),
        )
    )
    items = []
    for row in result.all():
        items.append(
            {
                "slug": row.slug,
                "title": row.title,
                "bbox": [row.bbox_min_lon, row.bbox_min_lat, row.bbox_max_lon, row.bbox_max_lat],
            }
        )
    return items
