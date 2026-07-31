import uuid
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field, HttpUrl, field_validator


class ReuseType(StrEnum):
    APPLICATION = "application"
    VISUALISATION = "visualisation"
    ANALYSE = "analyse"
    AUTRE = "autre"


class ReuseStatus(StrEnum):
    DRAFT = "draft"
    PENDING = "pending"
    PUBLISHED = "published"
    REJECTED = "rejected"


class ReuseDatasetSummary(BaseModel):
    id: uuid.UUID
    title: str
    slug: str

    model_config = {"from_attributes": True}


class ReuseAuthorSummary(BaseModel):
    id: uuid.UUID
    email: str
    first_name: str | None
    last_name: str | None


class ReuseResponse(BaseModel):
    id: uuid.UUID
    title: str
    slug: str
    description: str
    url: str
    image_url: str | None
    reuse_type: str
    status: str
    rejection_reason: str | None = None
    submitted_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
    author: ReuseAuthorSummary | None = None
    datasets: list[ReuseDatasetSummary] = []
    like_count: int = 0
    liked_by_user: bool = False

    model_config = {"from_attributes": True}


class ReuseListResponse(BaseModel):
    items: list[ReuseResponse]
    total: int
    page: int
    page_size: int


class ReuseCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str = Field(min_length=50)
    url: HttpUrl
    reuse_type: ReuseType
    dataset_ids: list[uuid.UUID] = Field(min_length=1)

    @field_validator("dataset_ids")
    @classmethod
    def unique_datasets(cls, v: list[uuid.UUID]) -> list[uuid.UUID]:
        if len(v) != len(set(v)):
            raise ValueError("Jeux de données en double")
        return v


class ReuseUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = Field(default=None, min_length=50)
    url: HttpUrl | None = None
    reuse_type: ReuseType | None = None
    dataset_ids: list[uuid.UUID] | None = Field(default=None, min_length=1)


class ReuseLikeResponse(BaseModel):
    liked: bool
    like_count: int


class ReuseRejectRequest(BaseModel):
    reason: str = Field(min_length=10)
