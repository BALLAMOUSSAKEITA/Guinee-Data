import uuid
from datetime import datetime, timedelta, timezone

from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Dataset, DownloadEvent, OrganizationMember, User
from app.schemas.dataset import DatasetStatus
from app.schemas.organization import OrgMemberRole
from app.services.dataset_service import PUBLISH_ROLES, serialize_dataset

PUBLISH_ROLES_SET = PUBLISH_ROLES


async def get_producer_dashboard(db: AsyncSession, user: User) -> dict:
    org_ids = await db.scalars(
        select(OrganizationMember.organization_id).where(
            OrganizationMember.user_id == user.id,
            OrganizationMember.role.in_(list(PUBLISH_ROLES_SET)),
        )
    )
    user_org_ids = list(org_ids.all())
    if not user_org_ids:
        return _empty_dashboard()

    base_filter = Dataset.organization_id.in_(user_org_ids)

    async def count_status(status: str) -> int:
        return int(
            await db.scalar(
                select(func.count(Dataset.id)).where(base_filter, Dataset.status == status)
            )
            or 0
        )

    published = await count_status(DatasetStatus.PUBLISHED.value)
    pending = await count_status(DatasetStatus.PENDING.value)
    draft = await count_status(DatasetStatus.DRAFT.value)
    rejected = await count_status(DatasetStatus.REJECTED.value)

    totals = await db.execute(
        select(
            func.coalesce(func.sum(Dataset.view_count), 0),
            func.coalesce(func.sum(Dataset.download_count), 0),
        ).where(base_filter)
    )
    total_views, total_downloads = totals.one()

    since = datetime.now(timezone.utc) - timedelta(days=30)
    chart_result = await db.execute(
        select(
            func.date(DownloadEvent.downloaded_at).label("day"),
            func.count().label("count"),
        )
        .join(Dataset, Dataset.id == DownloadEvent.dataset_id)
        .where(Dataset.organization_id.in_(user_org_ids), DownloadEvent.downloaded_at >= since)
        .group_by(func.date(DownloadEvent.downloaded_at))
        .order_by(func.date(DownloadEvent.downloaded_at))
    )
    downloads_chart = [
        {"date": str(row.day), "count": row.count} for row in chart_result.all()
    ]

    recent_result = await db.execute(
        select(Dataset)
        .options(
            selectinload(Dataset.themes),
            selectinload(Dataset.resources),
            selectinload(Dataset.license),
            selectinload(Dataset.organization),
        )
        .where(base_filter)
        .order_by(Dataset.updated_at.desc())
        .limit(5)
    )
    recent = [serialize_dataset(d) for d in recent_result.scalars().all()]

    return {
        "stats": {
            "published": published,
            "pending": pending,
            "draft": draft + rejected,
            "total_views": int(total_views),
            "total_downloads": int(total_downloads),
        },
        "downloads_chart": downloads_chart,
        "recent_datasets": recent,
    }


def _empty_dashboard() -> dict:
    return {
        "stats": {
            "published": 0,
            "pending": 0,
            "draft": 0,
            "total_views": 0,
            "total_downloads": 0,
        },
        "downloads_chart": [],
        "recent_datasets": [],
    }


async def get_dataset_audit(db: AsyncSession, dataset_id: uuid.UUID) -> list[dict]:
    from app.models import DatasetAudit, User as UserModel

    result = await db.execute(
        select(DatasetAudit, UserModel.email)
        .outerjoin(UserModel, UserModel.id == DatasetAudit.user_id)
        .where(DatasetAudit.dataset_id == dataset_id)
        .order_by(DatasetAudit.created_at.desc())
        .limit(20)
    )
    return [
        {
            "action": audit.action,
            "details": audit.details,
            "user_email": email,
            "created_at": audit.created_at.isoformat(),
        }
        for audit, email in result.all()
    ]


async def get_stale_datasets(db: AsyncSession, user: User) -> list[dict]:
    """Jeux non mis à jour depuis plus d'un an."""
    from app.services.quality_service import is_stale

    org_ids = await db.scalars(
        select(OrganizationMember.organization_id).where(
            OrganizationMember.user_id == user.id,
            OrganizationMember.role.in_(list(PUBLISH_ROLES_SET)),
        )
    )
    user_org_ids = list(org_ids.all())
    if not user_org_ids:
        return []

    result = await db.scalars(
        select(Dataset)
        .options(selectinload(Dataset.organization))
        .where(Dataset.organization_id.in_(user_org_ids))
        .order_by(Dataset.updated_at.asc())
    )
    stale = []
    for ds in result.all():
        if is_stale(ds):
            stale.append(
                {
                    "slug": ds.slug,
                    "title": ds.title,
                    "status": ds.status,
                    "updated_at": ds.updated_at.isoformat() if ds.updated_at else None,
                    "organization_name": ds.organization.name if ds.organization else None,
                }
            )
    return stale
