import pytest


class TestNotificationEndpoints:
    @pytest.mark.asyncio
    async def test_list_notifications_requires_auth(self, client):
        response = await client.get("/notifications")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_unread_count_requires_auth(self, client):
        response = await client.get("/notifications/unread-count")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_mark_read_requires_auth(self, client):
        response = await client.patch(
            "/notifications/00000000-0000-0000-0000-000000000001/read"
        )
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_mark_all_read_requires_auth(self, client):
        response = await client.post("/notifications/read-all")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_notification_preferences_requires_auth(self, client):
        response = await client.get("/users/me/notification-preferences")
        assert response.status_code == 401


class TestSubscriptionEndpoints:
    @pytest.mark.asyncio
    async def test_list_subscriptions_requires_auth(self, client):
        response = await client.get("/subscriptions")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_subscribe_requires_auth(self, client):
        response = await client.post(
            "/subscriptions",
            json={
                "target_type": "dataset",
                "target_id": "00000000-0000-0000-0000-000000000001",
            },
        )
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_unsubscribe_requires_auth(self, client):
        response = await client.delete(
            "/subscriptions/00000000-0000-0000-0000-000000000001"
        )
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_check_subscription_requires_auth(self, client):
        response = await client.get(
            "/subscriptions/check",
            params={
                "target_type": "dataset",
                "target_id": "00000000-0000-0000-0000-000000000001",
            },
        )
        assert response.status_code == 401
