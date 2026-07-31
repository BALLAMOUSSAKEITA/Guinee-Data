import uuid
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Organization, OrganizationMember, User
from app.schemas.organization import (
    MemberAddRequest,
    MemberUpdateRequest,
    OrganizationCreate,
    OrganizationResponse,
    OrganizationUpdate,
    OrgMemberRole,
    OrgStatus,
)
from app.utils.slug import unique_slug


def serialize_org(org: Organization, dataset_count: int = 0) -> OrganizationResponse:
    return OrganizationResponse(
        id=org.id,
        name=org.name,
        slug=org.slug,
        description=org.description,
        logo_url=org.logo_url,
        website=org.website,
        org_type=org.org_type,
        status=org.status,
        certified=org.certified,
        certified_at=org.certified_at,
        dataset_count=dataset_count,
        member_count=len(org.members),
        created_at=org.created_at,
        updated_at=org.updated_at,
    )


async def _get_org_by_slug(db: AsyncSession, slug: str) -> Organization | None:
    result = await db.execute(
        select(Organization)
        .options(selectinload(Organization.members))
        .where(Organization.slug == slug)
    )
    return result.scalar_one_or_none()


async def _get_org_by_id(db: AsyncSession, org_id: uuid.UUID) -> Organization | None:
    result = await db.execute(
        select(Organization)
        .options(selectinload(Organization.members))
        .where(Organization.id == org_id)
    )
    return result.scalar_one_or_none()


async def _user_org_role(db: AsyncSession, user_id: uuid.UUID, org_id: uuid.UUID) -> str | None:
    result = await db.scalar(
        select(OrganizationMember.role).where(
            OrganizationMember.user_id == user_id,
            OrganizationMember.organization_id == org_id,
        )
    )
    return result


async def create_organization(
    db: AsyncSession, user: User, data: OrganizationCreate
) -> Organization:
    async def slug_exists(slug: str) -> bool:
        return await db.scalar(select(Organization.id).where(Organization.slug == slug)) is not None

    slug = await unique_slug(data.name, slug_exists)
    org = Organization(
        name=data.name,
        slug=slug,
        description=data.description,
        website=str(data.website) if data.website else None,
        org_type=data.org_type.value,
        status=OrgStatus.ACTIVE.value,
    )
    db.add(org)
    await db.flush()
    db.add(
        OrganizationMember(
            user_id=user.id,
            organization_id=org.id,
            role=OrgMemberRole.ORG_ADMIN.value,
        )
    )
    await db.commit()
    loaded = await _get_org_by_id(db, org.id)
    assert loaded is not None
    return loaded


async def list_organizations(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 20,
    q: str | None = None,
    org_type: str | None = None,
    include_suspended: bool = False,
) -> tuple[list[Organization], int]:
    filters = []
    if not include_suspended:
        filters.append(Organization.status == OrgStatus.ACTIVE.value)
    if q:
        pattern = f"%{q}%"
        filters.append(
            or_(Organization.name.ilike(pattern), Organization.description.ilike(pattern))
        )
    if org_type:
        filters.append(Organization.org_type == org_type)

    count_q = select(func.count(Organization.id))
    if filters:
        count_q = count_q.where(*filters)
    total = await db.scalar(count_q) or 0

    query = select(Organization).options(selectinload(Organization.members))
    if filters:
        query = query.where(*filters)
    result = await db.execute(
        query.order_by(Organization.name).offset((page - 1) * page_size).limit(page_size)
    )
    return list(result.scalars().all()), total


async def get_public_organization(db: AsyncSession, slug: str) -> Organization:
    org = await _get_org_by_slug(db, slug)
    if org is None or org.status == OrgStatus.SUSPENDED.value:
        raise HTTPException(status_code=404, detail="Organisation introuvable")
    return org


async def update_organization(
    db: AsyncSession,
    org_id: uuid.UUID,
    user: User,
    data: OrganizationUpdate,
    is_platform_admin: bool,
) -> Organization:
    org = await _get_org_by_id(db, org_id)
    if org is None:
        raise HTTPException(status_code=404, detail="Organisation introuvable")

    role = await _user_org_role(db, user.id, org_id)
    if not is_platform_admin and role != OrgMemberRole.ORG_ADMIN.value:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    if data.name is not None:
        org.name = data.name
    if data.description is not None:
        org.description = data.description
    if data.website is not None:
        org.website = str(data.website)
    if data.org_type is not None:
        org.org_type = data.org_type.value
    if data.status is not None and is_platform_admin:
        org.status = data.status.value

    await db.commit()
    loaded = await _get_org_by_id(db, org_id)
    assert loaded is not None
    return loaded


async def set_organization_logo(
    db: AsyncSession, org_id: uuid.UUID, user: User, logo_url: str, is_platform_admin: bool
) -> Organization:
    org = await _get_org_by_id(db, org_id)
    if org is None:
        raise HTTPException(status_code=404, detail="Organisation introuvable")

    role = await _user_org_role(db, user.id, org_id)
    if not is_platform_admin and role != OrgMemberRole.ORG_ADMIN.value:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    org.logo_url = logo_url
    await db.commit()
    loaded = await _get_org_by_id(db, org_id)
    assert loaded is not None
    return loaded


