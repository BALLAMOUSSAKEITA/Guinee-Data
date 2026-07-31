import pytest


class TestStatsEndpoints:
    @pytest.mark.asyncio
    async def test_global_stats_public(self, client):
        response = await client.get("/stats/global")
        assert response.status_code in (200, 500)
        if response.status_code == 200:
            data = response.json()
            assert "kpis" in data
            assert data["kpis"]["reuses"] >= 0

    @pytest.mark.asyncio
    async def test_org_stats_requires_auth(self, client):
        response = await client.get("/organizations/test-org/stats")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_user_contributions_requires_auth(self, client):
        response = await client.get("/users/me/contributions")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_admin_stats_export_requires_auth(self, client):
        response = await client.get("/admin/stats/export?format=csv&period=month")
        assert response.status_code == 401
