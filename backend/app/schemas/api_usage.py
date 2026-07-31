from pydantic import BaseModel


class EndpointUsage(BaseModel):
    path: str
    count: int


class DailyUsage(BaseModel):
    date: str
    count: int


class ApiUsageStatsResponse(BaseModel):
    period_days: int
    total_requests: int
    errors_4xx: int
    errors_5xx: int
    latency_p95_ms: int
    top_endpoints: list[EndpointUsage]
    daily_requests: list[DailyUsage]
