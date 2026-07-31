"""Notification stub — email integration planned for Sprint 12."""

import logging

logger = logging.getLogger(__name__)


async def notify_dataset_approved(email: str, dataset_title: str) -> None:
    logger.info("Notification: dataset approved — %s → %s", dataset_title, email)


async def notify_dataset_rejected(email: str, dataset_title: str, reason: str) -> None:
    logger.info("Notification: dataset rejected — %s → %s (%s)", dataset_title, email, reason)


async def notify_report_resolved(email: str, report_type: str) -> None:
    logger.info("Notification: report resolved — %s → %s", report_type, email)
