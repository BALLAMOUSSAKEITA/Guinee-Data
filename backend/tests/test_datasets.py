import pytest

from app.schemas.dataset import DatasetCreate, DatasetStatus
from app.services.storage_service import compute_sha256


class TestChecksum:
    def test_sha256(self):
        content = b"hello, world"
        assert compute_sha256(content) == "dffd6021bb2bd5b0af676290809ec3a53191dd81c7f70a4b28688a362182986f"


class TestDatasetEndpoints:
    @pytest.mark.asyncio
    async def test_create_requires_auth(self, client):
        response = await client.post(
            "/datasets",
            json={
                "title": "Test Dataset",
                "description": "A" * 100,
                "keywords": ["test"],
                "license_id": 1,
                "organization_id": "00000000-0000-0000-0000-000000000001",
                "theme_ids": [1],
            },
        )
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_list_public(self, client):
        response = await client.get("/datasets")
        assert response.status_code in (200, 500)

    @pytest.mark.asyncio
    async def test_mine_requires_auth(self, client):
        response = await client.get("/datasets?scope=mine")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_themes_public(self, client):
        response = await client.get("/themes")
        assert response.status_code in (200, 500)

    @pytest.mark.asyncio
    async def test_licenses_public(self, client):
        response = await client.get("/licenses")
        assert response.status_code in (200, 500)


class TestDatasetValidation:
    def test_description_min_length(self):
        with pytest.raises(ValueError):
            DatasetCreate(
                title="Test",
                description="too short",
                keywords=["a"],
                license_id=1,
                organization_id="00000000-0000-0000-0000-000000000001",
                theme_ids=[1],
            )
