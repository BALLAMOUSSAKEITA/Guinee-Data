import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import ApiRequestLog


async def log_request(
    db: AsyncSession,
    method: str,
    path: str,
    status_code: int,
    latency_ms: int,
    api_key_id: uuid.UUID | None = None,
    ip_address: str | None = None,
) -> None:
    entry = ApiRequestLog(
        method=method,
        path=path,
        status_code=status_code,
        latency_ms=latency_ms,
        api_key_id=api_key_id,
        ip_address=ip_address,
    )
    db.add(entry)
    await db.commit()


async def get_usage_stats(db: AsyncSession, days: int = 7) -> dict:
    since = datetime.now(timezone.utc) - timedelta(days=days)

    total = await db.scalar(
        select(func.count(ApiRequestLog.id)).where(ApiRequestLog.created_at >= since)
    ) or 0

    errors_4xx = await db.scalar(
        select(func.count(ApiRequestLog.id)).where(
            ApiRequestLog.created_at >= since,
            ApiRequestLog.status_code >= 400,
            ApiRequestLog.status_code < 500,
        )
    ) or 0

    errors_5xx = await db.scalar(
        select(func.count(ApiRequestLog.id)).where(
            ApiRequestLog.created_at >= since,
            ApiRequestLog.status_code >= 500,
        )
    ) or 0

    top_endpoints = await db.execute(
        select(ApiRequestLog.path, func.count(ApiRequestLog.id).label("cnt"))
        .where(ApiRequestLog.created_at >= since)
        .group_by(ApiRequestLog.path)
        .order_by(func.count(ApiRequestLog.id).desc())
        .limit(10)
    )
    endpoints = [{"path": row.path, "count": row.cnt} for row in top_endpoints.all()]

    latencies = await db.scalars(
        select(ApiRequestLog.latency_ms)
        .where(ApiRequestLog.created_at >= since)
        .order_by(ApiRequestLog.latency_ms)
    )
    latency_list = list(latencies.all())
    p95 = 0
    if latency_list:
        idx = min(len(latency_list) - 1, int(len(latency_list) * 0.95))
        p95 = latency_list[idx]

    by_day = await db.execute(
        select(
            func.date_trunc("day", ApiRequestLog.created_at).label("day"),
            func.count(ApiRequestLog.id).label("cnt"),
        )
        .where(ApiRequestLog.created_at >= since)
        .group_by("day")
        .order_by("day")
    )
    daily = [
        {"date": row.day.date().isoformat() if row.day else "", "count": row.cnt}
        for row in by_day.all()
    ]

    return {
        "period_days": days,
        "total_requests": total,
        "errors_4xx": errors_4xx,
        "errors_5xx": errors_5xx,
        "latency_p95_ms": p95,
        "top_endpoints": endpoints,
        "daily_requests": daily,
    }
