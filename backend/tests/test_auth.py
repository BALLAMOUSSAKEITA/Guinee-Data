import pytest

from app.core.rate_limit import InMemoryRateLimiter
from app.core.security import hash_password, hash_token, verify_password
from app.schemas.auth import validate_password_strength


@pytest.mark.asyncio
async def test_register_validation_weak_password(client):
    response = await client.post(
        "/auth/register",
        json={
            "email": "test@example.gn",
            "password": "weak",
            "first_name": "Test",
            "last_name": "User",
        },
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_requires_body(client):
    response = await client.post("/auth/login", json={})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_users_me_requires_auth(client):
    response = await client.get("/users/me")
    assert response.status_code == 401
    assert response.json()["detail"] == "Authentification requise"


@pytest.mark.asyncio
async def test_admin_users_requires_auth(client):
    response = await client.get("/admin/users")
    assert response.status_code == 401


def test_hash_token_is_deterministic():
    assert hash_token("same-token") == hash_token("same-token")
    assert hash_token("token-a") != hash_token("token-b")


def test_validate_password_strength():
    assert validate_password_strength("Secure1Pass") == "Secure1Pass"
    with pytest.raises(ValueError):
        validate_password_strength("short")


def test_hash_and_verify_password():
    hashed = hash_password("Secure1Pass")
    assert verify_password("Secure1Pass", hashed)
    assert not verify_password("wrong", hashed)


def test_rate_limiter_blocks_after_limit():
    limiter = InMemoryRateLimiter()
    key = "test-ip"
    for _ in range(5):
        assert limiter.is_allowed(key, limit=5, window_seconds=60)
    assert not limiter.is_allowed(key, limit=5, window_seconds=60)
