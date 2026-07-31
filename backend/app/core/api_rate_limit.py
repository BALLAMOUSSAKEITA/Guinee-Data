import logging
import time
from dataclasses import dataclass

from app.config import settings
from app.core.rate_limit import InMemoryRateLimiter

logger = logging.getLogger(__name__)

_memory_limiter = InMemoryRateLimiter()
_redis_client = None
_redis_unavailable = False

RATE_LIMIT_WINDOW = 60


@dataclass
class RateLimitResult:
    allowed: bool
    limit: int
    remaining: int
    reset_at: int


def _get_redis():
    global _redis_client, _redis_unavailable
    if _redis_unavailable:
        return None
    if _redis_client is not None:
        return _redis_client
    try:
        import redis

        _redis_client = redis.from_url(settings.redis_url, decode_responses=True)
        _redis_client.ping()
        return _redis_client
    except Exception:
        logger.warning("Redis indisponible — rate limit API en mémoire")
        _redis_unavailable = True
        return None


def check_rate_limit(scope_key: str, limit: int) -> RateLimitResult:
    now = int(time.time())
    reset_at = now + RATE_LIMIT_WINDOW

    client = _get_redis()
    if client is not None:
        redis_key = f"ratelimit:{scope_key}"
        try:
            pipe = client.pipeline()
            pipe.incr(redis_key)
            pipe.ttl(redis_key)
            count, ttl = pipe.execute()
            if ttl == -1:
                client.expire(redis_key, RATE_LIMIT_WINDOW)
                ttl = RATE_LIMIT_WINDOW
            if ttl > 0:
                reset_at = now + ttl
            remaining = max(0, limit - int(count))
            return RateLimitResult(
                allowed=int(count) <= limit,
                limit=limit,
                remaining=remaining,
                reset_at=reset_at,
            )
        except Exception:
            logger.warning("Erreur Redis rate limit — fallback mémoire")

    allowed = _memory_limiter.is_allowed(scope_key, limit, RATE_LIMIT_WINDOW)
    used = limit if not allowed else limit - 1
    return RateLimitResult(
        allowed=allowed,
        limit=limit,
        remaining=max(0, limit - used if allowed else 0),
        reset_at=reset_at,
    )


def cache_api_key_hash(key_hash: str, key_id: str) -> None:
    client = _get_redis()
    if client is None:
        return
    try:
        client.set(f"apikey:{key_hash}", key_id)
    except Exception:
        pass


def uncache_api_key_hash(key_hash: str) -> None:
    client = _get_redis()
    if client is None:
        return
    try:
        client.delete(f"apikey:{key_hash}")
    except Exception:
        pass


def lookup_cached_api_key_id(key_hash: str) -> str | None:
    client = _get_redis()
    if client is None:
        return None
    try:
        return client.get(f"apikey:{key_hash}")
    except Exception:
        return None
