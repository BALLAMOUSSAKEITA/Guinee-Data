import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class ReportUpdateRequest(BaseModel):
    status: str | None = None
    assigned_to: uuid.UUID | None = None
    resolution_note: str | None = None
    hide_content: bool = False


class CommentModerateRequest(BaseModel):
    action: str = Field(pattern="^(hide|restore|delete)$")


class ReportItemResponse(BaseModel):
    id: uuid.UUID
    report_type: str
    target_type: str
    target_id: uuid.UUID
    description: str
    status: str
    auto_flagged: bool
    assigned_to: uuid.UUID | None
    resolution_note: str | None
    created_at: datetime
    resolved_at: datetime | None
    reporter_email: str | None


class FlaggedCommentResponse(BaseModel):
    id: uuid.UUID
    content: str
    status: str
    created_at: datetime
    author_email: str | None
    dataset_id: uuid.UUID | None
    reuse_id: uuid.UUID | None


class ModerationQueueResponse(BaseModel):
    reports: list[ReportItemResponse]
    flagged_comments: list[FlaggedCommentResponse]
    pending_datasets: list[dict]
    pending_reuses: list[dict]


class AuditLogResponse(BaseModel):
    id: uuid.UUID
    action: str
    resource_type: str
    resource_id: str | None
    details: dict | None
    ip_address: str | None
    created_at: datetime
    user_email: str | None


class AuditLogListResponse(BaseModel):
    items: list[AuditLogResponse]
    total: int
    page: int
    page_size: int


class PermissionsMatrixResponse(BaseModel):
    roles: list[str]
    permissions: list[str]
    matrix: dict[str, list[str]]
