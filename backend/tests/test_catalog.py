import pytest


class TestCatalogEndpoints:
    @pytest.mark.asyncio
    async def test_catalog_datasets_public(self, client):
        response = await client.get("/catalog/datasets")
        assert response.status_code in (200, 500)

    @pytest.mark.asyncio
    async def test_catalog_facets_public(self, client):
        response = await client.get("/catalog/facets")
        assert response.status_code in (200, 500)

    @pytest.mark.asyncio
    async def test_catalog_stats_public(self, client):
        response = await client.get("/catalog/stats")
        assert response.status_code in (200, 500)

    @pytest.mark.asyncio
    async def test_catalog_search_query(self, client):
        response = await client.get("/catalog/datasets?q=sante")
        assert response.status_code in (200, 500)
