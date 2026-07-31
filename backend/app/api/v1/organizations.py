import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import CurrentUser, RequireAdmin
from app.core.permissions import RoleName
from app.database import get_db
from app.models import User
from app.schemas.organization import (
    MemberAddRequest,
    MemberResponse,
    MemberUpdateRequest,
    OrganizationCreate,
    OrganizationListResponse,
    OrganizationResponse,
    OrganizationUpdate,
)
from app.schemas.stats import OrgStatsResponse
from app.services import organization_service as org_service
from app.services import stats_service
from app.services.storage_service import upload_file

router = APIRouter(prefix="/organizations", tags=["organizations"])

ALLOWED_LOGO_TYPES = {"image/png", "image/jpeg", "image/jpg", "image/svg+xml"}
MAX_LOGO_SIZE = 2 * 1024 * 1024  # 2 Mo


def _is_platform_admin(user: User) -> bool:
    return any(ur.role.name == RoleName.ADMIN.value for ur in user.roles)


@router.get("", response_model=OrganizationListResponse)
async def list_organizations(
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    q: str | None = None,
    org_type: str | None = None,
) -> OrganizationListResponse:
    orgs, total = await org_service.list_organizations(db, page, page_size, q, org_type)
    return OrganizationListResponse(
        items=[org_service.serialize_org(o) for o in orgs],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=OrganizationResponse, status_code=201)
async def create_organization(
    data: OrganizationCreate,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> OrganizationResponse:
    org = await org_service.create_organization(db, user, data)
    return org_service.serialize_org(org)


@router.get("/{slug}", response_model=OrganizationResponse)
async def get_organization(
    slug: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> OrganizationResponse:
    org = await org_service.get_public_organization(db, slug)
    return org_service.serialize_org(org)


@router.get("/{slug}/stats", response_model=OrgStatsResponse)
async def get_organization_stats(
    slug: str,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> OrgStatsResponse:
    data = await stats_service.get_org_stats(db, slug, user, _is_platform_admin(user))
    return OrgStatsResponse(**data)


@router.patch("/{org_id}", response_model=OrganizationResponse)
async def update_organization(
    org_id: uuid.UUID,
    data: OrganizationUpdate,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> OrganizationResponse:
    org = await org_service.update_organization(db, org_id, user, data, _is_platform_admin(user))
    return org_service.serialize_org(org)


@router.post("/{org_id}/logo", response_model=OrganizationResponse)
async def upload_logo(
    org_id: uuid.UUID,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    file: UploadFile = File(...),
) -> OrganizationResponse:
    if file.content_type not in ALLOWED_LOGO_TYPES:
        from fastapi import HTTPException

        raise HTTPException(status_code=400, detail="Format non supporté (PNG, JPG, SVG)")

    content = await file.read()
    if len(content) > MAX_LOGO_SIZE:
        from fastapi import HTTPException

        raise HTTPException(status_code=400, detail="Fichier trop volumineux (max 2 Mo)")

    url, _checksum = await upload_file(content, file.filename or "logo", file.content_type or "image/png")
    org = await org_service.set_organization_logo(db, org_id, user, url, _is_platform_admin(user))
    return org_service.serialize_org(org)


@router.delete("/{org_id}", status_code=204)
async def suspend_organization(
    org_id: uuid.UUID,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    await org_service.suspend_organization(db, org_id)


@router.get("/{org_id}/members", response_model=list[MemberResponse])
async def list_members(
    org_id: uuid.UUID,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[MemberResponse]:
    await org_service.ensure_can_manage_members(
        db, org_id, user, _is_platform_admin(user)
    )
    rows = await org_service.list_members(db, org_id)
    return [
        MemberResponse(
            user_id=member.user_id,
            email=user.email,
            first_name=user.first_name,
            last_name=user.last_name,
            role=member.role,
        )
        for member, user in rows
    ]


@router.post("/{org_id}/members", response_model=MemberResponse, status_code=201)
async def add_member(
    org_id: uuid.UUID,
    data: MemberAddRequest,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> MemberResponse:
    member = await org_service.add_member(db, org_id, user, data, _is_platform_admin(user))
    target = await db.get(User, member.user_id)
    assert target is not None
    return MemberResponse(
        user_id=member.user_id,
        email=target.email,
        first_name=target.first_name,
        last_name=target.last_name,
        role=member.role,
    )


@router.patch("/{org_id}/members/{user_id}", status_code=204)
async def update_member(
    org_id: uuid.UUID,
    user_id: uuid.UUID,
    data: MemberUpdateRequest,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    await org_service.update_member_role(db, org_id, user_id, user, data, _is_platform_admin(user))


@router.delete("/{org_id}/members/{user_id}", status_code=204)
async def remove_member(
    org_id: uuid.UUID,
    user_id: uuid.UUID,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    await org_service.remove_member(db, org_id, user_id, user, _is_platform_admin(user))


@router.post("/{org_id}/members/{user_id}/transfer-admin", status_code=204)
async def transfer_org_admin(
    org_id: uuid.UUID,
    user_id: uuid.UUID,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    await org_service.transfer_org_admin(db, org_id, user_id, user, _is_platform_admin(user))
