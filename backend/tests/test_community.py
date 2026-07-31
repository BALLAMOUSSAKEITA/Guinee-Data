import pytest

from app.utils.sanitize import sanitize_comment_content


class TestSanitize:
    def test_strips_html_tags(self):
        assert sanitize_comment_content("<script>alert(1)</script>Hello") == "alert(1)Hello"

    def test_escapes_special_chars(self):
        assert sanitize_comment_content('Test & "quotes"') == "Test &amp; &quot;quotes&quot;"


class TestCommunityEndpoints:
    @pytest.mark.asyncio
    async def test_list_dataset_comments_public(self, client):
        response = await client.get("/datasets/test/comments")
        assert response.status_code in (404, 500)

    @pytest.mark.asyncio
    async def test_create_comment_requires_auth(self, client):
        response = await client.post(
            "/datasets/test/comments",
            json={"content": "Un commentaire de test"},
        )
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_create_report_requires_auth(self, client):
        response = await client.post(
            "/reports",
            json={
                "report_type": "qualite_donnees",
                "target_type": "dataset",
                "target_id": "00000000-0000-0000-0000-000000000001",
                "description": "Description du problème signalé pour test.",
            },
        )
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_delete_comment_requires_auth(self, client):
        response = await client.delete(
            "/comments/00000000-0000-0000-0000-000000000001"
        )
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_hide_comment_requires_admin(self, client):
        response = await client.post(
            "/admin/comments/00000000-0000-0000-0000-000000000001/hide"
        )
        assert response.status_code == 401
