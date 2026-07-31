import uuid
from datetime import datetime, timezone
from urllib.parse import urlparse

import httpx
from fastapi import HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import settings
from app.models import Dataset, License, Organization, OrganizationMember, Resource, ResourceVersion, Theme, User
from app.schemas.dataset import DatasetCreate, DatasetResponse, DatasetStatus, DatasetUpdate, ResourceResponse
from app.schemas.organization import OrgMemberRole
from app.services.storage_service import upload_file
from app.services.quality_service import validate_upload_content
from app.utils.csv_schema import csv_to_data_dictionary, detect_csv_schema
from app.utils.slug import unique_slug

PUBLISH_ROLES = {OrgMemberRole.ORG_ADMIN.value, OrgMemberRole.CONTRIBUTOR.value}

ALLOWED_FILE_FORMATS = {"csv", "json", "xlsx", "pdf", "geojson", "xml", "zip"}
ALLOWED_MIME = {
    "text/csv": "csv",
    "application/json": "json",
    "application/geo+json": "geojson",
    "application/pdf": "pdf",
    "application/xml": "xml",
    "text/xml": "xml",
    "application/zip": "zip",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "xlsx",
}


def _version_author_name(version: ResourceVersion) -> str | None:
    creator = getattr(version, "creator", None)
    if creator is None:
        return None
    parts = [creator.first_name, creator.last_name]
    name = " ".join(p for p in parts if p)
    return name or creator.email


def serialize_resource(resource: Resource) -> ResourceResponse:
    from app.schemas.dataset import ResourceVersionResponse

    return ResourceResponse(
        id=resource.id,
        title=resource.title,
        description=resource.description,
        format=resource.format,
        size_bytes=resource.size_bytes,
        storage_url=resource.storage_url,
        external_url=resource.external_url,
        checksum=resource.checksum,
        resource_type=resource.resource_type,
        created_at=resource.created_at,
        versions=[
            ResourceVersionResponse(
                id=v.id,
                version_number=v.version_number,
                storage_url=v.storage_url,
                checksum=v.checksum,
                size_bytes=v.size_bytes,
                changelog=v.changelog,
                created_at=v.created_at,
                created_by_name=_version_author_name(v),
            )
            for v in sorted(resource.versions, key=lambda x: x.version_number, reverse=True)
        ],
    )


def _dataset_bbox(dataset: Dataset) -> list[float] | None:
    if dataset.bbox_min_lon is None:
        return None
    return [dataset.bbox_min_lon, dataset.bbox_min_lat, dataset.bbox_max_lon, dataset.bbox_max_lat]


def serialize_dataset(dataset: Dataset) -> DatasetResponse:
    return DatasetResponse(
        id=dataset.id,
        title=dataset.title,
        slug=dataset.slug,
        description=dataset.description,
        keywords=list(dataset.keywords or []),
        license_id=dataset.license_id,
        license_name=dataset.license.name if dataset.license else None,
        organization_id=dataset.organization_id,
        organization_name=dataset.organization.name if dataset.organization else None,
        organization_slug=dataset.organization.slug if dataset.organization else None,
        organization_certified=dataset.organization.certified if dataset.organization else False,
        theme_ids=[t.id for t in dataset.themes],
        theme_names=[t.name for t in dataset.themes],
        temporal_coverage_start=dataset.temporal_coverage_start,
        temporal_coverage_end=dataset.temporal_coverage_end,
        update_frequency=dataset.update_frequency,
        status=dataset.status,
        data_schema=dataset.schema,
        data_dictionary=dataset.data_dictionary,
        rejection_reason=dataset.rejection_reason,
        submitted_at=dataset.submitted_at,
        view_count=dataset.view_count,
        download_count=dataset.download_count,
        quality_score=dataset.quality_score,
        quality_badge=dataset.quality_score is not None and dataset.quality_score >= 80,
        bbox=_dataset_bbox(dataset),
        scheduled_publish_at=dataset.scheduled_publish_at,
        resource_formats=sorted({r.format for r in dataset.resources}),
        resources=[serialize_resource(r) for r in dataset.resources],
        created_at=dataset.created_at,
        updated_at=dataset.updated_at,
    )


async def _refresh_quality(db: AsyncSession, dataset: Dataset) -> None:
    from app.services.quality_service import compute_quality_score

    score, details = compute_quality_score(dataset)
    dataset.quality_score = score
    dataset.quality_details = details


