import csv
import io
import json
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from fastapi import BackgroundTasks, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import settings
from app.models import ApiKey, Dataset, ExportJob, Theme, User
from app.schemas.dataset import DatasetStatus
from app.services import dataset_service as ds_service
from app.services.email_service import send_email
from app.services.email_templates import template_export_ready
from app.services.storage_service import upload_file

EXPORT_SYNC_LIMIT = 1000
CSV_COLUMNS = [
    "id",
    "slug",
    "title",
    "description",
    "organization",
    "themes",
    "license",
    "formats",
    "updated_at",
    "url",
    "api_url",
]


def _api_base_url() -> str:
    base = settings.frontend_url.rstrip("/")
    if ":3000" in base:
        return base.replace(":3000", ":8000")
    return base


def _build_filters(
    theme_slug: str | None,
    organization_id: uuid.UUID | None,
) -> list:
    filters = [Dataset.status == DatasetStatus.PUBLISHED.value]
    if organization_id:
        filters.append(Dataset.organization_id == organization_id)
    if theme_slug:
        filters.append(Dataset.themes.any(Theme.slug == theme_slug))
    return filters


async def count_export_datasets(
    db: AsyncSession,
    theme_slug: str | None = None,
    organization_id: uuid.UUID | None = None,
) -> int:
    filters = _build_filters(theme_slug, organization_id)
    count_q = select(func.count(Dataset.id)).select_from(Dataset)
    if theme_slug:
        count_q = count_q.join(Dataset.themes)
    return await db.scalar(count_q.where(*filters)) or 0


async def fetch_all_published_datasets(
    db: AsyncSession,
    theme_slug: str | None = None,
    organization_id: uuid.UUID | None = None,
) -> list[Dataset]:
    filters = _build_filters(theme_slug, organization_id)
    query = (
        select(Dataset)
        .options(
            selectinload(Dataset.themes),
            selectinload(Dataset.resources),
            selectinload(Dataset.license),
            selectinload(Dataset.organization),
        )
        .where(*filters)
        .order_by(Dataset.updated_at.desc())
    )
    if theme_slug:
        query = query.join(Dataset.themes)
    result = await db.execute(query)
    return list(result.scalars().unique().all())


def _row_from_dataset(dataset: Dataset) -> dict:
    web_base = settings.frontend_url.rstrip("/")
    api_base = _api_base_url()
    formats = sorted({r.format for r in (dataset.resources or []) if r.format})
    return {
        "id": str(dataset.id),
        "slug": dataset.slug,
        "title": dataset.title,
        "description": dataset.description,
        "organization": dataset.organization.name if dataset.organization else "",
        "themes": ";".join(t.name for t in (dataset.themes or [])),
        "license": dataset.license.name if dataset.license else "",
        "formats": ";".join(formats),
        "updated_at": dataset.updated_at.isoformat() if dataset.updated_at else "",
        "url": f"{web_base}/donnees/{dataset.slug}",
        "api_url": f"{api_base}/api/v1/datasets/{dataset.slug}",
    }


async def build_json_export(
    db: AsyncSession,
    theme_slug: str | None = None,
    organization_id: uuid.UUID | None = None,
) -> bytes:
    datasets = await fetch_all_published_datasets(db, theme_slug, organization_id)
    items = [ds_service.serialize_dataset(d) for d in datasets]
    return json.dumps(
        {"exported_at": datetime.now(timezone.utc).isoformat(), "total": len(items), "datasets": items},
        ensure_ascii=False,
        default=str,
    ).encode("utf-8")


async def build_csv_export(
    db: AsyncSession,
    theme_slug: str | None = None,
    organization_id: uuid.UUID | None = None,
) -> bytes:
    datasets = await fetch_all_published_datasets(db, theme_slug, organization_id)
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=CSV_COLUMNS, extrasaction="ignore")
    writer.writeheader()
    for dataset in datasets:
        writer.writerow(_row_from_dataset(dataset))
    return buffer.getvalue().encode("utf-8-sig")


