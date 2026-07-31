import uuid

import pytest

from app.services.resource_service import preview_resource_content


class TestResourceEndpoints:
    @pytest.mark.asyncio
    async def test_download_requires_published(self, client):
        response = await client.get(
            f"/datasets/unknown-slug/resources/{uuid.uuid4()}/download",
            follow_redirects=False,
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_preview_requires_published(self, client):
        response = await client.get(
            f"/datasets/unknown-slug/resources/{uuid.uuid4()}/preview",
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_view_unknown_dataset(self, client):
        response = await client.post("/datasets/unknown-slug/view")
        assert response.status_code == 404


def test_preview_csv():
    content = b"nom,age\nAlice,30\nBob,25\nCarol,22\n"
    result = preview_resource_content(content, "csv", limit=10)
    assert result["type"] == "table"
    assert result["headers"] == ["nom", "age"]
    assert len(result["rows"]) == 3


def test_preview_json_array():
    content = b'[{"id": 1, "name": "A"}, {"id": 2, "name": "B"}]'
    result = preview_resource_content(content, "json")
    assert result["type"] == "table"
    assert "id" in result["headers"]
