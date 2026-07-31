import uuid
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class ArticleType(StrEnum):
    NEWS = "news"
    SUCCESS_STORY = "success_story"
    EVENT = "event"


class ArticleStatus(StrEnum):
    DRAFT = "draft"
    PUBLISHED = "published"


class NewsArticleResponse(BaseModel):
    id: uuid.UUID
    title: str
    slug: str
    excerpt: str
    content: str | None = None
    article_type: str
    status: str | None = None
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime | None = None
    author_name: str | None = None


class NewsArticleListResponse(BaseModel):
    items: list[NewsArticleResponse]
    total: int
    page: int
    page_size: int


class NewsArticleCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    excerpt: str = Field(min_length=20, max_length=500)
    content: str = Field(min_length=50)
    article_type: ArticleType = ArticleType.NEWS
    status: ArticleStatus = ArticleStatus.DRAFT


class NewsArticleUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    excerpt: str | None = Field(default=None, min_length=20, max_length=500)
    content: str | None = Field(default=None, min_length=50)
    article_type: ArticleType | None = None
    status: ArticleStatus | None = None
