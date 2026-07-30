import uuid

from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.permissions import RoleName
from app.core.security import hash_password, verify_password
from app.models import Role, User, UserRole
from app.schemas.user import (
    AdminUserCreateRequest,
    AdminUserUpdateRequest,
    PasswordChangeRequest,
    ProfileUpdateRequest,
    UserListResponse,
    UserResponse,
)


def user_to_response(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
        is_active=user.is_active,
        roles=[user_role.role.name for user_role in user.roles],
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


async def _load_user(db: AsyncSession, user_id: uuid.UUID) -> User | None:
    result = await db.execute(
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.roles).selectinload(UserRole.role))
    )
    return result.scalar_one_or_none()


async def get_profile(user: User) -> UserResponse:
    return user_to_response(user)


async def update_profile(
    db: AsyncSession, user: User, data: ProfileUpdateRequest
) -> UserResponse:
    if data.first_name is not None:
        user.first_name = data.first_name
    if data.last_name is not None:
        user.last_name = data.last_name

    await db.commit()
    await db.refresh(user)
    return user_to_response(user)


async def change_password(
    db: AsyncSession, user: User, data: PasswordChangeRequest
) -> None:
    if not verify_password(data.current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mot de passe actuel incorrect",
        )

    user.password_hash = hash_password(data.new_password)
    await db.commit()


async def list_users(
    db: AsyncSession,
    *,
    q: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> UserListResponse:
    query = select(User).options(selectinload(User.roles).selectinload(UserRole.role))

    if q:
        pattern = f"%{q}%"
        query = query.where(
            or_(
                User.email.ilike(pattern),
                User.first_name.ilike(pattern),
                User.last_name.ilike(pattern),
            )
        )

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    offset = (page - 1) * page_size
    result = await db.execute(
        query.order_by(User.created_at.desc()).offset(offset).limit(page_size)
    )
    users = result.scalars().all()

    return UserListResponse(
        items=[user_to_response(user) for user in users],
        total=total,
        page=page,
        page_size=page_size,
    )


async def create_user(db: AsyncSession, data: AdminUserCreateRequest) -> UserResponse:
    existing = await db.scalar(select(User).where(User.email == data.email.lower()))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Un compte existe déjà avec cet email",
        )

    await _validate_roles(db, data.roles)

    user = User(
        email=data.email.lower(),
        password_hash=hash_password(data.password),
        first_name=data.first_name,
        last_name=data.last_name,
        is_active=True,
    )
    db.add(user)
    await db.flush()

    for role_name in data.roles:
        role = await db.scalar(select(Role).where(Role.name == role_name))
        if role:
            db.add(UserRole(user_id=user.id, role_id=role.id))

    await db.commit()
    loaded = await _load_user(db, user.id)
    assert loaded is not None
    return user_to_response(loaded)


async def update_user(
    db: AsyncSession, user_id: uuid.UUID, data: AdminUserUpdateRequest
) -> UserResponse:
    user = await _load_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Utilisateur introuvable")

    if data.first_name is not None:
        user.first_name = data.first_name
    if data.last_name is not None:
        user.last_name = data.last_name
    if data.is_active is not None:
        user.is_active = data.is_active

    if data.roles is not None:
        if len(data.roles) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Au moins un rôle est requis",
            )
        await _validate_roles(db, data.roles)
        user.roles.clear()
        await db.flush()
        for role_name in data.roles:
            role = await db.scalar(select(Role).where(Role.name == role_name))
            if role:
                db.add(UserRole(user_id=user.id, role_id=role.id))

    await db.commit()
    loaded = await _load_user(db, user.id)
    assert loaded is not None
    return user_to_response(loaded)


async def deactivate_user(db: AsyncSession, user_id: uuid.UUID) -> UserResponse:
    user = await _load_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Utilisateur introuvable")

    user.is_active = False
    await db.commit()
    loaded = await _load_user(db, user.id)
    assert loaded is not None
    return user_to_response(loaded)


async def _validate_roles(db: AsyncSession, roles: list[str]) -> None:
    valid = {role.value for role in RoleName}
    unknown = set(roles) - valid
    if unknown:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Rôles invalides : {', '.join(sorted(unknown))}",
        )

    for role_name in roles:
        role = await db.scalar(select(Role).where(Role.name == role_name))
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Rôle introuvable : {role_name}",
            )
