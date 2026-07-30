import pytest

from app.utils.slug import slugify


class TestSlugify:
    def test_basic(self):
        assert slugify("Ministère du Numérique") == "ministere-du-numerique"

    def test_special_chars(self):
        assert slugify("  Hello World!  ") == "hello-world"


class TestOrganizationEndpoints:
    @pytest.mark.asyncio
    async def test_create_requires_auth(self, client):
        response = await client.post(
            "/organizations",
            json={"name": "Test Org", "org_type": "agence"},
        )
        assert response.status_code == 401
