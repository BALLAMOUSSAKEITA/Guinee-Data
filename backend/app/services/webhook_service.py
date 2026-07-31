"""Webhooks HTTP — CRUD, signature HMAC et livraison."""

from __future__ import annotations

import hashlib
import hmac
import json
import secrets
import time
import uuid
from datetime import datetime, timezone

import httpx
from fastapi import BackgroundTasks, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import User, Webhook, WebhookDelivery
from app.schemas.webhook import WEBHOOK_EVENTS

SECRET_PREFIX = "whsec_"
MAX_WEBHOOKS_PER_USER = 10
DELIVERY_TIMEOUT = 10.0
MAX_ATTEMPTS = 3


def validate_webhook_url(url: str) -> None:
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.netloc:
        raise HTTPException(status_code=400, detail="URL webhook invalide")
    if not settings.debug and parsed.scheme != "https":
        raise HTTPException(
            status_code=400,
            detail="URL HTTPS requise en production",
        )


def sign_payload(secret: str, payload: bytes) -> str:
    digest = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def verify_signature(secret: str, payload: bytes, signature: str) -> bool:
    expected = sign_payload(secret, payload)
    return hmac.compare_digest(expected, signature)


def _dataset_summary(dataset) -> dict:
    return {
        "id": str(dataset.id),
        "slug": dataset.slug,
        "title": dataset.title,
        "status": dataset.status,
        "organization_id": str(dataset.organization_id) if dataset.organization_id else None,
        "updated_at": dataset.updated_at.isoformat() if dataset.updated_at else None,
    }


async def create_webhook(db: AsyncSession, user: User, url: str, events: list[str]) -> tuple[Webhook, str]:
    validate_webhook_url(url)
    existing = await db.scalars(select(Webhook).where(Webhook.user_id == user.id))
    if len(list(existing.all())) >= MAX_WEBHOOKS_PER_USER:
        raise HTTPException(status_code=400, detail=f"Maximum {MAX_WEBHOOKS_PER_USER} webhooks")

    raw_secret = f"{SECRET_PREFIX}{secrets.token_urlsafe(32)}"
    webhook = Webhook(
        user_id=user.id,
        url=str(url),
        secret=raw_secret,
        secret_prefix=raw_secret[:12],
        events=events,
        active=True,
    )
    db.add(webhook)
    await db.commit()
    await db.refresh(webhook)
    return webhook, raw_secret


async def list_webhooks(db: AsyncSession, user: User) -> list[Webhook]:
    result = await db.scalars(
        select(Webhook).where(Webhook.user_id == user.id).order_by(Webhook.created_at.desc())
    )
    return list(result.all())


async def get_webhook(db: AsyncSession, user: User, webhook_id: uuid.UUID) -> Webhook:
    webhook = await db.scalar(
        select(Webhook).where(Webhook.id == webhook_id, Webhook.user_id == user.id)
    )
    if webhook is None:
        raise HTTPException(status_code=404, detail="Webhook introuvable")
    return webhook


async def update_webhook(
    db: AsyncSession, user: User, webhook_id: uuid.UUID, url: str | None, events: list[str] | None, active: bool | None
) -> Webhook:
    webhook = await get_webhook(db, user, webhook_id)
    if url is not None:
        validate_webhook_url(str(url))
        webhook.url = str(url)
    if events is not None:
        webhook.events = events
    if active is not None:
        webhook.active = active
    await db.commit()
    await db.refresh(webhook)
    return webhook


async def delete_webhook(db: AsyncSession, user: User, webhook_id: uuid.UUID) -> None:
    webhook = await get_webhook(db, user, webhook_id)
    await db.delete(webhook)
    await db.commit()


async def list_deliveries(
    db: AsyncSession, user: User, webhook_id: uuid.UUID, limit: int = 50
) -> list[WebhookDelivery]:
    await get_webhook(db, user, webhook_id)
    result = await db.scalars(
        select(WebhookDelivery)
        .where(WebhookDelivery.webhook_id == webhook_id)
        .order_by(WebhookDelivery.created_at.desc())
        .limit(limit)
    )
    return list(result.all())


async def list_all_deliveries_admin(db: AsyncSession, limit: int = 100) -> list[WebhookDelivery]:
    result = await db.scalars(
        select(WebhookDelivery).order_by(WebhookDelivery.created_at.desc()).limit(limit)
    )
    return list(result.all())


async def _deliver_once(webhook: Webhook, event: str, body: dict) -> tuple[int | None, str, bool]:
    payload_bytes = json.dumps(body, ensure_ascii=False, default=str).encode()
    signature = sign_payload(webhook.secret, payload_bytes)
    try:
        async with httpx.AsyncClient(timeout=DELIVERY_TIMEOUT) as client:
            response = await client.post(
                webhook.url,
                content=payload_bytes,
                headers={
                    "Content-Type": "application/json",
                    "X-DataGuinee-Signature": signature,
                    "X-DataGuinee-Event": event,
                },
            )
            ok = 200 <= response.status_code < 300
            return response.status_code, response.text[:500], ok
    except httpx.HTTPError as exc:
        return None, str(exc)[:500], False


async def run_delivery(delivery_id: uuid.UUID) -> None:
    from app.database import async_session

    async with async_session() as db:
        delivery = await db.get(WebhookDelivery, delivery_id)
        if delivery is None:
            return
        webhook = await db.get(Webhook, delivery.webhook_id)
        if webhook is None or not webhook.active:
            delivery.status = "failed"
            delivery.response_body = "Webhook inactif ou supprimé"
            await db.commit()
            return

        for attempt in range(MAX_ATTEMPTS):
            delivery.attempts = attempt + 1
            code, body, ok = await _deliver_once(webhook, delivery.event, delivery.payload)
            delivery.response_code = code
            delivery.response_body = body
            if ok:
                delivery.status = "success"
                delivery.delivered_at = datetime.now(timezone.utc)
                await db.commit()
                return
            if attempt < MAX_ATTEMPTS - 1:
                time.sleep(2**attempt)

        delivery.status = "failed"
        delivery.delivered_at = datetime.now(timezone.utc)
        await db.commit()


def schedule_delivery(background_tasks: BackgroundTasks, delivery_id: uuid.UUID) -> None:
    background_tasks.add_task(run_delivery, delivery_id)


async def dispatch_event(
    db: AsyncSession,
    event: str,
    data: dict,
    background_tasks: BackgroundTasks | None = None,
) -> None:
    if event not in WEBHOOK_EVENTS:
        return
    webhooks = await db.scalars(
        select(Webhook).where(Webhook.active.is_(True))
    )
    body = {
        "event": event,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": data,
    }
    for webhook in webhooks.all():
        if event not in (webhook.events or []):
            continue
        delivery = WebhookDelivery(
            webhook_id=webhook.id,
            event=event,
            payload=body,
            status="pending",
        )
        db.add(delivery)
        await db.flush()
        if background_tasks:
            schedule_delivery(background_tasks, delivery.id)
    await db.commit()


async def dispatch_dataset_published(db, dataset, background_tasks=None):
    await dispatch_event(db, "dataset.published", _dataset_summary(dataset), background_tasks)


async def dispatch_dataset_updated(db, dataset, background_tasks=None):
    await dispatch_event(db, "dataset.updated", _dataset_summary(dataset), background_tasks)


async def dispatch_resource_updated(db, dataset, resource_id: uuid.UUID, background_tasks=None):
    data = _dataset_summary(dataset)
    data["resource_id"] = str(resource_id)
    await dispatch_event(db, "resource.updated", data, background_tasks)
