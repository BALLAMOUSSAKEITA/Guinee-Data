from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import RequireAdmin
from app.database import get_db
from app.schemas.api_usage import ApiUsageStatsResponse
from app.services import api_usage_service

router = APIRouter()


@router.get("/api-usage", response_model=ApiUsageStatsResponse)
async def get_api_usage_stats(
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    days: int = Query(7, ge=1, le=90),
) -> ApiUsageStatsResponse:
    data = await api_usage_service.get_usage_stats(db, days)
    return ApiUsageStatsResponse(**data)
