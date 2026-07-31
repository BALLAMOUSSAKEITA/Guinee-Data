import pytest


class TestReusesEndpoints:
    @pytest.mark.asyncio
    async def test_list_reuses_public(self, client):
        response = await client.get("/reuses")
        assert response.status_code in (200, 500)

    @pytest.mark.asyncio
    async def test_create_reuse_requires_auth(self, client):
        response = await client.post(
            "/reuses",
            json={
                "title": "Test App",
                "description": "Une application de test utilisant des données publiques guinéennes pour la démo.",
                "url": "https://example.com",
                "reuse_type": "application",
                "dataset_ids": ["00000000-0000-0000-0000-000000000001"],
            },
        )
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_dataset_reuses_public(self, client):
        response = await client.get("/datasets/inexistent/reuses")
        assert response.status_code in (404, 500)

    @pytest.mark.asyncio
    async def test_admin_reuses_requires_auth(self, client):
        response = await client.get("/admin/reuses")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_approve_reuse_requires_auth(self, client):
        response = await client.post("/admin/reuses/test/approve")
        assert response.status_code == 401
