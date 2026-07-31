import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.core.rate_limit import client_ip
from app.database import async_session
from app.services import api_usage_service


class ApiUsageLogMiddleware(BaseHTTPMiddleware):
    SKIP_SUFFIXES = ("/docs", "/redoc", "/openapi.json")

    async def dispatch(self, request: Request, call_next) -> Response:
        path = request.url.path
        if not path.startswith("/api/v1"):
            return await call_next(request)
        if any(path.endswith(s) for s in self.SKIP_SUFFIXES):
            return await call_next(request)

        start = time.perf_counter()
        response = await call_next(request)
        latency_ms = int((time.perf_counter() - start) * 1000)

        api_key_id = getattr(request.state, "api_key_id", None)
        parsed_key_id = uuid.UUID(api_key_id) if api_key_id else None

        try:
            async with async_session() as db:
                await api_usage_service.log_request(
                    db,
                    request.method,
                    path,
                    response.status_code,
                    latency_ms,
                    parsed_key_id,
                    client_ip(request),
                )
        except Exception:
            pass

        return response
