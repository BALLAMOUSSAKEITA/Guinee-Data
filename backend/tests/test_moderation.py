import pytest


class TestModerationEndpoints:
    @pytest.mark.asyncio
    async def test_moderation_queue_requires_admin(self, client):
        response = await client.get("/admin/moderation/queue")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_audit_logs_requires_admin(self, client):
        response = await client.get("/admin/audit-logs")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_permissions_matrix_requires_admin(self, client):
        response = await client.get("/admin/permissions/matrix")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_certify_org_requires_admin(self, client):
        response = await client.post(
            "/admin/organizations/00000000-0000-0000-0000-000000000001/certify"
        )
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_update_report_requires_admin(self, client):
        response = await client.patch(
            "/admin/reports/00000000-0000-0000-0000-000000000001",
            json={"status": "resolved"},
        )
        assert response.status_code == 401
