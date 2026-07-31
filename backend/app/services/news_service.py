"""Service actualités / blog."""

import uuid
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import NewsArticle, User
from app.schemas.news import NewsArticleCreate, NewsArticleUpdate
from app.services.cache_service import invalidate_news_cache
from app.utils.slug import unique_slug


def serialize_article(article: NewsArticle) -> dict:
    author = article.author
    return {
        "id": article.id,
        "title": article.title,
        "slug": article.slug,
        "excerpt": article.excerpt,
        "content": article.content,
        "article_type": article.article_type,
        "status": article.status,
        "published_at": article.published_at,
        "created_at": article.created_at,
        "updated_at": article.updated_at,
        "author_name": (
            f"{author.first_name or ''} {author.last_name or ''}".strip() or author.email
            if author
            else None
        ),
    }


async def list_published(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 10,
    article_type: str | None = None,
) -> tuple[list[NewsArticle], int]:
    filters = [NewsArticle.status == "published"]
    if article_type:
        filters.append(NewsArticle.article_type == article_type)

    total = await db.scalar(
        select(func.count()).select_from(NewsArticle).where(*filters)
    ) or 0

    result = await db.scalars(
        select(NewsArticle)
        .options(selectinload(NewsArticle.author))
        .where(*filters)
        .order_by(NewsArticle.published_at.desc().nullslast(), NewsArticle.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return list(result.all()), int(total)


async def get_published_by_slug(db: AsyncSession, slug: str) -> NewsArticle:
    article = await db.scalar(
        select(NewsArticle)
        .options(selectinload(NewsArticle.author))
        .where(NewsArticle.slug == slug, NewsArticle.status == "published")
    )
    if article is None:
        raise HTTPException(status_code=404, detail="Article introuvable")
    return article


async def list_all_admin(
    db: AsyncSession, page: int = 1, page_size: int = 20
) -> tuple[list[NewsArticle], int]:
    total = await db.scalar(select(func.count()).select_from(NewsArticle)) or 0
    result = await db.scalars(
        select(NewsArticle)
        .options(selectinload(NewsArticle.author))
        .order_by(NewsArticle.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return list(result.all()), int(total)


async def create_article(
    db: AsyncSession, user: User, data: NewsArticleCreate
) -> NewsArticle:
    async def slug_exists(candidate: str) -> bool:
        return await db.scalar(select(NewsArticle.id).where(NewsArticle.slug == candidate)) is not None

    slug = await unique_slug(data.title, slug_exists)
    article = NewsArticle(
        title=data.title,
        slug=slug,
        excerpt=data.excerpt,
        content=data.content,
        article_type=data.article_type.value,
        status=data.status.value if data.status else "draft",
        author_id=user.id,
    )
    if article.status == "published":
        article.published_at = datetime.now(timezone.utc)
    db.add(article)
    await db.commit()
    invalidate_news_cache()
    loaded = await db.scalar(
        select(NewsArticle).options(selectinload(NewsArticle.author)).where(NewsArticle.id == article.id)
    )
    assert loaded is not None
    return loaded


async def update_article(
    db: AsyncSession, slug: str, data: NewsArticleUpdate
) -> NewsArticle:
    article = await db.scalar(
        select(NewsArticle).options(selectinload(NewsArticle.author)).where(NewsArticle.slug == slug)
    )
    if article is None:
        raise HTTPException(status_code=404, detail="Article introuvable")

    if data.title is not None:
        article.title = data.title
    if data.excerpt is not None:
        article.excerpt = data.excerpt
    if data.content is not None:
        article.content = data.content
    if data.article_type is not None:
        article.article_type = data.article_type.value
    if data.status is not None:
        was_published = article.status == "published"
        article.status = data.status.value
        if article.status == "published" and not was_published:
            article.published_at = datetime.now(timezone.utc)

    await db.commit()
    invalidate_news_cache()
    await db.refresh(article)
    return article


async def delete_article(db: AsyncSession, slug: str) -> None:
    article = await db.scalar(select(NewsArticle).where(NewsArticle.slug == slug))
    if article is None:
        raise HTTPException(status_code=404, detail="Article introuvable")
    await db.delete(article)
    await db.commit()
    invalidate_news_cache()
