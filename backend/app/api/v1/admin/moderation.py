from typing import Annotated
import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import RequireAdmin
from app.core.rate_limit import client_ip
from app.database import get_db
from app.schemas.moderation import (
    AuditLogListResponse,
    CommentModerateRequest,
    ModerationQueueResponse,
    PermissionsMatrixResponse,
    ReportItemResponse,
    ReportUpdateRequest,
)
from app.core.permissions import ROLE_PERMISSIONS, RoleName
from app.services import moderation_service

router = APIRouter()


@router.get("/moderation/queue", response_model=ModerationQueueResponse)
async def get_moderation_queue(
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ModerationQueueResponse:
    data = await moderation_service.get_moderation_queue(db)
    return ModerationQueueResponse(**data)


@router.get("/reports", response_model=list[ReportItemResponse])
async def list_reports(
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    status: str | None = None,
) -> list[ReportItemResponse]:
    items, _ = await moderation_service.list_reports(db, status)
    return [ReportItemResponse(**i) for i in items]


@router.patch("/reports/{report_id}", response_model=ReportItemResponse)
async def update_report(
    report_id: uuid.UUID,
    data: ReportUpdateRequest,
    admin: RequireAdmin,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    background_tasks: BackgroundTasks,
) -> ReportItemResponse:
    result = await moderation_service.update_report(
        db,
        report_id,
        admin,
        data.status,
        data.assigned_to,
        data.resolution_note,
        data.hide_content,
        client_ip(request),
        background_tasks,
    )
    return ReportItemResponse(**result)


@router.patch("/comments/{comment_id}/moderate", status_code=204)
async def moderate_comment(
    comment_id: uuid.UUID,
    data: CommentModerateRequest,
    admin: RequireAdmin,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    await moderation_service.moderate_comment(
        db, comment_id, admin, data.action, client_ip(request)
    )


@router.get("/audit-logs", response_model=AuditLogListResponse)
async def list_audit_logs(
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    user_id: uuid.UUID | None = None,
    action: str | None = None,
) -> AuditLogListResponse:
    items, total = await moderation_service.list_audit_logs(
        db, page, page_size, user_id, action
    )
    return AuditLogListResponse(
        items=[item for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/permissions/matrix", response_model=PermissionsMatrixResponse)
async def permissions_matrix(_admin: RequireAdmin) -> PermissionsMatrixResponse:
    roles = [r.value for r in RoleName]
    all_perms: set[str] = set()
    matrix: dict[str, list[str]] = {}
    for role, perms in ROLE_PERMISSIONS.items():
        matrix[role.value] = sorted(perms)
        all_perms.update(perms)
    return PermissionsMatrixResponse(
        roles=roles,
        permissions=sorted(all_perms),
        matrix=matrix,
    )
