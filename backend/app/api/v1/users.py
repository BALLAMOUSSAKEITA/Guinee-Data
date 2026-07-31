from typing import Annotated
import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import CurrentUser
from app.database import get_db
from app.schemas.api_key import ApiKeyCreate, ApiKeyCreatedResponse, ApiKeyResponse
from app.schemas.notification import (
    NotificationPreferencesResponse,
    NotificationPreferencesUpdate,
)
from app.schemas.stats import UserContributionsResponse
from app.schemas.user import PasswordChangeRequest, ProfileUpdateRequest, UserResponse
from app.services import api_key_service, notification_service, stats_service, user_service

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


@router.get("/me/api-keys", response_model=list[ApiKeyResponse])
async def list_api_keys(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[ApiKeyResponse]:
    keys = await api_key_service.list_api_keys(db, current_user)
    return [ApiKeyResponse.model_validate(k) for k in keys]


@router.post("/me/api-keys", response_model=ApiKeyCreatedResponse, status_code=201)
async def create_api_key(
    data: ApiKeyCreate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiKeyCreatedResponse:
    api_key, raw = await api_key_service.create_api_key(db, current_user, data.name)
    return ApiKeyCreatedResponse(
        id=api_key.id,
        name=api_key.name,
        key_prefix=api_key.key_prefix,
        created_at=api_key.created_at,
        last_used_at=api_key.last_used_at,
        key=raw,
    )


@router.delete("/me/api-keys/{key_id}", status_code=204)
async def revoke_api_key(
    key_id: uuid.UUID,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    await api_key_service.revoke_api_key(db, current_user, key_id)
