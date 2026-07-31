from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import RequireAdmin
from app.database import get_db
from app.schemas.reuse import ReuseListResponse, ReuseRejectRequest, ReuseResponse, ReuseStatus
from app.services import reuse_service as service

router = APIRouter()


@router.get("/reuses", response_model=ReuseListResponse)
async def list_pending_reuses(
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ReuseListResponse:
    items, total = await service.list_reuses(
        db, 1, 100, status=ReuseStatus.PENDING.value
    )
    return ReuseListResponse(
        items=[ReuseResponse(**service.serialize_reuse(r)) for r in items],
        total=total,
        page=1,
        page_size=100,
    )


@router.post("/reuses/{slug}/approve", response_model=ReuseResponse)
async def approve_reuse(
    slug: str,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ReuseResponse:
    reuse = await service.approve_reuse(db, slug)
    return ReuseResponse(**service.serialize_reuse(reuse))


@router.post("/reuses/{slug}/reject", response_model=ReuseResponse)
async def reject_reuse(
    slug: str,
    data: ReuseRejectRequest,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ReuseResponse:
    reuse = await service.reject_reuse(db, slug, data.reason)
    return ReuseResponse(**service.serialize_reuse(reuse))
