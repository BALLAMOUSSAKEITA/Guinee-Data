from pydantic import BaseModel


class DatasetDataResponse(BaseModel):
    items: list[dict]
    total: int
    page: int
    page_size: int
    columns: list[str] | None = None