async def build_xml_export(
    db: AsyncSession,
    theme_slug: str | None = None,
    organization_id: uuid.UUID | None = None,
) -> bytes:
    datasets = await fetch_all_published_datasets(db, theme_slug, organization_id)
    root = ET.Element("catalog")
    root.set("exported_at", datetime.now(timezone.utc).isoformat())
    root.set("total", str(len(datasets)))
    for dataset in datasets:
        row = _row_from_dataset(dataset)
        ds_el = ET.SubElement(root, "dataset")
        for key in CSV_COLUMNS:
            child = ET.SubElement(ds_el, key)
            child.text = row.get(key, "")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


async def _email_for_api_key(db: AsyncSession, api_key_id: uuid.UUID | None) -> str | None:
    if api_key_id is None:
        return None
    api_key = await db.get(ApiKey, api_key_id)
    if api_key is None:
        return None
    user = await db.get(User, api_key.user_id)
    return user.email if user else None


async def create_export_job(
    db: AsyncSession,
    export_format: str,
    filters: dict,
    email: str | None = None,
    api_key_id: uuid.UUID | None = None,
) -> ExportJob:
    job = ExportJob(
        export_format=export_format,
        status="pending",
        filters=filters,
        email=email,
        api_key_id=api_key_id,
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)
    return job


async def get_export_job(db: AsyncSession, job_id: uuid.UUID) -> ExportJob:
    job = await db.get(ExportJob, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Export introuvable")
    return job


async def run_export_job(job_id: uuid.UUID) -> None:
    from app.database import async_session

    async with async_session() as db:
        job = await get_export_job(db, job_id)
        try:
            filters = job.filters or {}
            theme_slug = filters.get("theme")
            org_id = filters.get("organization_id")
            organization_id = uuid.UUID(org_id) if org_id else None

            builders = {
                "json": build_json_export,
                "csv": build_csv_export,
                "xml": build_xml_export,
            }
            builder = builders.get(job.export_format)
            if builder is None:
                raise ValueError(f"Format inconnu: {job.export_format}")

            content = await builder(db, theme_slug, organization_id)
            content_types = {"json": "application/json", "csv": "text/csv", "xml": "application/xml"}
            filename = f"datasets-export-{job.id}.{job.export_format}"
            url, _ = await upload_file(content, filename, content_types[job.export_format])

            job.status = "completed"
            job.file_url = url
            job.completed_at = datetime.now(timezone.utc)
            await db.commit()

            if job.email:
                await send_email(
                    job.email,
                    "Export catalogue prêt — Data Guinée",
                    template_export_ready(url),
                )
        except Exception as exc:
            job.status = "failed"
            job.error_message = str(exc)[:500]
            job.completed_at = datetime.now(timezone.utc)
            await db.commit()


def schedule_export_job(background_tasks: BackgroundTasks, job_id: uuid.UUID) -> None:
    background_tasks.add_task(run_export_job, job_id)


async def resolve_export_or_async(
    db: AsyncSession,
    export_format: str,
    theme_slug: str | None,
    organization_id: uuid.UUID | None,
    async_mode: bool,
    background_tasks: BackgroundTasks,
    api_key_id: uuid.UUID | None = None,
) -> tuple[str, bytes | dict]:
    count = await count_export_datasets(db, theme_slug, organization_id)
    filters = {
        "theme": theme_slug,
        "organization_id": str(organization_id) if organization_id else None,
    }
    email = await _email_for_api_key(db, api_key_id)

    if count > EXPORT_SYNC_LIMIT:
        if not async_mode:
            raise HTTPException(
                status_code=413,
                detail=f"{count} jeux — limite synchrone {EXPORT_SYNC_LIMIT}. "
                "Utilisez ?async=true ou affinez les filtres (theme, organization).",
            )
        job = await create_export_job(db, export_format, filters, email, api_key_id)
        schedule_export_job(background_tasks, job.id)
        return "async", {
            "job_id": str(job.id),
            "status": "pending",
            "poll_url": f"/api/v1/export/jobs/{job.id}",
            "total_datasets": count,
            "email_notification": bool(email),
        }

    builders = {
        "json": build_json_export,
        "csv": build_csv_export,
        "xml": build_xml_export,
    }
    content = await builders[export_format](db, theme_slug, organization_id)
    return "sync", content
