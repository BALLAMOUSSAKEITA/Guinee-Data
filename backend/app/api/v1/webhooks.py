import uuid
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.public_api_auth import ApiUser
from app.database import get_db
from app.schemas.webhook import (
    WebhookCreatedResponse,
    WebhookCreate,
    WebhookDeliveryResponse,
    WebhookResponse,
    WebhookUpdate,
)
from app.services import webhook_service

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.get("", response_model=list[WebhookResponse])
async def list_webhooks(
    user: ApiUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[WebhookResponse]:
    items = await webhook_service.list_webhooks(db, user)
    return [
        WebhookResponse(
            id=w.id,
            url=w.url,
            secret_prefix=w.secret_prefix,
            events=w.events,
            active=w.active,
            created_at=w.created_at,
        )
        for w in items
    ]


@router.post("", response_model=WebhookCreatedResponse, status_code=201)
async def create_webhook(
    data: WebhookCreate,
    user: ApiUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> WebhookCreatedResponse:
    webhook, secret = await webhook_service.create_webhook(
        db, user, str(data.url), data.events
    )
    return WebhookCreatedResponse(
        id=webhook.id,
        url=webhook.url,
        secret_prefix=webhook.secret_prefix,
        events=webhook.events,
        active=webhook.active,
        created_at=webhook.created_at,
        secret=secret,
    )


@router.get("/{webhook_id}", response_model=WebhookResponse)
async def get_webhook(
    webhook_id: uuid.UUID,
    user: ApiUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> WebhookResponse:
    w = await webhook_service.get_webhook(db, user, webhook_id)
    return WebhookResponse(
        id=w.id,
        url=w.url,
        secret_prefix=w.secret_prefix,
        events=w.events,
        active=w.active,
        created_at=w.created_at,
    )


@router.patch("/{webhook_id}", response_model=WebhookResponse)
async def update_webhook(
    webhook_id: uuid.UUID,
    data: WebhookUpdate,
    user: ApiUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> WebhookResponse:
    w = await webhook_service.update_webhook(
        db,
        user,
        webhook_id,
        str(data.url) if data.url else None,
        data.events,
        data.active,
    )
    return WebhookResponse(
        id=w.id,
        url=w.url,
        secret_prefix=w.secret_prefix,
        events=w.events,
        active=w.active,
        created_at=w.created_at,
    )


@router.delete("/{webhook_id}", status_code=204)
async def delete_webhook(
    webhook_id: uuid.UUID,
    user: ApiUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    await webhook_service.delete_webhook(db, user, webhook_id)


@router.get("/{webhook_id}/deliveries", response_model=list[WebhookDeliveryResponse])
async def list_webhook_deliveries(
    webhook_id: uuid.UUID,
    user: ApiUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[WebhookDeliveryResponse]:
    items = await webhook_service.list_deliveries(db, user, webhook_id)
    return [WebhookDeliveryResponse.model_validate(d) for d in items]
