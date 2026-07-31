import uuid
from datetime import date, datetime
from enum import StrEnum

from pydantic import BaseModel, Field, HttpUrl, field_validator


class DatasetStatus(StrEnum):
    DRAFT = "draft"
    PENDING = "pending"
    PUBLISHED = "published"
    REJECTED = "rejected"
    ARCHIVED = "archived"


class ResourceType(StrEnum):
    FILE = "file"
    URL = "url"
    API = "api"


class ResourceFormat(StrEnum):
    CSV = "csv"
    JSON = "json"
    XLSX = "xlsx"
    PDF = "pdf"
    GEOJSON = "geojson"
    XML = "xml"
    ZIP = "zip"


class UpdateFrequency(StrEnum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"
    IRREGULAR = "irregular"


class ThemeResponse(BaseModel):
    id: int
    name: str
    slug: str
    description: str | None

    model_config = {"from_attributes": True}


class LicenseResponse(BaseModel):
    id: int
    name: str
    slug: str
    url: str | None
    description: str | None

    model_config = {"from_attributes": True}


class ResourceVersionResponse(BaseModel):
    id: uuid.UUID
    version_number: int
    storage_url: str
    checksum: str
    size_bytes: int
    changelog: str | None
    created_at: datetime
    created_by_name: str | None = None

    model_config = {"from_attributes": True}


class ResourceResponse(BaseModel):
    id: uuid.UUID
    title: str
    description: str | None
    format: str
    size_bytes: int | None
    storage_url: str | None
    external_url: str | None
    checksum: str | None
    resource_type: str
    created_at: datetime
    versions: list[ResourceVersionResponse] = []

    model_config = {"from_attributes": True}


class DatasetCreate(BaseModel):
    title: str = Field(min_length=3, max_length=500)
    description: str = Field(min_length=100)
    keywords: list[str] = Field(min_length=1)
    license_id: int
    organization_id: uuid.UUID
    theme_ids: list[int] = Field(min_length=1)
    temporal_coverage_start: date | None = None
    temporal_coverage_end: date | None = None
    update_frequency: UpdateFrequency | None = None

    @field_validator("keywords")
    @classmethod
    def normalize_keywords(cls, v: list[str]) -> list[str]:
        cleaned = [k.strip().lower() for k in v if k.strip()]
        if not cleaned:
            raise ValueError("Au moins un mot-clé requis")
        return cleaned


class DatasetUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=500)
    description: str | None = Field(default=None, min_length=100)
    keywords: list[str] | None = None
    license_id: int | None = None
    theme_ids: list[int] | None = None
    temporal_coverage_start: date | None = None
    temporal_coverage_end: date | None = None
    update_frequency: UpdateFrequency | None = None
    status: DatasetStatus | None = None
    data_schema: dict | None = None
    data_dictionary: list[dict] | None = None
    scheduled_publish_at: datetime | None = None


class DatasetRejectRequest(BaseModel):
    reason: str = Field(min_length=10)


class DatasetResponse(BaseModel):
    id: uuid.UUID
    title: str
    slug: str
    description: str
    keywords: list[str]
    license_id: int
    license_name: str | None = None
    organization_id: uuid.UUID
    organization_name: str | None = None
    organization_slug: str | None = None
    organization_certified: bool = False
    theme_ids: list[int] = []
    theme_names: list[str] = []
    temporal_coverage_start: date | None
    temporal_coverage_end: date | None
    update_frequency: str | None
    status: str
    data_schema: dict | None = Field(default=None, serialization_alias="schema")
    data_dictionary: list | None = None
    rejection_reason: str | None = None
    submitted_at: datetime | None = None
    view_count: int = 0
    download_count: int = 0
    quality_score: int | None = None
    quality_badge: bool = False
    bbox: list[float] | None = None
    scheduled_publish_at: datetime | None = None
    resource_formats: list[str] = []
    resources: list[ResourceResponse] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DatasetListResponse(BaseModel):
    items: list[DatasetResponse]
    total: int
    page: int
    page_size: int


class ResourceFileCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None


class ResourceUrlCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    url: HttpUrl
    format: ResourceFormat
