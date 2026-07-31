import hashlib
import hmac
import json

import pytest
from fastapi import HTTPException

from app.services.webhook_service import (
    SECRET_PREFIX,
    sign_payload,
    validate_webhook_url,
    verify_signature,
)


class TestWebhookSecurity:
    def test_sign_and_verify(self):
        secret = f"{SECRET_PREFIX}testsecret"
        payload = b'{"event":"dataset.published"}'
        sig = sign_payload(secret, payload)
        assert verify_signature(secret, payload, sig)
        assert not verify_signature(secret, payload, "sha256=invalid")

    def test_validate_https_required_when_not_debug(self, monkeypatch):
        from app.config import settings

        monkeypatch.setattr(settings, "debug", False)
        with pytest.raises(HTTPException):
            validate_webhook_url("http://example.com/hook")

    def test_validate_https_ok_in_debug(self, monkeypatch):
        from app.config import settings

        monkeypatch.setattr(settings, "debug", True)
        validate_webhook_url("http://localhost:3000/hook")


class TestWebhookEndpoints:
    @pytest.mark.asyncio
    async def test_list_webhooks_requires_auth(self, client):
        response = await client.get("/api/v1/webhooks")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_create_webhook_requires_auth(self, client):
        response = await client.post(
            "/api/v1/webhooks",
            json={"url": "https://example.com/hook", "events": ["dataset.published"]},
        )
        assert response.status_code == 401


class TestDataApi:
    @pytest.mark.asyncio
    async def test_catalog_organizations_data(self, client):
        response = await client.get("/api/v1/datasets/catalogue-organisations/data")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data

    @pytest.mark.asyncio
    async def test_catalog_themes_data(self, client):
        response = await client.get("/api/v1/datasets/catalogue-thematiques/data")
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_admin_webhook_deliveries_requires_admin(self, client):
        response = await client.get("/admin/webhook-deliveries")
        assert response.status_code == 401
