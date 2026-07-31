import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.config import settings
from app.core.api_rate_limit import check_rate_limit, lookup_cached_api_key_id
from app.core.rate_limit import client_ip
from app.core.security import hash_token
from app.database import async_session
from app.services import api_key_service


class PublicApiRateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting for /api/v1/* — 100 req/min (anon) or 1000 req/min (API key)."""

    SKIP_PATHS = {"/api/v1/openapi.json", "/api/v1/docs", "/api/v1/redoc"}

    async def dispatch(self, request: Request, call_next) -> Response:
        path = request.url.path
        if not path.startswith("/api/v1") or path in self.SKIP_PATHS:
            return await call_next(request)

        limit = settings.api_rate_limit_anon
        scope_key = f"ip:{client_ip(request)}"

        auth = request.headers.get("authorization", "")
        if auth.lower().startswith("bearer "):
            token = auth[7:].strip()
            if token.startswith(api_key_service.API_KEY_PREFIX):
                key_hash = hash_token(token)
                key_id = lookup_cached_api_key_id(key_hash)
                if key_id is None:
                    async with async_session() as db:
                        api_key = await api_key_service.validate_api_key(db, token)
                        if api_key:
                            key_id = str(api_key.id)
                if key_id:
                    limit = settings.api_rate_limit_key
                    scope_key = f"key:{key_id}"
                    request.state.api_key_id = key_id

        result = check_rate_limit(scope_key, limit)

        if not result.allowed:
            retry_after = max(1, result.reset_at - int(time.time()))
            return JSONResponse(
                status_code=429,
                content={"detail": "Limite de requêtes API atteinte. Réessayez plus tard."},
                headers={
                    "Retry-After": str(retry_after),
                    "X-RateLimit-Limit": str(result.limit),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(result.reset_at),
                },
            )

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(result.limit)
        response.headers["X-RateLimit-Remaining"] = str(result.remaining)
        response.headers["X-RateLimit-Reset"] = str(result.reset_at)
        return response
