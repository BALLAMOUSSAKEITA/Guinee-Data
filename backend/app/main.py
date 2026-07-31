from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.api.v1 import auth, catalog, comments, datasets, export, geo, health, metrics, news, notifications, organizations, producer, public_api, reports, reuses, stats, subscriptions, users, webhooks
from app.api.v1.admin import analytics as admin_analytics
from app.api.v1.admin import news as admin_news
from app.api.v1.admin import api_usage as admin_api_usage
from app.api.v1.admin import webhooks as admin_webhooks
from app.api.v1.admin import catalog as admin_catalog
from app.api.v1.admin import datasets as admin_datasets
from app.api.v1.admin import moderation as admin_moderation
from app.api.v1.admin import organizations as admin_organizations
from app.api.v1.admin import reuses as admin_reuses
from app.api.v1.admin import stats as admin_stats
from app.api.v1.admin import users as admin_users
from app.config import settings
from app.middleware.api_usage_log import ApiUsageLogMiddleware
from app.middleware.public_api_rate_limit import PublicApiRateLimitMiddleware


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        if not settings.debug:
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response


@asynccontextmanager
async def lifespan(app: FastAPI):
    import asyncio

    from app.services.scheduler_service import run_scheduler_loop

    task = asyncio.create_task(run_scheduler_loop())
    yield
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(ApiUsageLogMiddleware)
app.add_middleware(PublicApiRateLimitMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(metrics.router)
app.include_router(news.router)
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(organizations.router)
app.include_router(datasets.router)
app.include_router(datasets.meta_router)
app.include_router(catalog.router)
app.include_router(geo.router)
app.include_router(stats.router)
app.include_router(reuses.router)
app.include_router(comments.router)
app.include_router(reports.router)
app.include_router(subscriptions.router)
app.include_router(notifications.router)
app.include_router(producer.router)
app.include_router(admin_users.router, prefix="/admin", tags=["admin"])
app.include_router(admin_organizations.router, prefix="/admin", tags=["admin"])
app.include_router(admin_datasets.router, prefix="/admin", tags=["admin"])
app.include_router(admin_catalog.catalog_router, prefix="/admin", tags=["admin"])
app.include_router(admin_stats.router, prefix="/admin", tags=["admin"])
app.include_router(admin_reuses.router, prefix="/admin", tags=["admin"])
app.include_router(admin_moderation.router, prefix="/admin", tags=["admin"])
app.include_router(admin_api_usage.router, prefix="/admin", tags=["admin"])
app.include_router(admin_webhooks.router, prefix="/admin", tags=["admin"])
app.include_router(admin_analytics.router, prefix="/admin", tags=["admin"])
app.include_router(admin_news.router, prefix="/admin", tags=["admin"])

public_api_app = FastAPI(
    title="Data Guinée Public API",
    version="1.0.0",
    description="API REST publique v1 — accès programmatique au catalogue open data.",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)
public_api_app.include_router(public_api.router)
public_api_app.include_router(export.router)
public_api_app.include_router(webhooks.router)
app.mount("/api/v1", public_api_app)


@app.get("/", tags=["root"])
async def root() -> dict[str, str]:
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "public_api": "/api/v1/docs",
    }
