import pytest


class TestWorkflowEndpoints:
    @pytest.mark.asyncio
    async def test_submit_requires_auth(self, client):
        response = await client.post("/datasets/test-slug/submit")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_admin_validation_requires_auth(self, client):
        response = await client.get("/admin/datasets")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_admin_approve_requires_auth(self, client):
        response = await client.post("/admin/datasets/test-slug/approve")
        assert response.status_code == 401
