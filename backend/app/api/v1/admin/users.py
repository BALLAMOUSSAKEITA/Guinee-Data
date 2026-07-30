import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import RequireAdmin
from app.database import get_db
from app.schemas.user import (
    AdminUserCreateRequest,
    AdminUserUpdateRequest,
    UserListResponse,
    UserResponse,
)
from app.services import user_service

router = APIRouter(prefix="/users", tags=["admin-users"])


@router.get("", response_model=UserListResponse)
async def list_users(
    _: RequireAdmin,
    db: AsyncSession = Depends(get_db),
    q: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> UserListResponse:
    return await user_service.list_users(db, q=q, page=page, page_size=page_size)


@router.post("", response_model=UserResponse, status_code=201)
async def create_user(
    data: AdminUserCreateRequest,
    _: RequireAdmin,
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    return await user_service.create_user(db, data)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: uuid.UUID,
    data: AdminUserUpdateRequest,
    _: RequireAdmin,
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    return await user_service.update_user(db, user_id, data)


@router.delete("/{user_id}", response_model=UserResponse)
async def deactivate_user(
    user_id: uuid.UUID,
    _: RequireAdmin,
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    return await user_service.deactivate_user(db, user_id)
