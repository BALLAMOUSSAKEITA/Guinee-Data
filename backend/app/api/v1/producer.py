from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import CurrentUser
from app.database import get_db
from app.schemas.backoffice import AuditEntryResponse, ProducerDashboardResponse
from app.services import producer_service

router = APIRouter(prefix="/producteur", tags=["producteur"])


@router.get("/dashboard", response_model=ProducerDashboardResponse)
async def producer_dashboard(
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ProducerDashboardResponse:
    data = await producer_service.get_producer_dashboard(db, user)
    return ProducerDashboardResponse(**data)
