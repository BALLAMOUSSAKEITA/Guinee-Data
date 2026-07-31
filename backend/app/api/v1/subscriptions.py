import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import CurrentUser
from app.database import get_db
from app.schemas.notification import SubscriptionCreate, SubscriptionResponse
from app.services import subscription_service

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


@router.get("", response_model=list[SubscriptionResponse])
async def list_my_subscriptions(
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[SubscriptionResponse]:
    items = await subscription_service.list_subscriptions(db, user)
    return [SubscriptionResponse(**i) for i in items]


@router.post("", response_model=SubscriptionResponse, status_code=201)
async def subscribe(
    data: SubscriptionCreate,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SubscriptionResponse:
    item = await subscription_service.create_subscription(
        db, user, data.target_type.value, data.target_id
    )
    return SubscriptionResponse(**item)


@router.delete("/{subscription_id}", status_code=204)
async def unsubscribe(
    subscription_id: uuid.UUID,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    await subscription_service.delete_subscription(db, user, subscription_id)


@router.get("/check")
async def check_subscription(
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    target_type: str = Query(...),
    target_id: uuid.UUID = Query(...),
) -> dict:
    subscribed = await subscription_service.is_subscribed(
        db, user.id, target_type, target_id
    )
    sub_id = None
    if subscribed:
        from app.models import Subscription
        from sqlalchemy import select

        sub = await db.scalar(
            select(Subscription.id).where(
                Subscription.user_id == user.id,
                Subscription.target_type == target_type,
                Subscription.target_id == target_id,
            )
        )
        sub_id = str(sub) if sub else None
    return {"subscribed": subscribed, "subscription_id": sub_id}
