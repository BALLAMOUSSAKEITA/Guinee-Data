"""Tracking analytics anonymisé (RGPD)."""

import hashlib
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import AnalyticsEvent, Dataset, DownloadEvent
from app.schemas.dataset import DatasetStatus

EVENT_SEARCH = "search_query"
EVENT_VIEW = "dataset_view"
EVENT_DOWNLOAD = "download"
EVENT_API = "api_call"


def anonymize_ip(ip: str | None) -> str | None:
    if not ip:
        return None
    salt = settings.secret_key[:16]
    return hashlib.sha256(f"{salt}:{ip}".encode()).hexdigest()[:32]


def country_from_ip(ip: str | None) -> str | None:
    """Code pays anonymisé — placeholder sans GeoIP externe."""
    if not ip or ip in ("127.0.0.1", "::1"):
        return "GN"
    return None


async def track_event(
    db: AsyncSession,
    event_type: str,
    metadata: dict | None = None,
    ip: str | None = None,
    *,
    commit: bool = True,
) -> None:
    db.add(
        AnalyticsEvent(
            event_type=event_type,
            metadata=metadata or {},
            ip_hash=anonymize_ip(ip),
            country_code=country_from_ip(ip),
        )
    )
    if commit:
        await db.commit()


async def track_search(
    db: AsyncSession,
    query: str,
    results_count: int,
    ip: str | None = None,
) -> None:
    await track_event(
        db,
        EVENT_SEARCH,
        {"query": query.strip()[:200], "results_count": results_count},
        ip,
    )


async def get_advanced_analytics(db: AsyncSession, days: int = 30) -> dict:
    since = datetime.now(timezone.utc) - timedelta(days=days)

    top_searches_no_results = await db.execute(
        select(
            AnalyticsEvent.metadata["query"].astext.label("query"),
            func.count().label("count"),
        )
        .where(
            AnalyticsEvent.event_type == EVENT_SEARCH,
            AnalyticsEvent.created_at >= since,
            AnalyticsEvent.metadata["results_count"].astext == "0",
        )
        .group_by(AnalyticsEvent.metadata["query"].astext)
        .order_by(func.count().desc())
        .limit(10)
    )
    searches_no_results = [
        {"query": row.query, "count": row.count}
        for row in top_searches_no_results.fetchall()
        if row.query
    ]

    views = await db.scalar(
        select(func.count())
        .select_from(AnalyticsEvent)
        .where(AnalyticsEvent.event_type == EVENT_VIEW, AnalyticsEvent.created_at >= since)
    ) or 0
    downloads = await db.scalar(
        select(func.count())
        .select_from(AnalyticsEvent)
        .where(AnalyticsEvent.event_type == EVENT_DOWNLOAD, AnalyticsEvent.created_at >= since)
    ) or 0

    funnel = {
        "views": int(views),
        "downloads": int(downloads),
        "conversion_rate": round((downloads / views) * 100, 1) if views else 0.0,
    }

    heatmap_result = await db.execute(
        text("""
            SELECT t.name AS theme, to_char(de.downloaded_at, 'YYYY-MM') AS month, COUNT(*) AS count
            FROM download_events de
            JOIN datasets d ON d.id = de.dataset_id
            JOIN dataset_themes dt ON dt.dataset_id = d.id
            JOIN themes t ON t.id = dt.theme_id
            WHERE de.downloaded_at >= :since AND d.status = :status
            GROUP BY t.name, to_char(de.downloaded_at, 'YYYY-MM')
            ORDER BY month DESC, count DESC
        """),
        {"since": since, "status": DatasetStatus.PUBLISHED.value},
    )
    download_heatmap = [
        {"theme": row.theme, "month": row.month, "count": row.count}
        for row in heatmap_result.fetchall()
    ]

    origin_result = await db.execute(
        select(AnalyticsEvent.country_code, func.count().label("count"))
        .where(
            AnalyticsEvent.event_type == EVENT_DOWNLOAD,
            AnalyticsEvent.created_at >= since,
            AnalyticsEvent.country_code.isnot(None),
        )
        .group_by(AnalyticsEvent.country_code)
        .order_by(func.count().desc())
        .limit(20)
    )
    download_origins = [
        {"country_code": row.country_code, "count": row.count}
        for row in origin_result.fetchall()
    ]

    top_searches = await db.execute(
        select(
            AnalyticsEvent.metadata["query"].astext.label("query"),
            func.count().label("count"),
        )
        .where(AnalyticsEvent.event_type == EVENT_SEARCH, AnalyticsEvent.created_at >= since)
        .group_by(AnalyticsEvent.metadata["query"].astext)
        .order_by(func.count().desc())
        .limit(10)
    )
    top_searches_all = [
        {"query": row.query, "count": row.count}
        for row in top_searches.fetchall()
        if row.query
    ]

    return {
        "period_days": days,
        "top_searches": top_searches_all,
        "top_searches_no_results": searches_no_results,
        "funnel": funnel,
        "download_heatmap": download_heatmap,
        "download_origins": download_origins,
    }
