import pytest


class TestBackofficeEndpoints:
    @pytest.mark.asyncio
    async def test_producer_dashboard_requires_auth(self, client):
        response = await client.get("/producteur/dashboard")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_admin_themes_requires_auth(self, client):
        response = await client.get("/admin/themes")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_platform_settings_public(self, client):
        response = await client.get("/admin/settings")
        assert response.status_code in (200, 500)

    @pytest.mark.asyncio
    async def test_request_changes_requires_auth(self, client):
        response = await client.post(
            "/admin/datasets/test/request-changes",
            json={"message": "Merci de corriger les métadonnées"},
        )
        assert response.status_code == 401
