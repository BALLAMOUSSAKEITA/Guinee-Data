from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import RequireAdmin
from app.database import get_db
from app.schemas.webhook import WebhookDeliveryResponse
from app.services import webhook_service

router = APIRouter()


@router.get("/webhook-deliveries", response_model=list[WebhookDeliveryResponse])
async def admin_list_webhook_deliveries(
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(100, ge=1, le=500),
) -> list[WebhookDeliveryResponse]:
    items = await webhook_service.list_all_deliveries_admin(db, limit)
    return [WebhookDeliveryResponse.model_validate(d) for d in items]
