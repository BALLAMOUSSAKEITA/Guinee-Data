import pytest

from app.core.api_rate_limit import RateLimitResult, check_rate_limit


class TestPublicApiEndpoints:
    @pytest.mark.asyncio
    async def test_list_datasets_public(self, client):
        response = await client.get("/api/v1/datasets")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert response.headers.get("X-RateLimit-Limit") is not None

    @pytest.mark.asyncio
    async def test_list_themes_public(self, client):
        response = await client.get("/api/v1/themes")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    @pytest.mark.asyncio
    async def test_list_organizations_public(self, client):
        response = await client.get("/api/v1/organizations")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data

    @pytest.mark.asyncio
    async def test_get_dataset_not_found(self, client):
        response = await client.get("/api/v1/datasets/inexistant-slug-xyz")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_unsupported_api_version(self, client):
        response = await client.get(
            "/api/v1/datasets",
            headers={"Accept-Version": "v99"},
        )
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_api_keys_require_auth(self, client):
        response = await client.get("/users/me/api-keys")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_create_api_key_requires_auth(self, client):
        response = await client.post("/users/me/api-keys", json={"name": "Test"})
        assert response.status_code == 401


class TestRateLimit:
    def test_rate_limit_allows_under_limit(self):
        key = "test:unique-key-1"
        for _ in range(5):
            result = check_rate_limit(key, limit=100)
            assert isinstance(result, RateLimitResult)
            assert result.allowed

    def test_rate_limit_blocks_over_limit(self):
        key = "test:unique-key-block"
        limit = 3
        for _ in range(limit):
            check_rate_limit(key, limit=limit)
        result = check_rate_limit(key, limit=limit)
        assert not result.allowed
        assert result.remaining == 0
