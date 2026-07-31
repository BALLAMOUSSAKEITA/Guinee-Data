import time
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Dataset, DatasetAudit, DownloadEvent, Organization, OrganizationMember, Reuse, User
from app.schemas.dataset import DatasetStatus
from app.schemas.organization import OrgMemberRole
from app.services import catalog_service
from app.services import reuse_service

_CACHE: dict[str, tuple[float, dict]] = {}
CACHE_TTL = 300


def _pct_change(current: int, previous: int) -> float | None:
    if previous == 0:
        return None if current == 0 else 100.0
    return round(((current - previous) / previous) * 100, 1)


def _period_start(period: str) -> datetime:
    now = datetime.now(timezone.utc)
    if period == "quarter":
        return now - timedelta(days=90)
    if period == "year":
        return now - timedelta(days=365)
    return now - timedelta(days=30)


async def get_global_stats(db: AsyncSession) -> dict:
    from app.services.cache_service import cache_get, cache_set

    redis_cached = cache_get("stats:global")
    if redis_cached is not None:
        return redis_cached

    now = time.time()
    cached = _CACHE.get("global")
    if cached and now - cached[0] < CACHE_TTL:
        return cached[1]

    base = await catalog_service.get_catalog_stats(db)
    reuses_count = await reuse_service.count_published_reuses(db)
    estimated_visitors = max(0, int(base["views"] / 3)) if base["views"] else 0

    pub_result = await db.execute(
        text("""
            SELECT to_char(date_trunc('month', updated_at), 'YYYY-MM') AS month, COUNT(*) AS count
            FROM datasets
            WHERE status = :status
            GROUP BY date_trunc('month', updated_at)
            ORDER BY month DESC
            LIMIT 12
        """),
        {"status": DatasetStatus.PUBLISHED.value},
    )
    publications_by_month = [
        {"month": row.month, "count": row.count} for row in reversed(pub_result.fetchall())
    ]

    top_result = await db.execute(
        select(Dataset.title, Dataset.slug, Dataset.download_count, Dataset.view_count)
        .where(Dataset.status == DatasetStatus.PUBLISHED.value)
        .order_by(Dataset.download_count.desc())
        .limit(10)
    )
    top_datasets = [
        {
            "title": row.title,
            "slug": row.slug,
            "downloads": int(row.download_count),
            "views": int(row.view_count),
        }
        for row in top_result.all()
    ]

    themes = await catalog_service.get_theme_facets(db)
    themes_distribution = [
        {"name": t["name"], "slug": t["slug"], "count": t["count"]}
        for t in themes
        if t["count"] > 0
    ]

    data = {
        "kpis": {
            "datasets": base["datasets"],
            "organizations": base["organizations"],
            "reuses": reuses_count,
            "downloads": base["downloads"],
            "views": base["views"],
            "estimated_visitors": estimated_visitors,
        },
        "publications_by_month": publications_by_month,
        "top_datasets": top_datasets,
        "themes_distribution": themes_distribution,
    }
    cache_set("stats:global", data)
    _CACHE["global"] = (now, data)
    return data


