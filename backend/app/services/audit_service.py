import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import DatasetAudit


async def log_audit(
    db: AsyncSession,
    dataset_id: uuid.UUID,
    user_id: uuid.UUID | None,
    action: str,
    details: str | None = None,
) -> None:
    db.add(
        DatasetAudit(
            dataset_id=dataset_id,
            user_id=user_id,
            action=action,
            details=details,
        )
    )
