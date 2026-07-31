"""Publication planifiée des jeux de données."""

import asyncio
import logging
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database import async_session
from app.models import Dataset, OrganizationMember, User
from app.schemas.dataset import DatasetStatus
from app.schemas.organization import OrgMemberRole

logger = logging.getLogger(__name__)

POLL_INTERVAL_SECONDS = 60


async def process_scheduled_publications() -> int:
    """Publie les jeux dont scheduled_publish_at est dépassé."""
    now = datetime.now(timezone.utc)
    published = 0

    async with async_session() as db:
        result = await db.scalars(
            select(Dataset)
            .options(
                selectinload(Dataset.themes),
                selectinload(Dataset.resources),
                selectinload(Dataset.license),
                selectinload(Dataset.organization),
            )
            .where(
                Dataset.scheduled_publish_at.isnot(None),
                Dataset.scheduled_publish_at <= now,
                Dataset.status.in_([DatasetStatus.DRAFT.value, DatasetStatus.PENDING.value]),
            )
        )
        datasets = list(result.all())

        for dataset in datasets:
            dataset.status = DatasetStatus.PUBLISHED.value
            dataset.scheduled_publish_at = None
            dataset.rejection_reason = None

            from app.services.audit_service import log_audit
            from app.services.catalog_service import update_search_vector
            from app.services.notification_service import (
                notify_dataset_approved,
                notify_dataset_published_to_subscribers,
            )
            from app.services.webhook_service import dispatch_dataset_published

            await log_audit(db, dataset.id, None, "scheduled_publish", "Publication planifiée")
            await update_search_vector(db, dataset.id)
            await db.commit()

            loaded = await db.scalar(
                select(Dataset)
                .options(
                    selectinload(Dataset.themes),
                    selectinload(Dataset.resources),
                    selectinload(Dataset.license),
                    selectinload(Dataset.organization),
                )
                .where(Dataset.id == dataset.id)
            )
            if loaded is None:
                continue

            creator = await db.scalar(
                select(User)
                .join(OrganizationMember, OrganizationMember.user_id == User.id)
                .where(
                    OrganizationMember.organization_id == loaded.organization_id,
                    OrganizationMember.role == OrgMemberRole.ORG_ADMIN.value,
                )
                .limit(1)
            )
            await notify_dataset_published_to_subscribers(db, loaded, None, None)
            if creator:
                await notify_dataset_approved(
                    db, creator.email, loaded.title, creator.id, None
                )
            await dispatch_dataset_published(db, loaded, None)
            published += 1
            logger.info("Published scheduled dataset: %s", loaded.slug)

    return published


async def run_scheduler_loop() -> None:
    while True:
        try:
            count = await process_scheduled_publications()
            if count:
                logger.info("Scheduler: %d dataset(s) published", count)
        except Exception:
            logger.exception("Scheduler error")
        await asyncio.sleep(POLL_INTERVAL_SECONDS)
