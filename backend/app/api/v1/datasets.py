import uuid
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.rate_limit import client_ip
from app.core.deps import CurrentUser, OptionalUser, RequireAdmin
from app.core.permissions import RoleName
from app.database import get_db
from app.models import User
from app.schemas.dataset import (
    DatasetCreate,
    DatasetListResponse,
    DatasetResponse,
    DatasetStatus,
    DatasetUpdate,
    LicenseResponse,
    ResourceResponse,
    ResourceUrlCreate,
    ResourceVersionResponse,
    ThemeResponse,
)
from app.schemas.resource import PreviewTableResponse
from app.schemas.reuse import ReuseResponse
from app.services import dataset_service as ds_service
from app.services import reuse_service
from app.services import resource_service as res_service

router = APIRouter(prefix="/datasets", tags=["datasets"])
meta_router = APIRouter(tags=["catalog"])


def _is_platform_admin(user: User) -> bool:
    return any(ur.role.name == RoleName.ADMIN.value for ur in user.roles)


@meta_router.get("/themes", response_model=list[ThemeResponse])
async def list_themes(db: Annotated[AsyncSession, Depends(get_db)]) -> list[ThemeResponse]:
    themes = await ds_service.list_themes(db)
    return [ThemeResponse.model_validate(t) for t in themes]


@meta_router.get("/licenses", response_model=list[LicenseResponse])
async def list_licenses(db: Annotated[AsyncSession, Depends(get_db)]) -> list[LicenseResponse]:
    licenses = await ds_service.list_licenses(db)
    return [LicenseResponse.model_validate(lic) for lic in licenses]


@router.get("", response_model=DatasetListResponse)
async def list_datasets(
    db: Annotated[AsyncSession, Depends(get_db)],
    user: OptionalUser,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    q: str | None = None,
    status: str | None = None,
    organization_id: uuid.UUID | None = None,
    scope: str | None = None,
) -> DatasetListResponse:
    if scope == "mine":
        if user is None:
            raise HTTPException(status_code=401, detail="Authentification requise")
        is_admin = _is_platform_admin(user)
        datasets, total = await ds_service.list_datasets(
            db, page, page_size, q, status, organization_id, user, True, is_admin
        )
    else:
        public_status = status or DatasetStatus.PUBLISHED.value
        datasets, total = await ds_service.list_datasets(
            db, page, page_size, q, public_status, organization_id, None, False, False
        )

    return DatasetListResponse(
        items=[ds_service.serialize_dataset(d) for d in datasets],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=DatasetResponse, status_code=201)
async def create_dataset(
    data: DatasetCreate,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DatasetResponse:
    dataset = await ds_service.create_dataset(db, user, data, _is_platform_admin(user))
    return ds_service.serialize_dataset(dataset)


@router.get("/{slug}", response_model=DatasetResponse)
async def get_dataset(
    slug: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: OptionalUser,
) -> DatasetResponse:
    is_admin = _is_platform_admin(user) if user else False
    dataset = await ds_service.get_dataset(db, slug, user, is_admin)
    return ds_service.serialize_dataset(dataset)


@router.get("/{slug}/audit")
async def get_dataset_audit(
    slug: str,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[dict]:
    from app.services import producer_service

    is_admin = _is_platform_admin(user)
    dataset = await ds_service.get_dataset(db, slug, user, is_admin)
    return await producer_service.get_dataset_audit(db, dataset.id)


@router.get("/{slug}/reuses", response_model=list[ReuseResponse])
async def get_dataset_reuses(
    slug: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[ReuseResponse]:
    items = await reuse_service.list_dataset_reuses(db, slug)
    return [ReuseResponse(**reuse_service.serialize_reuse(r)) for r in items]


@router.post("/{slug}/view")
async def record_dataset_view(
    slug: str,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, int]:
    viewer_key = client_ip(request)
    count = await res_service.record_view(db, slug, viewer_key, client_ip(request))
    return {"view_count": count}


@router.get("/{slug}/resources/{resource_id}/download")
async def download_resource(
    slug: str,
    resource_id: uuid.UUID,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    version_id: uuid.UUID | None = Query(None),
) -> RedirectResponse:
    url, _filename = await res_service.get_download_url(
        db, slug, resource_id, version_id, client_ip(request)
    )
    return RedirectResponse(url=url, status_code=302)


@router.get("/{slug}/resources/{resource_id}/preview", response_model=PreviewTableResponse)
async def preview_resource(
    slug: str,
    resource_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(20, ge=1, le=50),
) -> PreviewTableResponse:
    data = await res_service.preview_resource(db, slug, resource_id, limit)
    return PreviewTableResponse(**data)


@router.patch("/{slug}", response_model=DatasetResponse)
async def update_dataset(
    slug: str,
    data: DatasetUpdate,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    background_tasks: BackgroundTasks,
) -> DatasetResponse:
    dataset = await ds_service.update_dataset(
        db, slug, user, data, _is_platform_admin(user), background_tasks
    )
    return ds_service.serialize_dataset(dataset)


@router.delete("/{slug}", status_code=204)
async def archive_dataset(
    slug: str,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    await ds_service.archive_dataset(db, slug, user, _is_platform_admin(user))


@router.post("/{slug}/resources/file", response_model=ResourceResponse, status_code=201)
async def add_file_resource(
    slug: str,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    file: UploadFile = File(...),
    title: str = Form(...),
    description: str | None = Form(None),
) -> ResourceResponse:
    content = await file.read()
    resource = await ds_service.add_file_resource(
        db,
        slug,
        user,
        title,
        description,
        content,
        file.filename or "resource",
        file.content_type,
        _is_platform_admin(user),
    )
    return ds_service.serialize_resource(resource)


@router.post("/{slug}/resources/url", response_model=ResourceResponse, status_code=201)
async def add_url_resource(
    slug: str,
    data: ResourceUrlCreate,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ResourceResponse:
    resource = await ds_service.add_url_resource(
        db,
        slug,
        user,
        data.title,
        data.description,
        str(data.url),
        data.format.value,
        _is_platform_admin(user),
    )
    return ds_service.serialize_resource(resource)


@router.post("/{slug}/submit", response_model=DatasetResponse)
async def submit_dataset(
    slug: str,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DatasetResponse:
    dataset = await ds_service.submit_dataset(db, slug, user, _is_platform_admin(user))
    return ds_service.serialize_dataset(dataset)


@router.post("/{slug}/resources/{resource_id}/versions", response_model=ResourceVersionResponse, status_code=201)
async def add_resource_version(
    slug: str,
    resource_id: uuid.UUID,
    user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    changelog: str | None = Form(None),
) -> ResourceVersionResponse:
    content = await file.read()
    version = await ds_service.add_resource_version(
        db,
        slug,
        resource_id,
        user,
        content,
        file.filename or "resource",
        file.content_type,
        changelog,
        _is_platform_admin(user),
        background_tasks,
    )
    return ResourceVersionResponse.model_validate(version)


@router.post("/{slug}/restore", response_model=DatasetResponse)
async def restore_dataset(
    slug: str,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DatasetResponse:
    from app.schemas.dataset import DatasetStatus

    dataset = await ds_service.update_dataset(
        db,
        slug,
        _admin,
        DatasetUpdate(status=DatasetStatus.DRAFT),
        True,
    )
    return ds_service.serialize_dataset(dataset)
