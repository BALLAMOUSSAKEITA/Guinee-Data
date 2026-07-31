from pydantic import BaseModel


class AdvancedAnalyticsResponse(BaseModel):
    period_days: int
    top_searches: list[dict]
    top_searches_no_results: list[dict]
    funnel: dict
    download_heatmap: list[dict]
    download_origins: list[dict]


class GeoDatasetMarker(BaseModel):
    slug: str
    title: str
    bbox: list[float]


class GeoDatasetListResponse(BaseModel):
    items: list[GeoDatasetMarker]
    total: int