async def get_org_stats(
    db: AsyncSession, slug: str, user: User, is_platform_admin: bool
) -> dict:
    org = await db.scalar(select(Organization).where(Organization.slug == slug))
    if org is None or org.status != "active":
        raise HTTPException(status_code=404, detail="Organisation introuvable")

    if not is_platform_admin:
        member = await db.scalar(
            select(OrganizationMember).where(
                OrganizationMember.organization_id == org.id,
                OrganizationMember.user_id == user.id,
            )
        )
        if member is None or member.role != OrgMemberRole.ORG_ADMIN.value:
            raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    org_filter = Dataset.organization_id == org.id
    published = int(
        await db.scalar(
            select(func.count(Dataset.id)).where(
                org_filter, Dataset.status == DatasetStatus.PUBLISHED.value
            )
        )
        or 0
    )
    totals = await db.execute(
        select(
            func.coalesce(func.sum(Dataset.view_count), 0),
            func.coalesce(func.sum(Dataset.download_count), 0),
        ).where(org_filter, Dataset.status == DatasetStatus.PUBLISHED.value)
    )
    total_views, total_downloads = totals.one()

    now = datetime.now(timezone.utc)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    prev_start = (month_start - timedelta(days=1)).replace(day=1)

    async def month_metrics(start: datetime, end: datetime) -> tuple[int, int, int]:
        pub = int(
            await db.scalar(
                select(func.count(Dataset.id)).where(
                    org_filter,
                    Dataset.status == DatasetStatus.PUBLISHED.value,
                    Dataset.updated_at >= start,
                    Dataset.updated_at < end,
                )
            )
            or 0
        )
        dl = int(
            await db.scalar(
                select(func.count())
                .select_from(DownloadEvent)
                .join(Dataset, Dataset.id == DownloadEvent.dataset_id)
                .where(
                    Dataset.organization_id == org.id,
                    DownloadEvent.downloaded_at >= start,
                    DownloadEvent.downloaded_at < end,
                )
            )
            or 0
        )
        views_approx = int(
            await db.scalar(
                select(func.coalesce(func.sum(Dataset.view_count), 0)).where(
                    org_filter,
                    Dataset.status == DatasetStatus.PUBLISHED.value,
                    Dataset.updated_at >= start,
                    Dataset.updated_at < end,
                )
            )
            or 0
        )
        return pub, views_approx, dl

    cur_pub, cur_views, cur_dl = await month_metrics(month_start, now + timedelta(days=1))
    prev_pub, prev_views, prev_dl = await month_metrics(prev_start, month_start)

    popular = await db.execute(
        select(Dataset.title, Dataset.slug, Dataset.download_count, Dataset.view_count)
        .where(org_filter, Dataset.status == DatasetStatus.PUBLISHED.value)
        .order_by(Dataset.download_count.desc())
        .limit(1)
    )
    popular_row = popular.first()
    popular_dataset = (
        {
            "title": popular_row.title,
            "slug": popular_row.slug,
            "downloads": int(popular_row.download_count),
            "views": int(popular_row.view_count),
        }
        if popular_row
        else None
    )

    since = now - timedelta(days=30)
    chart_result = await db.execute(
        select(
            func.date(DownloadEvent.downloaded_at).label("day"),
            func.count().label("count"),
        )
        .join(Dataset, Dataset.id == DownloadEvent.dataset_id)
        .where(Dataset.organization_id == org.id, DownloadEvent.downloaded_at >= since)
        .group_by(func.date(DownloadEvent.downloaded_at))
        .order_by(func.date(DownloadEvent.downloaded_at))
    )
    downloads_chart = [
        {"date": str(row.day), "count": row.count} for row in chart_result.all()
    ]

    return {
        "organization_name": org.name,
        "organization_slug": org.slug,
        "metrics": {
            "published": published,
            "total_views": int(total_views),
            "total_downloads": int(total_downloads),
            "published_change_pct": _pct_change(cur_pub, prev_pub),
            "views_change_pct": _pct_change(cur_views, prev_views),
            "downloads_change_pct": _pct_change(cur_dl, prev_dl),
        },
        "popular_dataset": popular_dataset,
        "downloads_chart": downloads_chart,
    }


