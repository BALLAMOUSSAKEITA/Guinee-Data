from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import CurrentUser
from app.database import get_db
from app.schemas.notification import (
    NotificationPreferencesResponse,
    NotificationPreferencesUpdate,
)
from app.schemas.stats import UserContributionsResponse
from app.schemas.user import PasswordChangeRequest, ProfileUpdateRequest, UserResponse
from app.services import notification_service, stats_service, user_service

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: CurrentUser) -> UserResponse:
    return await user_service.get_profile(current_user)


@router.get("/me/contributions", response_model=UserContributionsResponse)
async def get_my_contributions(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserContributionsResponse:
    data = await stats_service.get_user_contributions(db, current_user)
    return UserContributionsResponse(**data)


@router.patch("/me", response_model=UserResponse)
async def update_me(
    data: ProfileUpdateRequest,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    return await user_service.update_profile(db, current_user, data)


@router.post("/me/password", status_code=204)
async def change_my_password(
    data: PasswordChangeRequest,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> None:
    await user_service.change_password(db, current_user, data)


@router.get("/me/notification-preferences", response_model=NotificationPreferencesResponse)
async def get_notification_preferences(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> NotificationPreferencesResponse:
    prefs = await notification_service.get_preferences(db, current_user.id)
    return NotificationPreferencesResponse(preferences=prefs)


@router.patch("/me/notification-preferences", response_model=NotificationPreferencesResponse)
async def update_notification_preferences(
    data: NotificationPreferencesUpdate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> NotificationPreferencesResponse:
    prefs = await notification_service.update_preferences(
        db, current_user.id, data.preferences
    )
    return NotificationPreferencesResponse(preferences=prefs)
