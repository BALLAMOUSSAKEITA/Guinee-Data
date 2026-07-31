"""Cache Redis avec fallback silencieux."""

import json
import logging
from typing import Any

from app.core.api_rate_limit import _get_redis

logger = logging.getLogger(__name__)

CACHE_PREFIX = "cache:"
DEFAULT_TTL = 300


def cache_get(key: str) -> Any | None:
    client = _get_redis()
    if client is None:
        return None
    try:
        raw = client.get(f"{CACHE_PREFIX}{key}")
        return json.loads(raw) if raw else None
    except Exception:
        logger.debug("Cache miss/error for %s", key)
        return None


def cache_set(key: str, value: Any, ttl: int = DEFAULT_TTL) -> None:
    client = _get_redis()
    if client is None:
        return
    try:
        client.setex(f"{CACHE_PREFIX}{key}", ttl, json.dumps(value, default=str))
    except Exception:
        pass


def cache_delete(*keys: str) -> None:
    client = _get_redis()
    if client is None:
        return
    try:
        if keys:
            client.delete(*[f"{CACHE_PREFIX}{k}" for k in keys])
    except Exception:
        pass


def invalidate_catalog_cache() -> None:
    cache_delete("catalog:stats", "catalog:facets", "stats:global", "homepage:latest")


def invalidate_news_cache() -> None:
    cache_delete("news:list", "news:featured")