async def suspend_organization(db: AsyncSession, org_id: uuid.UUID) -> None:
    org = await _get_org_by_id(db, org_id)
    if org is None:
        raise HTTPException(status_code=404, detail="Organisation introuvable")
    org.status = OrgStatus.SUSPENDED.value
    await db.commit()


async def certify_organization(db: AsyncSession, org_id: uuid.UUID, admin: User) -> Organization:
    org = await _get_org_by_id(db, org_id)
    if org is None:
        raise HTTPException(status_code=404, detail="Organisation introuvable")
    org.certified = True
    org.certified_at = datetime.now(timezone.utc)
    from app.services.platform_audit_service import log_platform_audit

    await log_platform_audit(
        db,
        action="organization_certified",
        resource_type="organization",
        resource_id=org.id,
        user_id=admin.id,
        details={"name": org.name},
    )
    await db.commit()
    loaded = await _get_org_by_id(db, org_id)
    assert loaded is not None
    return loaded


async def add_member(
    db: AsyncSession,
    org_id: uuid.UUID,
    actor: User,
    data: MemberAddRequest,
    is_platform_admin: bool,
) -> OrganizationMember:
    org = await _get_org_by_id(db, org_id)
    if org is None:
        raise HTTPException(status_code=404, detail="Organisation introuvable")

    actor_role = await _user_org_role(db, actor.id, org_id)
    if not is_platform_admin and actor_role != OrgMemberRole.ORG_ADMIN.value:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    target = await db.scalar(select(User).where(User.email == data.email.lower()))
    if target is None:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")

    existing = await db.scalar(
        select(OrganizationMember).where(
            OrganizationMember.user_id == target.id,
            OrganizationMember.organization_id == org_id,
        )
    )
    if existing:
        raise HTTPException(status_code=400, detail="Membre déjà présent")

    member = OrganizationMember(
        user_id=target.id,
        organization_id=org_id,
        role=data.role.value,
    )
    db.add(member)
    await db.commit()
    return member


async def update_member_role(
    db: AsyncSession,
    org_id: uuid.UUID,
    user_id: uuid.UUID,
    actor: User,
    data: MemberUpdateRequest,
    is_platform_admin: bool,
) -> None:
    actor_role = await _user_org_role(db, actor.id, org_id)
    if not is_platform_admin and actor_role != OrgMemberRole.ORG_ADMIN.value:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    member = await db.scalar(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == org_id,
            OrganizationMember.user_id == user_id,
        )
    )
    if member is None:
        raise HTTPException(status_code=404, detail="Membre introuvable")
    member.role = data.role.value
    await db.commit()


async def remove_member(
    db: AsyncSession, org_id: uuid.UUID, user_id: uuid.UUID, actor: User, is_platform_admin: bool
) -> None:
    actor_role = await _user_org_role(db, actor.id, org_id)
    if not is_platform_admin and actor_role != OrgMemberRole.ORG_ADMIN.value:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    member = await db.scalar(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == org_id,
            OrganizationMember.user_id == user_id,
        )
    )
    if member is None:
        raise HTTPException(status_code=404, detail="Membre introuvable")
    await db.delete(member)
    await db.commit()


async def ensure_can_manage_members(
    db: AsyncSession,
    org_id: uuid.UUID,
    user: User,
    is_platform_admin: bool,
) -> None:
    org = await _get_org_by_id(db, org_id)
    if org is None:
        raise HTTPException(status_code=404, detail="Organisation introuvable")

    if is_platform_admin:
        return

    role = await _user_org_role(db, user.id, org_id)
    if role != OrgMemberRole.ORG_ADMIN.value:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")


async def transfer_org_admin(
    db: AsyncSession,
    org_id: uuid.UUID,
    new_admin_user_id: uuid.UUID,
    actor: User,
    is_platform_admin: bool,
) -> None:
    actor_role = await _user_org_role(db, actor.id, org_id)
    if not is_platform_admin and actor_role != OrgMemberRole.ORG_ADMIN.value:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    new_admin = await db.scalar(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == org_id,
            OrganizationMember.user_id == new_admin_user_id,
        )
    )
    if new_admin is None:
        raise HTTPException(status_code=404, detail="Membre introuvable")

    actor_member = await db.scalar(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == org_id,
            OrganizationMember.user_id == actor.id,
        )
    )

    new_admin.role = OrgMemberRole.ORG_ADMIN.value
    if actor_member and actor.id != new_admin_user_id:
        actor_member.role = OrgMemberRole.CONTRIBUTOR.value
    await db.commit()


async def list_members(
    db: AsyncSession, org_id: uuid.UUID
) -> list[tuple[OrganizationMember, User]]:
    result = await db.execute(
        select(OrganizationMember, User)
        .join(User, User.id == OrganizationMember.user_id)
        .where(OrganizationMember.organization_id == org_id)
    )
    return list(result.all())