async def _get_dataset_by_slug(db: AsyncSession, slug: str) -> Dataset | None:
    result = await db.execute(
        select(Dataset)
        .options(
            selectinload(Dataset.themes),
            selectinload(Dataset.resources).selectinload(Resource.versions).selectinload(ResourceVersion.creator),
            selectinload(Dataset.license),
            selectinload(Dataset.organization),
        )
        .where(Dataset.slug == slug)
    )
    return result.scalar_one_or_none()


async def _user_org_role(db: AsyncSession, user_id: uuid.UUID, org_id: uuid.UUID) -> str | None:
    return await db.scalar(
        select(OrganizationMember.role).where(
            OrganizationMember.user_id == user_id,
            OrganizationMember.organization_id == org_id,
        )
    )


async def _ensure_can_publish(
    db: AsyncSession, org_id: uuid.UUID, user: User, is_platform_admin: bool
) -> None:
    if is_platform_admin:
        return
    role = await _user_org_role(db, user.id, org_id)
    if role not in PUBLISH_ROLES:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes pour publier")


async def _dataset_total_size(db: AsyncSession, dataset_id: uuid.UUID) -> int:
    total = await db.scalar(
        select(func.coalesce(func.sum(Resource.size_bytes), 0)).where(
            Resource.dataset_id == dataset_id
        )
    )
    return int(total or 0)


async def create_dataset(db: AsyncSession, user: User, data: DatasetCreate, is_platform_admin: bool) -> Dataset:
    org = await db.get(Organization, data.organization_id)
    if org is None or org.status != "active":
        raise HTTPException(status_code=404, detail="Organisation introuvable")

    await _ensure_can_publish(db, data.organization_id, user, is_platform_admin)

    license_obj = await db.get(License, data.license_id)
    if license_obj is None:
        raise HTTPException(status_code=400, detail="Licence invalide")

    themes = await db.scalars(select(Theme).where(Theme.id.in_(data.theme_ids)))
    theme_list = list(themes.all())
    if len(theme_list) != len(set(data.theme_ids)):
        raise HTTPException(status_code=400, detail="Thématique invalide")

    async def slug_exists(slug: str) -> bool:
        return await db.scalar(select(Dataset.id).where(Dataset.slug == slug)) is not None

    slug = await unique_slug(data.title, slug_exists)
    dataset = Dataset(
        title=data.title,
        slug=slug,
        description=data.description,
        keywords=data.keywords,
        license_id=data.license_id,
        organization_id=data.organization_id,
        temporal_coverage_start=data.temporal_coverage_start,
        temporal_coverage_end=data.temporal_coverage_end,
        update_frequency=data.update_frequency.value if data.update_frequency else None,
        status=DatasetStatus.DRAFT.value,
        themes=theme_list,
    )
    db.add(dataset)
    await db.flush()
    from app.services.catalog_service import update_search_vector

    await update_search_vector(db, dataset.id)
    await db.commit()
    loaded = await _get_dataset_by_slug(db, slug)
    assert loaded is not None
    return loaded


async def list_datasets(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 20,
    q: str | None = None,
    status: str | None = None,
    organization_id: uuid.UUID | None = None,
    user: User | None = None,
    scope_mine: bool = False,
    is_platform_admin: bool = False,
) -> tuple[list[Dataset], int]:
    filters = []

    if scope_mine and user:
        org_ids = await db.scalars(
            select(OrganizationMember.organization_id).where(
                OrganizationMember.user_id == user.id,
                OrganizationMember.role.in_(list(PUBLISH_ROLES)),
            )
        )
        user_org_ids = list(org_ids.all())
        if not user_org_ids and not is_platform_admin:
            return [], 0
        if not is_platform_admin:
            filters.append(Dataset.organization_id.in_(user_org_ids))
    elif status == DatasetStatus.PUBLISHED.value or (status is None and not scope_mine):
        filters.append(Dataset.status == DatasetStatus.PUBLISHED.value)
    elif status:
        filters.append(Dataset.status == status)

    if organization_id:
        filters.append(Dataset.organization_id == organization_id)

    if q:
        pattern = f"%{q}%"
        filters.append(
            or_(
                Dataset.title.ilike(pattern),
                Dataset.description.ilike(pattern),
            )
        )

    count_q = select(func.count(Dataset.id))
    if filters:
        count_q = count_q.where(*filters)
    total = await db.scalar(count_q) or 0

    query = select(Dataset).options(
        selectinload(Dataset.themes),
        selectinload(Dataset.resources).selectinload(Resource.versions),
        selectinload(Dataset.license),
        selectinload(Dataset.organization),
    )
    if filters:
        query = query.where(*filters)
    result = await db.execute(
        query.order_by(Dataset.updated_at.desc()).offset((page - 1) * page_size).limit(page_size)
    )
    return list(result.scalars().all()), total


