"""Couche HTTP avec retry et gestion d'erreurs."""

from __future__ import annotations

import time
from typing import Any

import httpx

from dataguinee.exceptions import (
    AuthenticationError,
    DataguineeError,
    NotFoundError,
    RateLimitError,
)

DEFAULT_TIMEOUT = 30.0
MAX_RETRIES = 3
RETRY_STATUS = {429, 500, 502, 503, 504}


class HttpClient:
    def __init__(
        self,
        base_url: str,
        api_key: str | None = None,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = MAX_RETRIES,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.max_retries = max_retries
        headers: dict[str, str] = {"Accept": "application/json", "User-Agent": "dataguinee-client/0.1.0"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        self._client = httpx.Client(
            base_url=self.base_url,
            headers=headers,
            timeout=timeout,
            follow_redirects=True,
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> HttpClient:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def _raise_for_status(self, response: httpx.Response) -> None:
        if response.is_success:
            return
        detail = response.text[:200] if response.text else response.reason_phrase
        if response.status_code == 404:
            raise NotFoundError(detail or "Ressource introuvable", status_code=404)
        if response.status_code in (401, 403):
            raise AuthenticationError(detail or "Authentification invalide", status_code=response.status_code)
        if response.status_code == 429:
            retry_after = response.headers.get("Retry-After")
            raise RateLimitError(
                detail or "Limite de requêtes atteinte",
                retry_after=int(retry_after) if retry_after and retry_after.isdigit() else None,
            )
        raise DataguineeError(detail or f"Erreur HTTP {response.status_code}", status_code=response.status_code)

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        stream: bool = False,
    ) -> httpx.Response:
        last_response: httpx.Response | None = None
        for attempt in range(self.max_retries + 1):
            response = self._client.request(method, path, params=params)
            last_response = response
            if response.status_code not in RETRY_STATUS:
                self._raise_for_status(response)
                return response
            if attempt >= self.max_retries:
                break
            wait = 2**attempt
            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After")
                if retry_after and retry_after.isdigit():
                    wait = max(wait, int(retry_after))
            time.sleep(wait)

        assert last_response is not None
        self._raise_for_status(last_response)
        return last_response

    def get_json(self, path: str, *, params: dict[str, Any] | None = None) -> Any:
        return self.request("GET", path, params=params).json()

    def download(self, path: str, *, params: dict[str, Any] | None = None) -> bytes:
        response = self.request("GET", path, params=params)
        return response.content
