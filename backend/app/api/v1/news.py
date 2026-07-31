from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.news import NewsArticleListResponse, NewsArticleResponse
from app.services import news_service

router = APIRouter(prefix="/news", tags=["news"])


@router.get("", response_model=NewsArticleListResponse)
async def list_news(
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    type: str | None = None,
) -> NewsArticleListResponse:
    items, total = await news_service.list_published(db, page, page_size, type)
    return NewsArticleListResponse(
        items=[NewsArticleResponse(**news_service.serialize_article(a)) for a in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{slug}", response_model=NewsArticleResponse)
async def get_news_article(
    slug: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> NewsArticleResponse:
    article = await news_service.get_published_by_slug(db, slug)
    data = news_service.serialize_article(article)
    return NewsArticleResponse(**data)