async def get_dataset(
    db: AsyncSession, slug: str, user: User | None = None, is_platform_admin: bool = False
) -> Dataset:
    dataset = await _get_dataset_by_slug(db, slug)
    if dataset is None:
        raise HTTPException(status_code=404, detail="Jeu de données introuvable")

    if dataset.status in (DatasetStatus.PUBLISHED.value,):
        return dataset

    if user is None:
        raise HTTPException(status_code=404, detail="Jeu de données introuvable")

    if is_platform_admin:
        return dataset

    role = await _user_org_role(db, user.id, dataset.organization_id)
    if role in PUBLISH_ROLES:
        return dataset

    raise HTTPException(status_code=404, detail="Jeu de données introuvable")


async def update_dataset(
    db: AsyncSession,
    slug: str,
    user: User,
    data: DatasetUpdate,
    is_platform_admin: bool,
    background_tasks=None,
) -> Dataset:
    dataset = await get_dataset(db, slug, user, is_platform_admin)

    if data.status == DatasetStatus.ARCHIVED:
        if not is_platform_admin:
            role = await _user_org_role(db, user.id, dataset.organization_id)
            if role != OrgMemberRole.ORG_ADMIN.value:
                raise HTTPException(status_code=403, detail="Seul un org_admin peut archiver")
        dataset.status = DatasetStatus.ARCHIVED.value
    elif data.status and is_platform_admin:
        dataset.status = data.status.value

    if data.title is not None:
        dataset.title = data.title
    if data.description is not None:
        dataset.description = data.description
    if data.keywords is not None:
        dataset.keywords = data.keywords
    if data.license_id is not None:
        license_obj = await db.get(License, data.license_id)
        if license_obj is None:
            raise HTTPException(status_code=400, detail="Licence invalide")
        dataset.license_id = data.license_id
    if data.theme_ids is not None:
        themes = await db.scalars(select(Theme).where(Theme.id.in_(data.theme_ids)))
        theme_list = list(themes.all())
        if len(theme_list) != len(set(data.theme_ids)):
            raise HTTPException(status_code=400, detail="Thématique invalide")
        dataset.themes = theme_list
    if data.temporal_coverage_start is not None:
        dataset.temporal_coverage_start = data.temporal_coverage_start
    if data.temporal_coverage_end is not None:
        dataset.temporal_coverage_end = data.temporal_coverage_end
    if data.update_frequency is not None:
        dataset.update_frequency = data.update_frequency.value
    if data.data_schema is not None:
        dataset.schema = data.data_schema
    if data.data_dictionary is not None:
        dataset.data_dictionary = data.data_dictionary
    if data.scheduled_publish_at is not None:
        dataset.scheduled_publish_at = data.scheduled_publish_at

    from app.services.audit_service import log_audit
    from app.services.catalog_service import update_search_vector

    await log_audit(db, dataset.id, user.id, "updated", "Métadonnées modifiées")
    await update_search_vector(db, dataset.id)
    await _refresh_quality(db, dataset)
    await db.commit()
    loaded = await _get_dataset_by_slug(db, slug)
    assert loaded is not None

    from app.services.cache_service import invalidate_catalog_cache

    invalidate_catalog_cache()

    if loaded.status == DatasetStatus.PUBLISHED.value and background_tasks is not None:
        from app.services.webhook_service import dispatch_dataset_updated

        await dispatch_dataset_updated(db, loaded, background_tasks)

    return loaded


async def archive_dataset(
    db: AsyncSession, slug: str, user: User, is_platform_admin: bool
) -> None:
    await update_dataset(
        db,
        slug,
        user,
        DatasetUpdate(status=DatasetStatus.ARCHIVED),
        is_platform_admin,
    )


