import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import RequireAdmin
from app.database import get_db
from app.schemas.organization import OrganizationListResponse, OrganizationResponse, OrganizationUpdate
from app.services import organization_service as org_service

router = APIRouter()


@router.get("/organizations", response_model=OrganizationListResponse)
async def list_all_organizations(
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    q: str | None = None,
    org_type: str | None = None,
) -> OrganizationListResponse:
    orgs, total = await org_service.list_organizations(
        db, page, page_size, q, org_type, include_suspended=True
    )
    return OrganizationListResponse(
        items=[org_service.serialize_org(o) for o in orgs],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.patch("/organizations/{org_id}", response_model=OrganizationResponse)
async def admin_update_organization(
    org_id: uuid.UUID,
    data: OrganizationUpdate,
    admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> OrganizationResponse:
    org = await org_service.update_organization(db, org_id, admin, data, is_platform_admin=True)
    return org_service.serialize_org(org)


@router.delete("/organizations/{org_id}", status_code=204)
async def admin_suspend_organization(
    org_id: uuid.UUID,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    await org_service.suspend_organization(db, org_id)


@router.post("/organizations/{org_id}/certify", response_model=OrganizationResponse)
async def certify_organization(
    org_id: uuid.UUID,
    admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> OrganizationResponse:
    org = await org_service.certify_organization(db, org_id, admin)
    return org_service.serialize_org(org)
