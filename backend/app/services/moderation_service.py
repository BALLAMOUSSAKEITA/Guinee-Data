import uuid
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Comment, Dataset, Report, Reuse, User
from app.schemas.community import CommentStatus, ReportStatus
from app.schemas.dataset import DatasetStatus
from app.schemas.reuse import ReuseStatus
from app.services.platform_audit_service import log_platform_audit


async def list_reports(
    db: AsyncSession,
    status: str | None = None,
    page: int = 1,
    page_size: int = 50,
) -> tuple[list[dict], int]:
    filters = []
    if status:
        statuses = [s.strip() for s in status.split(",")]
        filters.append(Report.status.in_(statuses))
    else:
        filters.append(
            Report.status.in_([ReportStatus.OPEN.value, ReportStatus.IN_PROGRESS.value])
        )

    total = int(await db.scalar(select(func.count(Report.id)).where(*filters)) or 0)
    result = await db.execute(
        select(Report)
        .options(selectinload(Report.reporter))
        .where(*filters)
        .order_by(Report.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = []
    for report in result.scalars().all():
        items.append(_serialize_report(report))
    return items, total


def _serialize_report(report: Report) -> dict:
    return {
        "id": report.id,
        "report_type": report.report_type,
        "target_type": report.target_type,
        "target_id": report.target_id,
        "description": report.description,
        "status": report.status,
        "auto_flagged": report.auto_flagged,
        "assigned_to": report.assigned_to,
        "resolution_note": report.resolution_note,
        "created_at": report.created_at,
        "resolved_at": report.resolved_at,
        "reporter_email": report.reporter.email if report.reporter else None,
    }


async def update_report(
    db: AsyncSession,
    report_id: uuid.UUID,
    admin: User,
    status: str | None = None,
    assigned_to: uuid.UUID | None = None,
    resolution_note: str | None = None,
    hide_content: bool = False,
    ip_address: str | None = None,
    background_tasks=None,
) -> dict:
    report = await db.scalar(
        select(Report)
        .options(selectinload(Report.reporter))
        .where(Report.id == report_id)
    )
    if report is None:
        raise HTTPException(status_code=404, detail="Signalement introuvable")

    if status:
        if status not in (
            ReportStatus.RESOLVED.value,
            ReportStatus.REJECTED.value,
            ReportStatus.IN_PROGRESS.value,
        ):
            raise HTTPException(status_code=400, detail="Statut invalide")
        report.status = status
        if status in (ReportStatus.RESOLVED.value, ReportStatus.REJECTED.value):
            report.resolved_at = datetime.now(timezone.utc)
        if resolution_note:
            report.resolution_note = resolution_note

    if assigned_to is not None:
        report.assigned_to = assigned_to

    if hide_content and report.target_type == "comment":
        comment = await db.get(Comment, report.target_id)
        if comment:
            comment.status = CommentStatus.HIDDEN.value

    await log_platform_audit(
        db,
        action=f"report_{report.status}",
        resource_type="report",
        resource_id=report.id,
        user_id=admin.id,
        details={"target_type": report.target_type, "target_id": str(report.target_id)},
        ip_address=ip_address,
    )

    if status == ReportStatus.RESOLVED.value and report.reporter:
        from app.services.notification_service import notify_report_resolved

        await notify_report_resolved(
            db,
            report.reporter.email,
            report.report_type,
            report.reporter.id,
            background_tasks,
        )

    await db.commit()
    await db.refresh(report, ["reporter"])
    return _serialize_report(report)


async def list_flagged_comments(db: AsyncSession) -> list[dict]:
    comment_ids = await db.scalars(
        select(Report.target_id).where(
            Report.target_type == "comment",
            Report.status.in_([ReportStatus.OPEN.value, ReportStatus.IN_PROGRESS.value]),
        )
    )
    ids = list(set(comment_ids.all()))
    if not ids:
        return []

    result = await db.execute(
        select(Comment)
        .options(selectinload(Comment.author))
        .where(Comment.id.in_(ids), Comment.status != CommentStatus.DELETED.value)
    )
    return [
        {
            "id": c.id,
            "content": c.content,
            "status": c.status,
            "created_at": c.created_at,
            "author_email": c.author.email if c.author else None,
            "dataset_id": c.dataset_id,
            "reuse_id": c.reuse_id,
        }
        for c in result.scalars().all()
    ]


async def moderate_comment(
    db: AsyncSession,
    comment_id: uuid.UUID,
    admin: User,
    action: str,
    ip_address: str | None = None,
) -> None:
    comment = await db.get(Comment, comment_id)
    if comment is None:
        raise HTTPException(status_code=404, detail="Commentaire introuvable")

    if action == "hide":
        comment.status = CommentStatus.HIDDEN.value
    elif action == "restore":
        comment.status = CommentStatus.VISIBLE.value
    elif action == "delete":
        comment.status = CommentStatus.DELETED.value
    else:
        raise HTTPException(status_code=400, detail="Action invalide")

    await log_platform_audit(
        db,
        action=f"comment_{action}",
        resource_type="comment",
        resource_id=comment_id,
        user_id=admin.id,
        ip_address=ip_address,
    )
    await db.commit()


async def get_moderation_queue(db: AsyncSession) -> dict:
    reports, _ = await list_reports(db)
    flagged = await list_flagged_comments(db)

    pending_datasets = await db.scalars(
        select(Dataset).where(Dataset.status == DatasetStatus.PENDING.value).limit(20)
    )
    pending_reuses = await db.scalars(
        select(Reuse).where(Reuse.status == ReuseStatus.PENDING.value).limit(20)
    )

    return {
        "reports": reports,
        "flagged_comments": flagged,
        "pending_datasets": [
            {"slug": d.slug, "title": d.title, "submitted_at": d.submitted_at}
            for d in pending_datasets.all()
        ],
        "pending_reuses": [
            {"slug": r.slug, "title": r.title, "submitted_at": r.submitted_at}
            for r in pending_reuses.all()
        ],
    }


async def list_audit_logs(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 50,
    user_id: uuid.UUID | None = None,
    action: str | None = None,
    since: datetime | None = None,
) -> tuple[list[dict], int]:
    from app.models import AuditLog

    filters = []
    if user_id:
        filters.append(AuditLog.user_id == user_id)
    if action:
        filters.append(AuditLog.action.ilike(f"%{action}%"))
    if since:
        filters.append(AuditLog.created_at >= since)

    total = int(
        await db.scalar(select(func.count(AuditLog.id)).where(*filters)) or 0
    )
    result = await db.execute(
        select(AuditLog, User.email)
        .outerjoin(User, User.id == AuditLog.user_id)
        .where(*filters)
        .order_by(AuditLog.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = [
        {
            "id": log.id,
            "action": log.action,
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "details": log.details,
            "ip_address": log.ip_address,
            "created_at": log.created_at,
            "user_email": email,
        }
        for log, email in result.all()
    ]
    return items, total
