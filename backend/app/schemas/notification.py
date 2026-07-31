import uuid
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class SubscriptionTargetType(StrEnum):
    DATASET = "dataset"
    ORGANIZATION = "organization"


class NotificationType(StrEnum):
    DATASET_UPDATED = "dataset_updated"
    DATASET_PUBLISHED = "dataset_published"
    NEW_COMMENT = "new_comment"
    REPORT_RESOLVED = "report_resolved"
    ORGANIZATION_NEW_DATASET = "organization_new_dataset"
    DATASET_APPROVED = "dataset_approved"
    DATASET_REJECTED = "dataset_rejected"


NOTIFICATION_TYPES = [
    "dataset_updated",
    "dataset_published",
    "new_comment",
    "report_resolved",
    "organization_new_dataset",
    "dataset_approved",
    "dataset_rejected",
]


class SubscriptionCreate(BaseModel):
    target_type: SubscriptionTargetType
    target_id: uuid.UUID


class SubscriptionResponse(BaseModel):
    id: uuid.UUID
    target_type: str
    target_id: uuid.UUID
    target_name: str | None = None
    target_slug: str | None = None
    created_at: datetime


class NotificationResponse(BaseModel):
    id: uuid.UUID
    notification_type: str
    title: str
    message: str
    link: str | None
    read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class NotificationListResponse(BaseModel):
    items: list[NotificationResponse]
    total: int
    unread_count: int
    page: int
    page_size: int


class NotificationPreferencesResponse(BaseModel):
    preferences: dict[str, dict[str, bool]]


class NotificationPreferencesUpdate(BaseModel):
    preferences: dict[str, dict[str, bool]] = Field(default_factory=dict)