def _detect_format(filename: str, content_type: str | None) -> str:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext in ALLOWED_FILE_FORMATS:
        return ext
    if content_type and content_type in ALLOWED_MIME:
        return ALLOWED_MIME[content_type]
    raise HTTPException(status_code=400, detail="Format non supporté")


async def add_file_resource(
    db: AsyncSession,
    slug: str,
    user: User,
    title: str,
    description: str | None,
    content: bytes,
    filename: str,
    content_type: str | None,
    is_platform_admin: bool,
) -> Resource:
    dataset = await get_dataset(db, slug, user, is_platform_admin)
    await _ensure_can_publish(db, dataset.organization_id, user, is_platform_admin)

    max_file = settings.max_resource_size_mb * 1024 * 1024
    if len(content) > max_file:
        raise HTTPException(
            status_code=400,
            detail=f"Fichier trop volumineux (max {settings.max_resource_size_mb} Mo)",
        )

    current_size = await _dataset_total_size(db, dataset.id)
    max_dataset = settings.max_dataset_size_mb * 1024 * 1024
    if current_size + len(content) > max_dataset:
        raise HTTPException(
            status_code=400,
            detail=f"Limite du jeu de données dépassée (max {settings.max_dataset_size_mb} Mo)",
        )

    fmt = _detect_format(filename, content_type)
    validation_errors = validate_upload_content(content, fmt)
    if validation_errors:
        raise HTTPException(status_code=400, detail="; ".join(validation_errors))

    url, checksum = await upload_file(content, filename, content_type or "application/octet-stream")

    resource = Resource(
        dataset_id=dataset.id,
        title=title,
        description=description,
        format=fmt,
        size_bytes=len(content),
        storage_url=url,
        checksum=checksum,
        resource_type="file",
    )
    db.add(resource)
    await db.flush()

    db.add(
        ResourceVersion(
            resource_id=resource.id,
            version_number=1,
            storage_url=url,
            checksum=checksum,
            size_bytes=len(content),
            changelog="Version initiale",
            created_by=user.id,
        )
    )

    if fmt == "csv" and not dataset.schema:
        detected = detect_csv_schema(content)
        dataset.schema = detected
        if not dataset.data_dictionary:
            dataset.data_dictionary = csv_to_data_dictionary(detected)

    if fmt == "geojson":
        from app.utils.geo import extract_bbox_from_geojson, merge_bbox

        new_bbox = extract_bbox_from_geojson(content)
        if new_bbox:
            existing = _dataset_bbox(dataset)
            existing_tuple = tuple(existing) if existing else None
            merged = merge_bbox(existing_tuple, new_bbox)
            dataset.bbox_min_lon, dataset.bbox_min_lat, dataset.bbox_max_lon, dataset.bbox_max_lat = merged

    await _refresh_quality(db, dataset)
    await db.commit()
    await db.refresh(resource)

    from app.services.cache_service import invalidate_catalog_cache

    invalidate_catalog_cache()
    return resource


