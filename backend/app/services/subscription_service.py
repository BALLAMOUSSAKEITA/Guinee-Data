import uuid

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Dataset, NotificationPreference, Organization, Subscription, User
from app.schemas.dataset import DatasetStatus
from app.schemas.notification import SubscriptionTargetType


async def list_subscriptions(db: AsyncSession, user: User) -> list[dict]:
    result = await db.scalars(
        select(Subscription)
        .where(Subscription.user_id == user.id)
        .order_by(Subscription.created_at.desc())
    )
    items = []
    for sub in result.all():
        name, slug = await _resolve_target(db, sub.target_type, sub.target_id)
        items.append(
            {
                "id": sub.id,
                "target_type": sub.target_type,
                "target_id": sub.target_id,
                "target_name": name,
                "target_slug": slug,
                "created_at": sub.created_at,
            }
        )
    return items


async def _resolve_target(
    db: AsyncSession, target_type: str, target_id: uuid.UUID
) -> tuple[str | None, str | None]:
    if target_type == SubscriptionTargetType.DATASET.value:
        ds = await db.get(Dataset, target_id)
        return (ds.title, ds.slug) if ds else (None, None)
    org = await db.get(Organization, target_id)
    return (org.name, org.slug) if org else (None, None)


async def _validate_target(db: AsyncSession, target_type: str, target_id: uuid.UUID) -> None:
    if target_type == SubscriptionTargetType.DATASET.value:
        ds = await db.get(Dataset, target_id)
        if ds is None or ds.status != DatasetStatus.PUBLISHED.value:
            raise HTTPException(status_code=404, detail="Jeu de données introuvable")
        return
    org = await db.get(Organization, target_id)
    if org is None or org.status != "active":
        raise HTTPException(status_code=404, detail="Organisation introuvable")


async def create_subscription(
    db: AsyncSession, user: User, target_type: str, target_id: uuid.UUID
) -> dict:
    await _validate_target(db, target_type, target_id)
    existing = await db.scalar(
        select(Subscription).where(
            Subscription.user_id == user.id,
            Subscription.target_type == target_type,
            Subscription.target_id == target_id,
        )
    )
    if existing:
        name, slug = await _resolve_target(db, target_type, target_id)
        return {
            "id": existing.id,
            "target_type": existing.target_type,
            "target_id": existing.target_id,
            "target_name": name,
            "target_slug": slug,
            "created_at": existing.created_at,
        }

    sub = Subscription(user_id=user.id, target_type=target_type, target_id=target_id)
    db.add(sub)
    await db.commit()
    await db.refresh(sub)
    name, slug = await _resolve_target(db, target_type, target_id)
    return {
        "id": sub.id,
        "target_type": sub.target_type,
        "target_id": sub.target_id,
        "target_name": name,
        "target_slug": slug,
        "created_at": sub.created_at,
    }


async def delete_subscription(db: AsyncSession, user: User, subscription_id: uuid.UUID) -> None:
    sub = await db.scalar(
        select(Subscription).where(
            Subscription.id == subscription_id,
            Subscription.user_id == user.id,
        )
    )
    if sub is None:
        raise HTTPException(status_code=404, detail="Abonnement introuvable")
    await db.delete(sub)
    await db.commit()


async def is_subscribed(
    db: AsyncSession, user_id: uuid.UUID, target_type: str, target_id: uuid.UUID
) -> bool:
    sub = await db.scalar(
        select(Subscription.id).where(
            Subscription.user_id == user_id,
            Subscription.target_type == target_type,
            Subscription.target_id == target_id,
        )
    )
    return sub is not None


async def get_subscriber_user_ids(
    db: AsyncSession, target_type: str, target_id: uuid.UUID, exclude_user_id: uuid.UUID | None = None
) -> list[uuid.UUID]:
    result = await db.scalars(
        select(Subscription.user_id).where(
            Subscription.target_type == target_type,
            Subscription.target_id == target_id,
        )
    )
    ids = list(result.all())
    if exclude_user_id:
        ids = [uid for uid in ids if uid != exclude_user_id]
    return ids
