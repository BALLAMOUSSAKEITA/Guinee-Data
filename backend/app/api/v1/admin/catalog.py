from typing import Annotated
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import RequireAdmin
from app.database import get_db
from app.models import License, PlatformSetting, Theme
from app.schemas.backoffice import (
    LicenseCreate,
    LicenseUpdate,
    PlatformSettingsResponse,
    PlatformSettingsUpdate,
    ThemeCreate,
    ThemeUpdate,
)
from app.schemas.dataset import LicenseResponse, ThemeResponse
from app.services import dataset_service as ds_service

catalog_router = APIRouter()

DEFAULT_SETTINGS = {
    "platform_name": "Data Guinée",
    "welcome_text": "La plateforme des données publiques de la République de Guinée",
    "support_email": "support@data.gouv.gn",
    "logo_url": None,
    "legal_notice": "",
    "privacy_policy": "",
    "max_upload_mb": 50,
    "blocked_words": ["spam", "viagra", "casino"],
    "maintenance_mode": False,
    "maintenance_message": "La plateforme est en maintenance. Revenez bientôt.",
}


_settings_cache: dict | None = None


def invalidate_settings_cache() -> None:
    global _settings_cache
    _settings_cache = None


async def _get_settings(db: AsyncSession) -> dict:
    global _settings_cache
    if _settings_cache is not None:
        return dict(_settings_cache)
    result = await db.scalars(select(PlatformSetting))
    settings = dict(DEFAULT_SETTINGS)
    for row in result.all():
        val = row.value.get("v") if isinstance(row.value, dict) else row.value
        settings[row.key] = val
    _settings_cache = settings
    return dict(settings)


@catalog_router.get("/themes", response_model=list[ThemeResponse])
async def admin_list_themes(
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[ThemeResponse]:
    themes = await ds_service.list_themes(db)
    return [ThemeResponse.model_validate(t) for t in themes]


@catalog_router.post("/themes", response_model=ThemeResponse, status_code=201)
async def create_theme(
    data: ThemeCreate,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ThemeResponse:
    existing = await db.scalar(select(Theme).where(Theme.slug == data.slug))
    if existing:
        raise HTTPException(status_code=400, detail="Slug déjà utilisé")
    theme = Theme(name=data.name, slug=data.slug, description=data.description)
    db.add(theme)
    await db.commit()
    await db.refresh(theme)
    return ThemeResponse.model_validate(theme)


@catalog_router.patch("/themes/{theme_id}", response_model=ThemeResponse)
async def update_theme(
    theme_id: int,
    data: ThemeUpdate,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ThemeResponse:
    theme = await db.get(Theme, theme_id)
    if theme is None:
        raise HTTPException(status_code=404, detail="Thématique introuvable")
    if data.name is not None:
        theme.name = data.name
    if data.description is not None:
        theme.description = data.description
    await db.commit()
    await db.refresh(theme)
    return ThemeResponse.model_validate(theme)


@catalog_router.delete("/themes/{theme_id}", status_code=204)
async def delete_theme(
    theme_id: int,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    theme = await db.get(Theme, theme_id)
    if theme is None:
        raise HTTPException(status_code=404, detail="Thématique introuvable")
    await db.delete(theme)
    await db.commit()


@catalog_router.get("/licenses", response_model=list[LicenseResponse])
async def admin_list_licenses(
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[LicenseResponse]:
    licenses = await ds_service.list_licenses(db)
    return [LicenseResponse.model_validate(lic) for lic in licenses]


@catalog_router.post("/licenses", response_model=LicenseResponse, status_code=201)
async def create_license(
    data: LicenseCreate,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> LicenseResponse:
    existing = await db.scalar(select(License).where(License.slug == data.slug))
    if existing:
        raise HTTPException(status_code=400, detail="Slug déjà utilisé")
    lic = License(name=data.name, slug=data.slug, url=data.url, description=data.description)
    db.add(lic)
    await db.commit()
    await db.refresh(lic)
    return LicenseResponse.model_validate(lic)


@catalog_router.patch("/licenses/{license_id}", response_model=LicenseResponse)
async def update_license(
    license_id: int,
    data: LicenseUpdate,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> LicenseResponse:
    lic = await db.get(License, license_id)
    if lic is None:
        raise HTTPException(status_code=404, detail="Licence introuvable")
    if data.name is not None:
        lic.name = data.name
    if data.url is not None:
        lic.url = data.url
    if data.description is not None:
        lic.description = data.description
    await db.commit()
    await db.refresh(lic)
    return LicenseResponse.model_validate(lic)


@catalog_router.get("/settings", response_model=PlatformSettingsResponse)
async def get_platform_settings(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> PlatformSettingsResponse:
    settings = await _get_settings(db)
    return PlatformSettingsResponse(**settings)


@catalog_router.patch("/settings", response_model=PlatformSettingsResponse)
async def update_platform_settings(
    data: PlatformSettingsUpdate,
    _admin: RequireAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> PlatformSettingsResponse:
    updates = data.model_dump(exclude_none=True)
    for key, value in updates.items():
        existing = await db.get(PlatformSetting, key)
        if existing:
            existing.value = {"v": value}
        else:
            db.add(PlatformSetting(key=key, value={"v": value}))
    await db.commit()
    invalidate_settings_cache()
    from app.services.cache_service import invalidate_catalog_cache

    invalidate_catalog_cache()
    settings = await _get_settings(db)
    return PlatformSettingsResponse(**settings)