async def add_resource_version(
    db: AsyncSession,
    slug: str,
    resource_id: uuid.UUID,
    user: User,
    content: bytes,
    filename: str,
    content_type: str | None,
    changelog: str | None,
    is_platform_admin: bool,
    background_tasks=None,
) -> ResourceVersion:
    dataset = await get_dataset(db, slug, user, is_platform_admin)
    await _ensure_can_publish(db, dataset.organization_id, user, is_platform_admin)

    resource = await db.get(Resource, resource_id)
    if resource is None or resource.dataset_id != dataset.id:
        raise HTTPException(status_code=404, detail="Ressource introuvable")

    max_file = settings.max_resource_size_mb * 1024 * 1024
    if len(content) > max_file:
        raise HTTPException(status_code=400, detail=f"Fichier trop volumineux (max {settings.max_resource_size_mb} Mo)")

    fmt = _detect_format(filename, content_type)
    validation_errors = validate_upload_content(content, fmt)
    if validation_errors:
        raise HTTPException(status_code=400, detail="; ".join(validation_errors))

    url, checksum = await upload_file(content, filename, content_type or "application/octet-stream")

    last_version = await db.scalar(
        select(func.max(ResourceVersion.version_number)).where(ResourceVersion.resource_id == resource_id)
    )
    next_version = (last_version or 0) + 1

    version = ResourceVersion(
        resource_id=resource_id,
        version_number=next_version,
        storage_url=url,
        checksum=checksum,
        size_bytes=len(content),
        changelog=changelog or f"Version {next_version}",
        created_by=user.id,
    )
    db.add(version)

    resource.storage_url = url
    resource.checksum = checksum
    resource.size_bytes = len(content)
    resource.format = fmt

    if fmt == "csv":
        detected = detect_csv_schema(content)
        dataset.schema = detected
        if not dataset.data_dictionary:
            dataset.data_dictionary = csv_to_data_dictionary(detected)

    if fmt == "geojson":
        from app.utils.geo import extract_bbox_from_geojson, merge_bbox

        new_bbox = extract_bbox_from_geojson(content)
        if new_bbox:
            existing = _dataset_bbox(dataset)
            existing_tuple = tuple(existing) if existing else None
            merged = merge_bbox(existing_tuple, new_bbox)
            dataset.bbox_min_lon, dataset.bbox_min_lat, dataset.bbox_max_lon, dataset.bbox_max_lat = merged

    await _refresh_quality(db, dataset)
    await db.commit()
    await db.refresh(version)

    from app.services.cache_service import invalidate_catalog_cache

    invalidate_catalog_cache()

    if dataset.status == DatasetStatus.PUBLISHED.value:
        from app.services.notification_service import notify_dataset_updated

        loaded = await _get_dataset_by_slug(db, slug)
        if loaded:
            await notify_dataset_updated(db, loaded, background_tasks, user.id)
            from app.services.webhook_service import dispatch_resource_updated

            await dispatch_resource_updated(db, loaded, resource_id, background_tasks)

    return version


async def submit_dataset(db: AsyncSession, slug: str, user: User, is_platform_admin: bool) -> Dataset:
    dataset = await get_dataset(db, slug, user, is_platform_admin)
    await _ensure_can_publish(db, dataset.organization_id, user, is_platform_admin)

    if dataset.status not in (DatasetStatus.DRAFT.value, DatasetStatus.REJECTED.value):
        raise HTTPException(status_code=400, detail="Ce jeu ne peut pas être soumis")

    if not dataset.resources:
        raise HTTPException(status_code=400, detail="Au moins une ressource est requise")

    dataset.status = DatasetStatus.PENDING.value
    dataset.rejection_reason = None
    dataset.submitted_at = datetime.now(timezone.utc)
    from app.services.audit_service import log_audit

    await log_audit(db, dataset.id, user.id, "submitted", "Soumis pour validation")
    await db.commit()
    loaded = await _get_dataset_by_slug(db, slug)
    assert loaded is not None
    return loaded


async def approve_dataset(
    db: AsyncSession,
    slug: str,
    background_tasks=None,
    admin_id: uuid.UUID | None = None,
) -> Dataset:
    dataset = await _get_dataset_by_slug(db, slug)
    if dataset is None:
        raise HTTPException(status_code=404, detail="Jeu de données introuvable")
    if dataset.status != DatasetStatus.PENDING.value:
        raise HTTPException(status_code=400, detail="Jeu non en attente de validation")

    dataset.status = DatasetStatus.PUBLISHED.value
    dataset.rejection_reason = None
    from app.services.audit_service import log_audit

    await log_audit(db, dataset.id, None, "approved", "Jeu publié")
    from app.services.platform_audit_service import log_platform_audit

    await log_platform_audit(
        db,
        action="dataset_approved",
        resource_type="dataset",
        resource_id=dataset.id,
        details={"slug": dataset.slug, "title": dataset.title},
    )
    await _refresh_quality(db, dataset)
    await db.commit()

    from app.services.cache_service import invalidate_catalog_cache

    invalidate_catalog_cache()

    from app.services.notification_service import (
        notify_dataset_approved,
        notify_dataset_published_to_subscribers,
    )
    from app.models import OrganizationMember

    creator = await db.scalar(
        select(User)
        .join(OrganizationMember, OrganizationMember.user_id == User.id)
        .where(
            OrganizationMember.organization_id == dataset.organization_id,
            OrganizationMember.role == OrgMemberRole.ORG_ADMIN.value,
        )
        .limit(1)
    )
    loaded = await _get_dataset_by_slug(db, slug)
    assert loaded is not None
    await notify_dataset_published_to_subscribers(db, loaded, background_tasks, admin_id)
    if creator:
        await notify_dataset_approved(
            db, creator.email, loaded.title, creator.id, background_tasks
        )

    from app.services.webhook_service import dispatch_dataset_published

    await dispatch_dataset_published(db, loaded, background_tasks)

    return loaded