async def get_user_contributions(db: AsyncSession, user: User) -> dict:
    org_ids = await db.scalars(
        select(OrganizationMember.organization_id).where(
            OrganizationMember.user_id == user.id
        )
    )
    user_org_ids = list(org_ids.all())
    if not user_org_ids:
        return {"datasets": [], "reuses_count": 0, "recent_activity": []}

    ds_result = await db.execute(
        select(Dataset, Organization.name)
        .join(Organization, Organization.id == Dataset.organization_id)
        .where(Dataset.organization_id.in_(user_org_ids))
        .order_by(Dataset.updated_at.desc())
        .limit(50)
    )
    datasets = [
        {
            "title": ds.title,
            "slug": ds.slug,
            "status": ds.status,
            "view_count": int(ds.view_count),
            "download_count": int(ds.download_count),
            "organization_name": org_name,
        }
        for ds, org_name in ds_result.all()
    ]

    audit_result = await db.execute(
        select(DatasetAudit, Dataset.title, Dataset.slug)
        .join(Dataset, Dataset.id == DatasetAudit.dataset_id)
        .where(DatasetAudit.user_id == user.id)
        .order_by(DatasetAudit.created_at.desc())
        .limit(10)
    )
    recent_activity = [
        {
            "action": audit.action,
            "dataset_title": title,
            "dataset_slug": slug,
            "created_at": audit.created_at.isoformat(),
        }
        for audit, title, slug in audit_result.all()
    ]

    reuses_count = int(
        await db.scalar(
            select(func.count(Reuse.id)).where(Reuse.author_id == user.id)
        )
        or 0
    )

    return {
        "datasets": datasets,
        "reuses_count": reuses_count,
        "recent_activity": recent_activity,
    }


async def export_stats_csv(db: AsyncSession, period: str) -> str:
    start = _period_start(period)
    global_stats = await get_global_stats(db)

    downloads_in_period = int(
        await db.scalar(
            select(func.count())
            .select_from(DownloadEvent)
            .where(DownloadEvent.downloaded_at >= start)
        )
        or 0
    )
    publications_in_period = int(
        await db.scalar(
            select(func.count(Dataset.id)).where(
                Dataset.status == DatasetStatus.PUBLISHED.value,
                Dataset.updated_at >= start,
            )
        )
        or 0
    )

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Rapport statistiques Data Guinée"])
    writer.writerow(["Période", period])
    writer.writerow(["Généré le", datetime.now(timezone.utc).isoformat()])
    writer.writerow([])
    writer.writerow(["Métrique", "Valeur"])
    writer.writerow(["Jeux publiés (total)", global_stats["kpis"]["datasets"]])
    writer.writerow(["Publications période", publications_in_period])
    writer.writerow(["Organisations actives", global_stats["kpis"]["organizations"]])
    writer.writerow(["Téléchargements (total)", global_stats["kpis"]["downloads"]])
    writer.writerow(["Téléchargements (période)", downloads_in_period])
    writer.writerow(["Consultations (total)", global_stats["kpis"]["views"]])
    writer.writerow(["Visiteurs estimés", global_stats["kpis"]["estimated_visitors"]])
    writer.writerow(["Réutilisations", global_stats["kpis"]["reuses"]])
    writer.writerow([])
    writer.writerow(["Top jeux — titre", "slug", "téléchargements", "vues"])
    for ds in global_stats["top_datasets"]:
        writer.writerow([ds["title"], ds["slug"], ds["downloads"], ds["views"]])

    org_result = await db.execute(
        select(
            Organization.name,
            Organization.slug,
            func.count(Dataset.id).label("published"),
            func.coalesce(func.sum(Dataset.download_count), 0).label("downloads"),
            func.coalesce(func.sum(Dataset.view_count), 0).label("views"),
        )
        .outerjoin(
            Dataset,
            (Dataset.organization_id == Organization.id)
            & (Dataset.status == DatasetStatus.PUBLISHED.value),
        )
        .where(Organization.status == "active")
        .group_by(Organization.id, Organization.name, Organization.slug)
        .order_by(Organization.name)
    )
    writer.writerow([])
    writer.writerow(["Organisation", "slug", "jeux publiés", "téléchargements", "vues"])
    for row in org_result.all():
        writer.writerow([row.name, row.slug, row.published, row.downloads, row.views])

    return buffer.getvalue()
