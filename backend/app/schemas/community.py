import uuid
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class CommentStatus(StrEnum):
    VISIBLE = "visible"
    HIDDEN = "hidden"
    DELETED = "deleted"


class ReportType(StrEnum):
    DATA_QUALITY = "qualite_donnees"
    METADATA_ERROR = "erreur_metadonnees"
    BROKEN_LINK = "lien_casse"
    INAPPROPRIATE = "contenu_inapproprie"
    OTHER = "autre"


class ReportTargetType(StrEnum):
    DATASET = "dataset"
    REUSE = "reuse"
    COMMENT = "comment"


class ReportStatus(StrEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    REJECTED = "rejected"


class CommentAuthor(BaseModel):
    id: uuid.UUID
    email: str
    first_name: str | None
    last_name: str | None


class CommentResponse(BaseModel):
    id: uuid.UUID
    content: str
    status: str
    is_solution: bool
    created_at: datetime
    author: CommentAuthor
    replies: list["CommentResponse"] = []


class CommentListResponse(BaseModel):
    items: list[CommentResponse]
    total: int
    page: int
    page_size: int


class CommentCreate(BaseModel):
    content: str = Field(min_length=2, max_length=2000)
    parent_id: uuid.UUID | None = None


class ReportCreate(BaseModel):
    report_type: ReportType
    target_type: ReportTargetType
    target_id: uuid.UUID
    description: str = Field(min_length=10, max_length=2000)


class ReportResponse(BaseModel):
    id: uuid.UUID
    report_type: str
    target_type: str
    target_id: uuid.UUID
    description: str
    status: str
    auto_flagged: bool
    created_at: datetime

    model_config = {"from_attributes": True}
