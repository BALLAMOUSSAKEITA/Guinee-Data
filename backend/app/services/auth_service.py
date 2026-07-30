import logging
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import settings
from app.core.rate_limit import check_login_rate_limit, reset_login_rate_limit
from app.core.security import (
    create_access_token,
    create_refresh_token_value,
    hash_password,
    hash_token,
    verify_password,
)
from app.models import RefreshToken, Role, User, UserRole
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse

logger = logging.getLogger(__name__)


async def _load_user_with_roles(db: AsyncSession, user_id) -> User | None:
    result = await db.execute(
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.roles).selectinload(UserRole.role))
    )
    return result.scalar_one_or_none()


async def create_token_pair(db: AsyncSession, user: User) -> TokenResponse:
    roles = [user_role.role.name for user_role in user.roles]
    access_token = create_access_token(str(user.id), extra={"roles": roles})

    refresh_value = create_refresh_token_value()
    refresh_token = RefreshToken(
        user_id=user.id,
        token_hash=hash_token(refresh_value),
        expires_at=datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days),
    )
    db.add(refresh_token)
    await db.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_value,
        token_type="bearer",
        expires_in=settings.access_token_expire_minutes * 60,
    )


async def register(db: AsyncSession, data: RegisterRequest) -> TokenResponse:
    existing = await db.scalar(select(User).where(User.email == data.email.lower()))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Un compte existe déjà avec cet email",
        )

    default_role = await db.scalar(select(Role).where(Role.name == "utilisateur"))
    if default_role is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Rôle par défaut introuvable. Exécutez le seed.",
        )

    user = User(
        email=data.email.lower(),
        password_hash=hash_password(data.password),
        first_name=data.first_name,
        last_name=data.last_name,
        is_active=True,
    )
    db.add(user)
    await db.flush()
    db.add(UserRole(user_id=user.id, role_id=default_role.id))
    await db.commit()

    user = await _load_user_with_roles(db, user.id)
    assert user is not None
    return await create_token_pair(db, user)


async def login(db: AsyncSession, request: Request, data: LoginRequest) -> TokenResponse:
    check_login_rate_limit(request)

    user = await db.scalar(select(User).where(User.email == data.email.lower()))
    if user is None or not verify_password(data.password, user.password_hash):
        logger.warning("Tentative de connexion échouée pour %s", data.email.lower())
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Compte désactivé",
        )

    reset_login_rate_limit(request)
    user = await _load_user_with_roles(db, user.id)
    assert user is not None
    return await create_token_pair(db, user)


async def refresh(db: AsyncSession, refresh_token: str) -> TokenResponse:
    token_hash = hash_token(refresh_token)
    now = datetime.now(UTC)

    result = await db.execute(
        select(RefreshToken)
        .where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > now,
        )
        .options(selectinload(RefreshToken.user).selectinload(User.roles).selectinload(UserRole.role))
    )
    stored = result.scalar_one_or_none()

    if stored is None or not stored.user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token invalide ou expiré",
        )

    stored.revoked_at = now
    await db.commit()

    return await create_token_pair(db, stored.user)


async def logout(db: AsyncSession, refresh_token: str) -> None:
    token_hash = hash_token(refresh_token)
    stored = await db.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
        )
    )
    if stored:
        stored.revoked_at = datetime.now(UTC)
        await db.commit()
