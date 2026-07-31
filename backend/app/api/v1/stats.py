from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.stats import GlobalStatsResponse
from app.services import stats_service

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/global", response_model=GlobalStatsResponse)
async def global_stats(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> GlobalStatsResponse:
    data = await stats_service.get_global_stats(db)
    return GlobalStatsResponse(**data)
