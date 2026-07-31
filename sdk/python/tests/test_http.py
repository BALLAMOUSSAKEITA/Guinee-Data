import pytest
import respx
from httpx import Response

from dataguinee.exceptions import AuthenticationError, DataguineeError, RateLimitError
from dataguinee.http import HttpClient

BASE = "http://test/api/v1"


@respx.mock
def test_retry_on_429_then_success(monkeypatch):
    sleeps: list[float] = []
    monkeypatch.setattr("dataguinee.http.time.sleep", lambda s: sleeps.append(s))

    route = respx.get(f"{BASE}/datasets").mock(
        side_effect=[
            Response(429, headers={"Retry-After": "1"}),
            Response(200, json={"ok": True}),
        ]
    )
    http = HttpClient(BASE, max_retries=3)
    data = http.get_json("/datasets")
    assert data == {"ok": True}
    assert route.call_count == 2
    assert len(sleeps) == 1
    http.close()


@respx.mock
def test_rate_limit_exhausted(monkeypatch):
    monkeypatch.setattr("dataguinee.http.time.sleep", lambda _: None)
    respx.get(f"{BASE}/datasets").mock(return_value=Response(429, json={"detail": "limit"}))
    http = HttpClient(BASE, max_retries=2)
    with pytest.raises(RateLimitError):
        http.get_json("/datasets")
    http.close()


@respx.mock
def test_retry_on_500(monkeypatch):
    monkeypatch.setattr("dataguinee.http.time.sleep", lambda _: None)
    route = respx.get(f"{BASE}/datasets").mock(
        side_effect=[Response(503), Response(200, json={"ok": True})]
    )
    http = HttpClient(BASE)
    assert http.get_json("/datasets") == {"ok": True}
    assert route.call_count == 2
    http.close()


@respx.mock
def test_server_error_after_retries(monkeypatch):
    monkeypatch.setattr("dataguinee.http.time.sleep", lambda _: None)
    respx.get(f"{BASE}/datasets").mock(return_value=Response(500, text="error"))
    http = HttpClient(BASE, max_retries=1)
    with pytest.raises(DataguineeError) as exc:
        http.get_json("/datasets")
    assert exc.value.status_code == 500
    http.close()


@respx.mock
def test_authentication_error():
    respx.get(f"{BASE}/datasets").mock(return_value=Response(401, json={"detail": "invalid"}))
    http = HttpClient(BASE, api_key="dg_live_bad")
    with pytest.raises(AuthenticationError):
        http.get_json("/datasets")
    http.close()
