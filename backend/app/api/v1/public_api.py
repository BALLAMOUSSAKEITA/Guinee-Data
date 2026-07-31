import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.data_api import DatasetDataResponse
from app.schemas.dataset import DatasetListResponse, DatasetResponse, ResourceResponse, ThemeResponse
from app.schemas.organization import OrganizationListResponse, OrganizationResponse
from app.services import catalog_service, dataset_service as ds_service
from app.services import data_service
from app.services import organization_service as org_service
from app.services import resource_service as res_service
from app.services.dcat_service import dataset_to_dcat

router = APIRouter(tags=["public-api"])


def _check_api_version(request: Request) -> None:
    version = request.headers.get("Accept-Version")
    if version and version not in ("v1", "1"):
        raise HTTPException(status_code=400, detail="Version API non supportée. Utilisez v1.")


@router.get("/datasets", response_model=DatasetListResponse)
async def public_list_datasets(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    q: str | None = None,
    theme: str | None = None,
    organization: str | None = Query(None, description="Slug organisation"),
    organization_id: uuid.UUID | None = None,
    resource_format: str | None = Query(None, alias="format", description="Format ressource (csv, json…)"),
    updated_since: str | None = None,
    sort: str = Query("updated_at", pattern="^(relevance|updated_at)$"),
) -> DatasetListResponse:
    _check_api_version(request)

    org_id = organization_id
    if organization and not org_id:
        org = await org_service.get_public_organization(db, organization)
        org_id = org.id

    datasets, total = await catalog_service.search_catalog(
        db, page, page_size, q, theme, org_id, resource_format, updated_since, sort
    )
    return DatasetListResponse(
        items=[ds_service.serialize_dataset(d) for d in datasets],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/datasets/{slug}")
async def public_get_dataset(
    slug: str,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    format: str | None = Query(None, description="json (défaut) ou dcat"),
):
    _check_api_version(request)
    dataset = await res_service.get_published_dataset(db, slug)

    if format == "dcat":
        return JSONResponse(
            content=dataset_to_dcat(dataset),
            media_type="application/ld+json",
        )

    return ds_service.serialize_dataset(dataset)


@router.get("/datasets/{slug}/data", response_model=DatasetDataResponse)
async def public_query_dataset_data(
    slug: str,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
) -> DatasetDataResponse:
    _check_api_version(request)
    reserved = {"page", "page_size", "format"}
    filters = {k: v for k, v in request.query_params.items() if k not in reserved}
    result = await data_service.query_dataset_data(db, slug, page, page_size, filters)
    return DatasetDataResponse(**result)


@router.get("/datasets/{slug}/resources", response_model=list[ResourceResponse])
async def public_list_resources(
    slug: str,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[ResourceResponse]:
    _check_api_version(request)
    dataset = await res_service.get_published_dataset(db, slug)
    return [ResourceResponse.model_validate(r) for r in dataset.resources]


@router.get("/datasets/{slug}/resources/{resource_id}/download")
async def public_download_resource(
    slug: str,
    resource_id: uuid.UUID,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    version_id: uuid.UUID | None = Query(None),
) -> RedirectResponse:
    _check_api_version(request)
    url, _filename = await res_service.get_download_url(db, slug, resource_id, version_id)
    return RedirectResponse(url=url, status_code=302)


@router.get("/organizations", response_model=OrganizationListResponse)
async def public_list_organizations(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    q: str | None = None,
    org_type: str | None = None,
) -> OrganizationListResponse:
    _check_api_version(request)
    orgs, total = await org_service.list_organizations(db, page, page_size, q, org_type)
    return OrganizationListResponse(
        items=[org_service.serialize_org(o) for o in orgs],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/organizations/{slug}", response_model=OrganizationResponse)
async def public_get_organization(
    slug: str,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> OrganizationResponse:
    _check_api_version(request)
    org = await org_service.get_public_organization(db, slug)
    return org_service.serialize_org(org)


@router.get("/themes", response_model=list[ThemeResponse])
async def public_list_themes(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[ThemeResponse]:
    _check_api_version(request)
    themes = await ds_service.list_themes(db)
    return [ThemeResponse.model_validate(t) for t in themes]
