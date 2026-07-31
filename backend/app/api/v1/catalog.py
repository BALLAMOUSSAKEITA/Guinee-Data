from typing import Annotated
import uuid

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.rate_limit import client_ip
from app.database import get_db
from app.schemas.analytics import GeoDatasetListResponse
from app.schemas.catalog import CatalogFacetsResponse, CatalogStatsResponse
from app.schemas.dataset import DatasetListResponse
from app.services import catalog_service
from app.services import dataset_service as ds_service
from app.services import analytics_service

router = APIRouter(prefix="/catalog", tags=["catalog"])


@router.get("/datasets", response_model=DatasetListResponse)
async def catalog_datasets(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    q: str | None = None,
    theme: str | None = None,
    organization_id: uuid.UUID | None = None,
    resource_format: str | None = Query(None, alias="format"),
    updated_since: str | None = None,
    sort: str = Query("updated_at", pattern="^(relevance|updated_at)$"),
    bbox: str | None = Query(None, description="lon_min,lat_min,lon_max,lat_max"),
) -> DatasetListResponse:
    datasets, total = await catalog_service.search_catalog(
        db, page, page_size, q, theme, organization_id, resource_format, updated_since, sort, bbox
    )
    if q and q.strip():
        await analytics_service.track_search(db, q, total, client_ip(request))
    return DatasetListResponse(
        items=[ds_service.serialize_dataset(d) for d in datasets],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/geo-datasets", response_model=GeoDatasetListResponse)
async def catalog_geo_datasets(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> GeoDatasetListResponse:
    items = await catalog_service.get_geo_datasets(db)
    return GeoDatasetListResponse(items=items, total=len(items))


@router.get("/facets", response_model=CatalogFacetsResponse)
async def catalog_facets(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CatalogFacetsResponse:
    from app.services.cache_service import cache_get, cache_set

    cached = cache_get("catalog:facets")
    if cached is not None:
        return CatalogFacetsResponse(**cached)

    themes = await catalog_service.get_theme_facets(db)
    formats = await catalog_service.get_format_facets(db)
    data = {"themes": themes, "formats": formats}
    cache_set("catalog:facets", data)
    return CatalogFacetsResponse(**data)


@router.get("/stats", response_model=CatalogStatsResponse)
async def catalog_stats(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CatalogStatsResponse:
    stats = await catalog_service.get_catalog_stats(db)
    return CatalogStatsResponse(**stats)
