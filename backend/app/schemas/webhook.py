import uuid
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field, HttpUrl, field_validator


class WebhookEvent(StrEnum):
    DATASET_PUBLISHED = "dataset.published"
    DATASET_UPDATED = "dataset.updated"
    RESOURCE_UPDATED = "resource.updated"


WEBHOOK_EVENTS = [e.value for e in WebhookEvent]


class WebhookCreate(BaseModel):
    url: HttpUrl
    events: list[str] = Field(min_length=1)

    @field_validator("events")
    @classmethod
    def validate_events(cls, v: list[str]) -> list[str]:
        for event in v:
            if event not in WEBHOOK_EVENTS:
                raise ValueError(f"Événement invalide: {event}")
        return v


class WebhookUpdate(BaseModel):
    url: HttpUrl | None = None
    events: list[str] | None = None
    active: bool | None = None

    @field_validator("events")
    @classmethod
    def validate_events(cls, v: list[str] | None) -> list[str] | None:
        if v is None:
            return v
        for event in v:
            if event not in WEBHOOK_EVENTS:
                raise ValueError(f"Événement invalide: {event}")
        return v


class WebhookResponse(BaseModel):
    id: uuid.UUID
    url: str
    secret_prefix: str
    events: list[str]
    active: bool
    created_at: datetime


class WebhookCreatedResponse(WebhookResponse):
    secret: str


class WebhookDeliveryResponse(BaseModel):
    id: uuid.UUID
    event: str
    status: str
    response_code: int | None
    attempts: int
    created_at: datetime
    delivered_at: datetime | None

    model_config = {"from_attributes": True}
