from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import CurrentUser, RequireAdmin
from app.database import get_db
from app.schemas.news import (
    NewsArticleCreate,
    NewsArticleListResponse,
    NewsArticleResponse,
    NewsArticleUpdate,
)
from app.services import news_service

router = APIRouter()


@router.get("/news", response_model=NewsArticleListResponse)
async def admin_list_news(
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> NewsArticleListResponse:
    items, total = await news_service.list_all_admin(db, page, page_size)
    return NewsArticleListResponse(
        items=[NewsArticleResponse(**news_service.serialize_article(a)) for a in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("/news", response_model=NewsArticleResponse, status_code=201)
async def admin_create_news(
    data: NewsArticleCreate,
    user: CurrentUser,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> NewsArticleResponse:
    article = await news_service.create_article(db, user, data)
    return NewsArticleResponse(**news_service.serialize_article(article))


@router.patch("/news/{slug}", response_model=NewsArticleResponse)
async def admin_update_news(
    slug: str,
    data: NewsArticleUpdate,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> NewsArticleResponse:
    article = await news_service.update_article(db, slug, data)
    return NewsArticleResponse(**news_service.serialize_article(article))


@router.delete("/news/{slug}", status_code=204)
async def admin_delete_news(
    slug: str,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    await news_service.delete_article(db, slug)
