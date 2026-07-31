from pydantic import BaseModel


class GlobalKpis(BaseModel):
    datasets: int
    organizations: int
    reuses: int
    downloads: int
    views: int
    estimated_visitors: int


class MonthlyPublication(BaseModel):
    month: str
    count: int


class TopDataset(BaseModel):
    title: str
    slug: str
    downloads: int
    views: int


class ThemeDistribution(BaseModel):
    name: str
    slug: str
    count: int


class GlobalStatsResponse(BaseModel):
    kpis: GlobalKpis
    publications_by_month: list[MonthlyPublication]
    top_datasets: list[TopDataset]
    themes_distribution: list[ThemeDistribution]


class OrgStatsMetrics(BaseModel):
    published: int
    total_views: int
    total_downloads: int
    published_change_pct: float | None
    views_change_pct: float | None
    downloads_change_pct: float | None


class OrgPopularDataset(BaseModel):
    title: str
    slug: str
    downloads: int
    views: int


class OrgStatsResponse(BaseModel):
    organization_name: str
    organization_slug: str
    metrics: OrgStatsMetrics
    popular_dataset: OrgPopularDataset | None
    downloads_chart: list[dict]


class UserDatasetContribution(BaseModel):
    title: str
    slug: str
    status: str
    view_count: int
    download_count: int
    organization_name: str


class UserActivityEntry(BaseModel):
    action: str
    dataset_title: str
    dataset_slug: str
    created_at: str


class UserContributionsResponse(BaseModel):
    datasets: list[UserDatasetContribution]
    reuses_count: int
    recent_activity: list[UserActivityEntry]
