from typing import Annotated
import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.catalog import CatalogFacetsResponse, CatalogStatsResponse
from app.schemas.dataset import DatasetListResponse
from app.services import catalog_service
from app.services import dataset_service as ds_service

router = APIRouter(prefix="/catalog", tags=["catalog"])


@router.get("/datasets", response_model=DatasetListResponse)
async def catalog_datasets(
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    q: str | None = None,
    theme: str | None = None,
    organization_id: uuid.UUID | None = None,
    resource_format: str | None = Query(None, alias="format"),
    updated_since: str | None = None,
    sort: str = Query("updated_at", pattern="^(relevance|updated_at)$"),
) -> DatasetListResponse:
    datasets, total = await catalog_service.search_catalog(
        db, page, page_size, q, theme, organization_id, resource_format, updated_since, sort
    )
    return DatasetListResponse(
        items=[ds_service.serialize_dataset(d) for d in datasets],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/facets", response_model=CatalogFacetsResponse)
async def catalog_facets(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CatalogFacetsResponse:
    themes = await catalog_service.get_theme_facets(db)
    formats = await catalog_service.get_format_facets(db)
    return CatalogFacetsResponse(themes=themes, formats=formats)


@router.get("/stats", response_model=CatalogStatsResponse)
async def catalog_stats(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CatalogStatsResponse:
    stats = await catalog_service.get_catalog_stats(db)
    return CatalogStatsResponse(**stats)
