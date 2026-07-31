import uuid
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field, HttpUrl


class OrgType(StrEnum):
    MINISTERE = "ministere"
    AGENCE = "agence"
    COLLECTIVITE = "collectivite"
    AUTRE = "autre"


class OrgStatus(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    SUSPENDED = "suspended"


class OrgMemberRole(StrEnum):
    ORG_ADMIN = "org_admin"
    CONTRIBUTOR = "contributor"
    READER = "reader"


class OrganizationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    description: str | None = None
    website: HttpUrl | None = None
    org_type: OrgType = OrgType.AUTRE


class OrganizationUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = None
    website: HttpUrl | None = None
    org_type: OrgType | None = None
    status: OrgStatus | None = None


class OrganizationResponse(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    description: str | None
    logo_url: str | None
    website: str | None
    org_type: str | None
    status: str
    certified: bool = False
    certified_at: datetime | None = None
    dataset_count: int = 0
    member_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class OrganizationListResponse(BaseModel):
    items: list[OrganizationResponse]
    total: int
    page: int
    page_size: int


class MemberAddRequest(BaseModel):
    email: str
    role: OrgMemberRole = OrgMemberRole.CONTRIBUTOR


class MemberUpdateRequest(BaseModel):
    role: OrgMemberRole


class MemberResponse(BaseModel):
    user_id: uuid.UUID
    email: str
    first_name: str | None
    last_name: str | None
    role: str

    model_config = {"from_attributes": True}
