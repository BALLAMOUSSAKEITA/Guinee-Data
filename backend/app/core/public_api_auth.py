"""Authentification pour routes API authentifiées (JWT ou clé API)."""

import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.database import get_db
from app.models import User
from app.services import api_key_service

security = HTTPBearer(auto_error=False)


async def get_api_authenticated_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentification requise",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    if token.startswith(api_key_service.API_KEY_PREFIX):
        api_key = await api_key_service.validate_api_key(db, token)
        if api_key is None:
            raise HTTPException(status_code=401, detail="Clé API invalide")
        user = await db.get(User, api_key.user_id)
        if user is None or not user.is_active:
            raise HTTPException(status_code=401, detail="Utilisateur introuvable")
        return user

    return await get_current_user(credentials, db)


ApiUser = Annotated[User, Depends(get_api_authenticated_user)]
