from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import RequireAdmin
from app.database import get_db
from app.schemas.dataset import DatasetListResponse, DatasetRejectRequest, DatasetResponse
from app.services import dataset_service as ds_service

router = APIRouter()


@router.get("/datasets", response_model=DatasetListResponse)
async def list_pending_datasets(
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DatasetListResponse:
    from app.schemas.dataset import DatasetStatus

    datasets, total = await ds_service.list_datasets(
        db, 1, 100, None, DatasetStatus.PENDING.value, None, None, False, True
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
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DatasetResponse:
    dataset = await ds_service.approve_dataset(db, slug)
    return ds_service.serialize_dataset(dataset)


@router.post("/datasets/{slug}/reject", response_model=DatasetResponse)
async def reject_dataset(
    slug: str,
    data: DatasetRejectRequest,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DatasetResponse:
    dataset = await ds_service.reject_dataset(db, slug, data.reason)
    return ds_service.serialize_dataset(dataset)
