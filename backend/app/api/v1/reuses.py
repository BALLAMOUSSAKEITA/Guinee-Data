from typing import Annotated
import uuid

from fastapi import APIRouter, Depends, File, Query, UploadFile
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import CurrentUser, OptionalUser
from app.database import get_db
from app.schemas.reuse import (
    ReuseCreate,
    ReuseLikeResponse,
    ReuseListResponse,
    ReuseResponse,
    ReuseUpdate,
)
from app.services import reuse_service as service
from app.services.storage_service import upload_file

router = APIRouter(prefix="/reuses", tags=["reuses"])

ALLOWED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/jpg", "image/webp"}
MAX_IMAGE_SIZE = 2 * 1024 * 1024


@router.get("", response_model=ReuseListResponse)
async def list_reuses(
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    q: str | None = None,
    type: str | None = None,
    theme: str | None = None,
    sort: str = Query("recent", pattern="^(recent|popular)$"),
    mine: bool = False,
    user: OptionalUser = None,
) -> ReuseListResponse:
    if mine:
        if user is None:
            raise HTTPException(status_code=401, detail="Authentification requise")
        status = None
        author_id = user.id
    else:
        status = "published"
        author_id = None
    items, total = await service.list_reuses(
        db, page, page_size, q, type, theme, status, author_id, sort
    )
    serialized = []
    for r in items:
        serialized.append(ReuseResponse(**await service.serialize_reuse_with_likes(db, r, user)))
    return ReuseListResponse(
        items=serialized,
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=ReuseResponse, status_code=201)
async def create_reuse(
    data: ReuseCreate,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ReuseResponse:
    reuse = await service.create_reuse(db, user, data)
    return ReuseResponse(**service.serialize_reuse(reuse))


@router.get("/{slug}", response_model=ReuseResponse)
async def get_reuse(
    slug: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: OptionalUser = None,
) -> ReuseResponse:
    reuse = await service.get_reuse(db, slug, user)
    return ReuseResponse(**await service.serialize_reuse_with_likes(db, reuse, user))


@router.post("/{slug}/like", response_model=ReuseLikeResponse)
async def toggle_reuse_like(
    slug: str,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ReuseLikeResponse:
    result = await service.toggle_like(db, slug, user)
    return ReuseLikeResponse(**result)


@router.patch("/{slug}", response_model=ReuseResponse)
async def update_reuse(
    slug: str,
    data: ReuseUpdate,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ReuseResponse:
    reuse = await service.update_reuse(db, slug, user, data)
    return ReuseResponse(**service.serialize_reuse(reuse))


@router.post("/{slug}/submit", response_model=ReuseResponse)
async def submit_reuse(
    slug: str,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ReuseResponse:
    reuse = await service.submit_reuse(db, slug, user)
    return ReuseResponse(**service.serialize_reuse(reuse))


@router.post("/{slug}/image", response_model=ReuseResponse)
async def upload_reuse_image(
    slug: str,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    file: UploadFile = File(...),
) -> ReuseResponse:
    from fastapi import HTTPException

    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Format non supporté (PNG, JPG, WEBP)")
    content = await file.read()
    if len(content) > MAX_IMAGE_SIZE:
        raise HTTPException(status_code=400, detail="Fichier trop volumineux (max 2 Mo)")
    url, _ = await upload_file(content, file.filename or "capture", file.content_type or "image/png")
    reuse = await service.set_reuse_image(db, slug, user, url)
    return ReuseResponse(**service.serialize_reuse(reuse))
