from typing import Annotated
import uuid

from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import RequireAdmin
from app.database import get_db
from app.schemas.backoffice import RequestChangesRequest
from app.schemas.dataset import DatasetListResponse, DatasetRejectRequest, DatasetResponse
from app.services import dataset_service as ds_service

router = APIRouter()


@router.get("/datasets", response_model=DatasetListResponse)
async def list_pending_datasets(
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    organization_id: uuid.UUID | None = None,
    theme: str | None = None,
) -> DatasetListResponse:
    from app.schemas.dataset import DatasetStatus
    from app.services import catalog_service

    if theme:
        datasets, _total = await catalog_service.search_catalog(
            db, 1, 100, None, theme, organization_id, None, None, "updated_at"
        )
        datasets = [d for d in datasets if d.status == DatasetStatus.PENDING.value]
        total = len(datasets)
    else:
        datasets, total = await ds_service.list_datasets(
            db, 1, 100, None, DatasetStatus.PENDING.value, organization_id, None, False, True
        )
    return DatasetListResponse(
        items=[ds_service.serialize_dataset(d) for d in datasets],
        total=total,
        page=1,
        page_size=100,
    )


@router.post("/datasets/{slug}/approve", response_model=DatasetResponse)
async def approve_dataset(
    slug: str,
    admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    background_tasks: BackgroundTasks,
) -> DatasetResponse:
    dataset = await ds_service.approve_dataset(db, slug, background_tasks, admin.id)
    return ds_service.serialize_dataset(dataset)


@router.post("/datasets/{slug}/reject", response_model=DatasetResponse)
async def reject_dataset(
    slug: str,
    data: DatasetRejectRequest,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    background_tasks: BackgroundTasks,
) -> DatasetResponse:
    dataset = await ds_service.reject_dataset(db, slug, data.reason, background_tasks)
    return ds_service.serialize_dataset(dataset)


@router.post("/datasets/{slug}/request-changes", response_model=DatasetResponse)
async def request_changes(
    slug: str,
    data: RequestChangesRequest,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    background_tasks: BackgroundTasks,
) -> DatasetResponse:
    dataset = await ds_service.request_changes(db, slug, data.message, background_tasks)
    return ds_service.serialize_dataset(dataset)
