"""Observabilité Prometheus."""

import time

from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.api_rate_limit import _get_redis
from app.database import get_db

router = APIRouter()

_START_TIME = time.time()


@router.get("/metrics")
async def prometheus_metrics(db: AsyncSession = Depends(get_db)) -> PlainTextResponse:
    lines: list[str] = []

    uptime = time.time() - _START_TIME
    lines.append("# HELP dataguinee_uptime_seconds Process uptime")
    lines.append("# TYPE dataguinee_uptime_seconds gauge")
    lines.append(f"dataguinee_uptime_seconds {uptime:.2f}")

    redis_ok = 0
    client = _get_redis()
    if client is not None:
        try:
            client.ping()
            redis_ok = 1
        except Exception:
            redis_ok = 0
    lines.append("# HELP dataguinee_redis_up Redis availability")
    lines.append("# TYPE dataguinee_redis_up gauge")
    lines.append(f"dataguinee_redis_up {redis_ok}")

    db_ok = 0
    try:
        await db.execute(text("SELECT 1"))
        db_ok = 1
    except Exception:
        pass
    lines.append("# HELP dataguinee_database_up Database availability")
    lines.append("# TYPE dataguinee_database_up gauge")
    lines.append(f"dataguinee_database_up {db_ok}")

    from app.models import Dataset, Organization, Reuse
    from app.schemas.dataset import DatasetStatus

    datasets = await db.scalar(
        select(func.count()).select_from(Dataset).where(Dataset.status == DatasetStatus.PUBLISHED.value)
    ) or 0
    orgs = await db.scalar(
        select(func.count()).select_from(Organization).where(Organization.status == "active")
    ) or 0
    reuses = await db.scalar(
        select(func.count()).select_from(Reuse).where(Reuse.status == "published")
    ) or 0

    lines.append("# HELP dataguinee_datasets_published Published datasets count")
    lines.append("# TYPE dataguinee_datasets_published gauge")
    lines.append(f"dataguinee_datasets_published {datasets}")

    lines.append("# HELP dataguinee_organizations_active Active organizations count")
    lines.append("# TYPE dataguinee_organizations_active gauge")
    lines.append(f"dataguinee_organizations_active {orgs}")

    lines.append("# HELP dataguinee_reuses_published Published reuses count")
    lines.append("# TYPE dataguinee_reuses_published gauge")
    lines.append(f"dataguinee_reuses_published {reuses}")

    lines.append(f"# dataguinee_info{{version=\"{settings.app_version}\"}} 1")

    return PlainTextResponse("\n".join(lines) + "\n", media_type="text/plain; version=0.0.4")
