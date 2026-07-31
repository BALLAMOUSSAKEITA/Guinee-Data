from pydantic import BaseModel


class ThemeFacet(BaseModel):
    id: int
    name: str
    slug: str
    count: int


class FormatFacet(BaseModel):
    format: str
    count: int


class CatalogFacetsResponse(BaseModel):
    themes: list[ThemeFacet]
    formats: list[FormatFacet]


class CatalogStatsResponse(BaseModel):
    datasets: int
    organizations: int
    downloads: int
    views: int
