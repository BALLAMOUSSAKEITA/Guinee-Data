import uuid

from fastapi import HTTPException
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Comment, Dataset, Report, Reuse, User
from app.schemas.community import ReportCreate, ReportStatus, ReportTargetType
from app.schemas.dataset import DatasetStatus
from app.schemas.reuse import ReuseStatus


async def _validate_target(
    db: AsyncSession, target_type: ReportTargetType, target_id: uuid.UUID
) -> None:
    if target_type == ReportTargetType.DATASET:
        ds = await db.get(Dataset, target_id)
        if ds is None or ds.status != DatasetStatus.PUBLISHED.value:
            raise HTTPException(status_code=404, detail="Cible introuvable")
    elif target_type == ReportTargetType.REUSE:
        reuse = await db.get(Reuse, target_id)
        if reuse is None or reuse.status != ReuseStatus.PUBLISHED.value:
            raise HTTPException(status_code=404, detail="Cible introuvable")
    elif target_type == ReportTargetType.COMMENT:
        comment = await db.get(Comment, target_id)
        if comment is None or comment.status not in ("visible",):
            raise HTTPException(status_code=404, detail="Cible introuvable")


async def create_report(db: AsyncSession, user: User, data: ReportCreate) -> Report:
    await _validate_target(db, data.target_type, data.target_id)

    existing = await db.scalar(
        select(Report).where(
            Report.user_id == user.id,
            Report.target_type == data.target_type.value,
            Report.target_id == data.target_id,
            Report.status.in_([ReportStatus.OPEN.value, ReportStatus.IN_PROGRESS.value]),
        )
    )
    if existing:
        raise HTTPException(status_code=400, detail="Signalement déjà ouvert pour cette cible")

    report = Report(
        report_type=data.report_type.value,
        target_type=data.target_type.value,
        target_id=data.target_id,
        description=data.description.strip(),
        user_id=user.id,
        status=ReportStatus.OPEN.value,
    )
    db.add(report)
    await db.flush()

    count = int(
        await db.scalar(
            select(func.count(Report.id)).where(
                Report.target_type == data.target_type.value,
                Report.target_id == data.target_id,
                Report.status.in_([ReportStatus.OPEN.value, ReportStatus.IN_PROGRESS.value]),
            )
        )
        or 0
    )
    if count > 3:
        await db.execute(
            update(Report)
            .where(
                Report.target_type == data.target_type.value,
                Report.target_id == data.target_id,
                Report.status == ReportStatus.OPEN.value,
            )
            .values(status=ReportStatus.IN_PROGRESS.value, auto_flagged=True)
        )
        report.auto_flagged = True
        report.status = ReportStatus.IN_PROGRESS.value

    await db.commit()
    await db.refresh(report)
    return report
