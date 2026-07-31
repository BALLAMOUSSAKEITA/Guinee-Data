from pydantic import BaseModel


class PreviewTableResponse(BaseModel):
    type: str
    headers: list[str] = []
    rows: list[list[str]] = []
    data: object | None = None
    feature_count: int | None = None
    sample: list | None = None
    message: str | None = None
