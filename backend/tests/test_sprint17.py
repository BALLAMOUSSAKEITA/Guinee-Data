"""Tests Sprint 17 — geo, analytics, likes, scheduler."""

import pytest

from app.utils.geo import extract_bbox_from_geojson, merge_bbox, parse_bbox_param


SAMPLE_GEOJSON = b"""{
  "type": "FeatureCollection",
  "features": [{
    "type": "Feature",
    "geometry": {
      "type": "Polygon",
      "coordinates": [[[-13.5, 9.5], [-13.0, 9.5], [-13.0, 10.0], [-13.5, 10.0], [-13.5, 9.5]]]
    }
  }]
}"""


class TestGeoUtils:
    def test_extract_bbox_from_geojson(self):
        bbox = extract_bbox_from_geojson(SAMPLE_GEOJSON)
        assert bbox == (-13.5, 9.5, -13.0, 10.0)

    def test_merge_bbox(self):
        merged = merge_bbox((-14.0, 9.0, -13.0, 10.0), (-13.5, 9.5, -12.5, 10.5))
        assert merged == (-14.0, 9.0, -12.5, 10.5)

    def test_parse_bbox_param(self):
        assert parse_bbox_param("-13.5,9.5,-13.0,10.0") == (-13.5, 9.5, -13.0, 10.0)

    def test_parse_bbox_invalid(self):
        with pytest.raises(ValueError):
            parse_bbox_param("1,2,3")


class TestAnalyticsEndpoints:
    @pytest.mark.asyncio
    async def test_advanced_analytics_requires_admin(self, client):
        response = await client.get("/admin/analytics/advanced")
        assert response.status_code == 401


class TestGeoEndpoints:
    @pytest.mark.asyncio
    async def test_guinea_regions_geojson(self, client):
        response = await client.get("/geo/regions")
        assert response.status_code == 200
        assert "FeatureCollection" in response.text

    @pytest.mark.asyncio
    async def test_catalog_geo_datasets(self, client):
        response = await client.get("/catalog/geo-datasets")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data


class TestReuseLikes:
    @pytest.mark.asyncio
    async def test_like_requires_auth(self, client):
        response = await client.post("/reuses/test-reuse/like")
        assert response.status_code == 401


class TestCatalogBbox:
    @pytest.mark.asyncio
    async def test_catalog_bbox_invalid(self, client):
        response = await client.get("/catalog/datasets?bbox=invalid")
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_catalog_bbox_valid(self, client):
        response = await client.get("/catalog/datasets?bbox=-15,7,-7,13")
        assert response.status_code == 200
