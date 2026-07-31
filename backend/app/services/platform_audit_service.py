import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AuditLog


async def log_platform_audit(
    db: AsyncSession,
    action: str,
    resource_type: str,
    resource_id: str | uuid.UUID | None = None,
    user_id: uuid.UUID | None = None,
    details: dict | None = None,
    ip_address: str | None = None,
) -> None:
    db.add(
        AuditLog(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=str(resource_id) if resource_id else None,
            details=details,
            ip_address=ip_address,
        )
    )
