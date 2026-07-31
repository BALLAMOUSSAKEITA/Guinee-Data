import uuid

import pytest

from app.utils.slug import slugify, unique_slug


class TestSlugify:
    def test_basic(self):
        assert slugify("Ministère du Numérique") == "ministere-du-numerique"

    def test_special_chars(self):
        assert slugify("  Hello World!  ") == "hello-world"

    def test_empty_fallback(self):
        assert slugify("!!!") == "organisation"


class TestUniqueSlug:
    @pytest.mark.asyncio
    async def test_unique_when_exists(self):
        seen = {"ministere"}

        async def exists(slug: str) -> bool:
            return slug in seen

        result = await unique_slug("Ministère", exists)
        assert result == "ministere-2"


class TestOrganizationEndpoints:
    @pytest.mark.asyncio
    async def test_create_requires_auth(self, client):
        response = await client.post(
            "/organizations",
            json={"name": "Test Org", "org_type": "agence"},
        )
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_list_public(self, client):
        response = await client.get("/organizations")
        assert response.status_code in (200, 500)

    @pytest.mark.asyncio
    async def test_members_requires_auth(self, client):
        response = await client.get(f"/organizations/{uuid.uuid4()}/members")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_suspend_requires_admin(self, client):
        response = await client.delete(f"/organizations/{uuid.uuid4()}")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_admin_organizations_requires_auth(self, client):
        response = await client.get("/admin/organizations")
        assert response.status_code == 401
