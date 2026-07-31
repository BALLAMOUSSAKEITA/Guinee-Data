import time
from collections import defaultdict
from threading import Lock

from fastapi import HTTPException, Request, status

from app.config import settings


class InMemoryRateLimiter:
    """Simple in-memory sliding-window rate limiter (single-process)."""

    def __init__(self) -> None:
        self._attempts: dict[str, list[float]] = defaultdict(list)
        self._lock = Lock()

    def is_allowed(self, key: str, limit: int, window_seconds: int) -> bool:
        now = time.monotonic()
        cutoff = now - window_seconds

        with self._lock:
            timestamps = [ts for ts in self._attempts[key] if ts > cutoff]
            if len(timestamps) >= limit:
                self._attempts[key] = timestamps
                return False
            timestamps.append(now)
            self._attempts[key] = timestamps
            return True

    def reset(self, key: str) -> None:
        with self._lock:
            self._attempts.pop(key, None)


_login_limiter = InMemoryRateLimiter()
_comment_limiter = InMemoryRateLimiter()


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    if request.client:
        return request.client.host
    return "unknown"


def client_ip(request: Request) -> str:
    return _client_ip(request)


def check_login_rate_limit(request: Request) -> None:
    key = f"login:{_client_ip(request)}"
    allowed = _login_limiter.is_allowed(
        key,
        limit=settings.login_rate_limit,
        window_seconds=settings.login_rate_window_seconds,
    )
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Trop de tentatives de connexion. Réessayez plus tard.",
        )


def reset_login_rate_limit(request: Request) -> None:
    _login_limiter.reset(f"login:{_client_ip(request)}")


def check_comment_rate_limit(user_id: str) -> None:
    key = f"comment:{user_id}"
    allowed = _comment_limiter.is_allowed(key, limit=10, window_seconds=3600)
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Limite de commentaires atteinte (10/heure). Réessayez plus tard.",
        )
