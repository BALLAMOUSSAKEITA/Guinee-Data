from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from fastapi.responses import PlainTextResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import RequireAdmin
from app.database import get_db
from app.services import stats_service

router = APIRouter()


@router.get("/stats/export")
async def export_stats(
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    format: Literal["csv"] = Query("csv"),
    period: Literal["month", "quarter", "year"] = Query("month"),
) -> PlainTextResponse:
    content = await stats_service.export_stats_csv(db, period)
    filename = f"stats-data-guinee-{period}.csv"
    return PlainTextResponse(
        content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
