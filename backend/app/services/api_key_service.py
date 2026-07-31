import secrets
import uuid
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.api_rate_limit import cache_api_key_hash, uncache_api_key_hash
from app.core.security import hash_token
from app.models import ApiKey, User

API_KEY_PREFIX = "dg_live_"
MAX_KEYS_PER_USER = 5


def _generate_raw_key() -> str:
    return f"{API_KEY_PREFIX}{secrets.token_urlsafe(32)}"


async def list_api_keys(db: AsyncSession, user: User) -> list[ApiKey]:
    result = await db.scalars(
        select(ApiKey)
        .where(ApiKey.user_id == user.id, ApiKey.revoked_at.is_(None))
        .order_by(ApiKey.created_at.desc())
    )
    return list(result.all())


async def create_api_key(db: AsyncSession, user: User, name: str) -> tuple[ApiKey, str]:
    existing = await db.scalars(
        select(ApiKey).where(ApiKey.user_id == user.id, ApiKey.revoked_at.is_(None))
    )
    if len(list(existing.all())) >= MAX_KEYS_PER_USER:
        raise HTTPException(status_code=400, detail=f"Maximum {MAX_KEYS_PER_USER} clés actives")

    raw = _generate_raw_key()
    key_hash = hash_token(raw)
    prefix = raw[:12]

    api_key = ApiKey(user_id=user.id, key_hash=key_hash, key_prefix=prefix, name=name)
    db.add(api_key)
    await db.commit()
    await db.refresh(api_key)
    cache_api_key_hash(key_hash, str(api_key.id))
    return api_key, raw


async def revoke_api_key(db: AsyncSession, user: User, key_id: uuid.UUID) -> None:
    api_key = await db.scalar(
        select(ApiKey).where(ApiKey.id == key_id, ApiKey.user_id == user.id)
    )
    if api_key is None or api_key.revoked_at is not None:
        raise HTTPException(status_code=404, detail="Clé API introuvable")
    api_key.revoked_at = datetime.now(timezone.utc)
    uncache_api_key_hash(api_key.key_hash)
    await db.commit()


async def validate_api_key(db: AsyncSession, raw_key: str) -> ApiKey | None:
    if not raw_key.startswith(API_KEY_PREFIX):
        return None
    key_hash = hash_token(raw_key)
    api_key = await db.scalar(
        select(ApiKey).where(ApiKey.key_hash == key_hash, ApiKey.revoked_at.is_(None))
    )
    if api_key is None:
        return None
    await db.execute(
        update(ApiKey)
        .where(ApiKey.id == api_key.id)
        .values(last_used_at=datetime.now(timezone.utc))
    )
    await db.commit()
    cache_api_key_hash(key_hash, str(api_key.id))
    return api_key
