import uuid
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Query, Request
from fastapi.responses import JSONResponse, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services import export_service, organization_service as org_service
from app.services.export_service import get_export_job

router = APIRouter(prefix="/export", tags=["export"])


def _parse_api_key_id(request: Request) -> uuid.UUID | None:
    raw = getattr(request.state, "api_key_id", None)
    if not raw:
        return None
    try:
        return uuid.UUID(str(raw))
    except ValueError:
        return None


async def _resolve_org_id(db: AsyncSession, organization: str | None) -> uuid.UUID | None:
    if not organization:
        return None
    org = await org_service.get_public_organization(db, organization)
    return org.id


@router.get("/datasets.json")
async def export_datasets_json(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    background_tasks: BackgroundTasks,
    theme: str | None = None,
    organization: str | None = None,
    async_export: bool = Query(False, alias="async"),
):
    org_id = await _resolve_org_id(db, organization)
    mode, result = await export_service.resolve_export_or_async(
        db, "json", theme, org_id, async_export, background_tasks,
        api_key_id=_parse_api_key_id(request),
    )
    if mode == "async":
        return JSONResponse(content=result, status_code=202)
    return Response(content=result, media_type="application/json; charset=utf-8")


@router.get("/datasets.csv")
async def export_datasets_csv(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    background_tasks: BackgroundTasks,
    theme: str | None = None,
    organization: str | None = None,
    async_export: bool = Query(False, alias="async"),
):
    org_id = await _resolve_org_id(db, organization)
    mode, result = await export_service.resolve_export_or_async(
        db, "csv", theme, org_id, async_export, background_tasks,
        api_key_id=_parse_api_key_id(request),
    )
    if mode == "async":
        return JSONResponse(content=result, status_code=202)
    return Response(
        content=result,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="datasets.csv"'},
    )


@router.get("/datasets.xml")
async def export_datasets_xml(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    background_tasks: BackgroundTasks,
    theme: str | None = None,
    organization: str | None = None,
    async_export: bool = Query(False, alias="async"),
):
    org_id = await _resolve_org_id(db, organization)
    mode, result = await export_service.resolve_export_or_async(
        db, "xml", theme, org_id, async_export, background_tasks,
        api_key_id=_parse_api_key_id(request),
    )
    if mode == "async":
        return JSONResponse(content=result, status_code=202)
    return Response(
        content=result,
        media_type="application/xml; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="datasets.xml"'},
    )


@router.get("/jobs/{job_id}")
async def get_export_job_status(
    job_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    job = await get_export_job(db, job_id)
    return {
        "job_id": str(job.id),
        "status": job.status,
        "format": job.export_format,
        "file_url": job.file_url,
        "error_message": job.error_message,
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "completed_at": job.completed_at.isoformat() if job.completed_at else None,
    }
