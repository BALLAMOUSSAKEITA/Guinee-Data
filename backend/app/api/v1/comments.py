import uuid
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import CurrentUser, RequireAdmin
from app.database import get_db
from app.schemas.community import CommentCreate, CommentListResponse, CommentResponse
from app.services import comment_service

router = APIRouter(tags=["comments"])


@router.get("/datasets/{slug}/comments", response_model=CommentListResponse)
async def list_dataset_comments(
    slug: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort: str = Query("date"),
) -> CommentListResponse:
    data = await comment_service.list_dataset_comments(db, slug, page, page_size, sort)
    return CommentListResponse(**data)


@router.post("/datasets/{slug}/comments", response_model=CommentResponse, status_code=201)
async def create_dataset_comment(
    slug: str,
    data: CommentCreate,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    background_tasks: BackgroundTasks,
) -> CommentResponse:
    comment = await comment_service.create_dataset_comment(
        db, slug, user, data, background_tasks
    )
    return CommentResponse(**comment)


@router.get("/reuses/{slug}/comments", response_model=CommentListResponse)
async def list_reuse_comments(
    slug: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> CommentListResponse:
    data = await comment_service.list_reuse_comments(db, slug, page, page_size)
    return CommentListResponse(**data)


@router.post("/reuses/{slug}/comments", response_model=CommentResponse, status_code=201)
async def create_reuse_comment(
    slug: str,
    data: CommentCreate,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CommentResponse:
    comment = await comment_service.create_reuse_comment(db, slug, user, data)
    return CommentResponse(**comment)


@router.delete("/comments/{comment_id}", status_code=204)
async def delete_comment(
    comment_id: uuid.UUID,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    await comment_service.delete_comment(db, comment_id, user)


@router.post("/comments/{comment_id}/solution", response_model=CommentResponse)
async def mark_solution(
    comment_id: uuid.UUID,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CommentResponse:
    comment = await comment_service.mark_comment_solution(db, comment_id, user)
    return CommentResponse(**comment)


@router.post("/admin/comments/{comment_id}/hide", status_code=204)
async def hide_comment(
    comment_id: uuid.UUID,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    await comment_service.hide_comment(db, comment_id)
