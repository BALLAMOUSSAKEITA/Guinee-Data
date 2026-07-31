from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.schemas.health import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check(db: AsyncSession = Depends(get_db)) -> HealthResponse:
    services: dict[str, str] = {"api": "ok"}

    try:
        await db.execute(text("SELECT 1"))
        services["database"] = "ok"
    except Exception:
        services["database"] = "error"

    from app.core.api_rate_limit import _get_redis

    client = _get_redis()
    if client is not None:
        try:
            client.ping()
            services["redis"] = "ok"
        except Exception:
            services["redis"] = "error"
    else:
        services["redis"] = "unavailable"

    status = "ok" if services.get("database") == "ok" and services.get("api") == "ok" else "degraded"

    return HealthResponse(
        status=status,
        version=settings.app_version,
        services=services,
    )
