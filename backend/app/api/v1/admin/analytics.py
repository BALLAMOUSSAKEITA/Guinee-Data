from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import RequireAdmin
from app.database import get_db
from app.schemas.analytics import AdvancedAnalyticsResponse
from app.services import analytics_service

router = APIRouter()


@router.get("/analytics/advanced", response_model=AdvancedAnalyticsResponse)
async def advanced_analytics(
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    days: int = Query(30, ge=7, le=365),
) -> AdvancedAnalyticsResponse:
    data = await analytics_service.get_advanced_analytics(db, days)
    return AdvancedAnalyticsResponse(**data)
