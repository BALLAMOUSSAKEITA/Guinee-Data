"""Modèles Pydantic pour les réponses API."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field, model_validator


class OrganizationSummary(BaseModel):
    name: str | None = None
    slug: str | None = None


class Resource(BaseModel):
    id: uuid.UUID
    title: str
    format: str
    size_bytes: int | None = None
    resource_type: str = "file"


class Dataset(BaseModel):
    id: uuid.UUID
    title: str
    slug: str
    description: str
    keywords: list[str] = Field(default_factory=list)
    license_name: str | None = None
    organization_id: uuid.UUID | None = None
    organization_name: str | None = None
    organization_slug: str | None = None
    theme_names: list[str] = Field(default_factory=list)
    status: str = "published"
    view_count: int = 0
    download_count: int = 0
    resource_formats: list[str] = Field(default_factory=list)
    resources: list[Resource] = Field(default_factory=list)
    created_at: datetime | None = None
    updated_at: datetime | None = None
    organization: OrganizationSummary | None = None

    @model_validator(mode="after")
    def _attach_organization(self) -> Dataset:
        if self.organization is None and (self.organization_name or self.organization_slug):
            self.organization = OrganizationSummary(
                name=self.organization_name,
                slug=self.organization_slug,
            )
        return self


class Organization(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    description: str | None = None
    org_type: str | None = None
    status: str = "active"
    certified: bool = False
    dataset_count: int = 0
    member_count: int = 0
    created_at: datetime | None = None
    updated_at: datetime | None = None


class DatasetListPage(BaseModel):
    items: list[Dataset]
    total: int
    page: int
    page_size: int


class OrganizationListPage(BaseModel):
    items: list[Organization]
    total: int
    page: int
    page_size: int
