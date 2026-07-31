from pydantic import BaseModel, Field

from app.schemas.dataset import DatasetResponse


class ProducerStats(BaseModel):
    published: int
    pending: int
    draft: int
    total_views: int
    total_downloads: int


class DownloadChartPoint(BaseModel):
    date: str
    count: int


class ProducerDashboardResponse(BaseModel):
    stats: ProducerStats
    downloads_chart: list[DownloadChartPoint]
    recent_datasets: list[DatasetResponse]


class AuditEntryResponse(BaseModel):
    action: str
    details: str | None
    user_email: str | None
    created_at: str


class ThemeCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    slug: str = Field(min_length=2, max_length=100)
    description: str | None = None


class ThemeUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = None


class LicenseCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    slug: str = Field(min_length=2, max_length=100)
    url: str | None = None
    description: str | None = None


class LicenseUpdate(BaseModel):
    name: str | None = None
    url: str | None = None
    description: str | None = None


class PlatformSettingsResponse(BaseModel):
    platform_name: str
    welcome_text: str
    support_email: str
    logo_url: str | None = None
    legal_notice: str = ""
    privacy_policy: str = ""
    max_upload_mb: int = 50
    blocked_words: list[str] = []
    maintenance_mode: bool = False
    maintenance_message: str = ""


class PlatformSettingsUpdate(BaseModel):
    platform_name: str | None = None
    welcome_text: str | None = None
    support_email: str | None = None
    logo_url: str | None = None
    legal_notice: str | None = None
    privacy_policy: str | None = None
    max_upload_mb: int | None = None
    blocked_words: list[str] | None = None
    maintenance_mode: bool | None = None
    maintenance_message: str | None = None


class RequestChangesRequest(BaseModel):
    message: str = Field(min_length=10)