async def reject_dataset(
    db: AsyncSession,
    slug: str,
    reason: str,
    background_tasks=None,
) -> Dataset:
    dataset = await _get_dataset_by_slug(db, slug)
    if dataset is None:
        raise HTTPException(status_code=404, detail="Jeu de données introuvable")
    if dataset.status != DatasetStatus.PENDING.value:
        raise HTTPException(status_code=400, detail="Jeu non en attente de validation")

    dataset.status = DatasetStatus.REJECTED.value
    dataset.rejection_reason = reason
    from app.services.audit_service import log_audit

    await log_audit(db, dataset.id, None, "rejected", reason)
    await db.commit()

    from app.services.notification_service import notify_dataset_rejected
    from app.models import OrganizationMember

    creator = await db.scalar(
        select(User)
        .join(OrganizationMember, OrganizationMember.user_id == User.id)
        .where(
            OrganizationMember.organization_id == dataset.organization_id,
            OrganizationMember.role == OrgMemberRole.ORG_ADMIN.value,
        )
        .limit(1)
    )
    if creator:
        await notify_dataset_rejected(
            db, creator.email, dataset.title, reason, creator.id, background_tasks
        )

    loaded = await _get_dataset_by_slug(db, slug)
    assert loaded is not None
    return loaded


async def request_changes(
    db: AsyncSession,
    slug: str,
    message: str,
    background_tasks=None,
) -> Dataset:
    dataset = await _get_dataset_by_slug(db, slug)
    if dataset is None:
        raise HTTPException(status_code=404, detail="Jeu de données introuvable")
    if dataset.status != DatasetStatus.PENDING.value:
        raise HTTPException(status_code=400, detail="Jeu non en attente de validation")

    dataset.status = DatasetStatus.DRAFT.value
    dataset.rejection_reason = message
    from app.services.audit_service import log_audit
    from app.services.notification_service import notify_dataset_rejected
    from app.models import OrganizationMember

    await log_audit(db, dataset.id, None, "changes_requested", message)
    await db.commit()

    creator = await db.scalar(
        select(User)
        .join(OrganizationMember, OrganizationMember.user_id == User.id)
        .where(
            OrganizationMember.organization_id == dataset.organization_id,
            OrganizationMember.role == OrgMemberRole.ORG_ADMIN.value,
        )
        .limit(1)
    )
    if creator:
        await notify_dataset_rejected(
            db, creator.email, dataset.title, message, creator.id, background_tasks
        )

    loaded = await _get_dataset_by_slug(db, slug)
    assert loaded is not None
    return loaded


async def add_url_resource(
    db: AsyncSession,
    slug: str,
    user: User,
    title: str,
    description: str | None,
    url: str,
    fmt: str,
    is_platform_admin: bool,
    verify_url: bool = True,
) -> Resource:
    dataset = await get_dataset(db, slug, user, is_platform_admin)
    await _ensure_can_publish(db, dataset.organization_id, user, is_platform_admin)

    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise HTTPException(status_code=400, detail="URL invalide")

    if verify_url:
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                response = await client.head(url)
                if response.status_code >= 400:
                    raise HTTPException(status_code=400, detail="URL inaccessible")
        except HTTPException:
            raise
        except httpx.HTTPError:
            raise HTTPException(status_code=400, detail="URL inaccessible") from None

    resource = Resource(
        dataset_id=dataset.id,
        title=title,
        description=description,
        format=fmt.lower(),
        external_url=url,
        resource_type="url",
    )
    db.add(resource)
    await db.commit()
    await db.refresh(resource)
    return resource


async def list_themes(db: AsyncSession) -> list[Theme]:
    result = await db.scalars(select(Theme).order_by(Theme.name))
    return list(result.all())


async def list_licenses(db: AsyncSession) -> list[License]:
    result = await db.scalars(select(License).order_by(License.name))
    return list(result.all())


async def count_org_datasets(db: AsyncSession, org_id: uuid.UUID) -> int:
    count = await db.scalar(
        select(func.count(Dataset.id)).where(
            Dataset.organization_id == org_id,
            Dataset.status == DatasetStatus.PUBLISHED.value,
        )
    )
    return int(count or 0)
