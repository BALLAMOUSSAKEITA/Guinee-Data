"""Tests Sprint 18 — cache, qualité, actualités, metrics."""

import pytest

from app.services.quality_service import (
    compute_quality_score,
    validate_csv_content,
    validate_json_content,
)


class TestQualityService:
    def test_validate_csv_ok(self):
        content = b"col1,col2\nval1,val2\n"
        assert validate_csv_content(content) == []

    def test_validate_csv_no_rows(self):
        content = b"col1,col2\n"
        errors = validate_csv_content(content)
        assert any("lignes" in e for e in errors)

    def test_validate_json_invalid(self):
        errors = validate_json_content(b"{invalid")
        assert len(errors) == 1


class TestNewsEndpoints:
    @pytest.mark.asyncio
    async def test_list_news_public(self, client):
        response = await client.get("/news")
        assert response.status_code == 200
        assert "items" in response.json()

    @pytest.mark.asyncio
    async def test_admin_news_requires_auth(self, client):
        response = await client.get("/admin/news")
        assert response.status_code == 401


class TestMetrics:
    @pytest.mark.asyncio
    async def test_prometheus_metrics(self, client):
        response = await client.get("/metrics")
        assert response.status_code == 200
        assert "dataguinee_uptime_seconds" in response.text


class TestHealth:
    @pytest.mark.asyncio
    async def test_health_includes_redis(self, client):
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "redis" in data["services"]


class TestProducerStale:
    @pytest.mark.asyncio
    async def test_stale_datasets_requires_auth(self, client):
        response = await client.get("/producteur/stale-datasets")
        assert response.status_code == 401
