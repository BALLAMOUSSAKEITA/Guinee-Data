import uuid

import pytest
import respx
from httpx import Response

from dataguinee import DataguineeClient
from dataguinee.exceptions import NotFoundError, RateLimitError
from dataguinee.http import HttpClient
from dataguinee.pagination import Paginator

BASE = "http://test/api/v1"
DATASET_ID = "00000000-0000-0000-0000-000000000001"
RESOURCE_ID = "00000000-0000-0000-0000-000000000002"


@pytest.fixture
def sample_dataset():
    return {
        "id": DATASET_ID,
        "title": "Indicateurs santé",
        "slug": "indicateurs-sante",
        "description": "Description test " * 20,
        "keywords": ["santé"],
        "license_name": "ODbL",
        "organization_id": DATASET_ID,
        "organization_name": "Ministère Santé",
        "organization_slug": "ministere-sante",
        "theme_names": ["Santé"],
        "status": "published",
        "resources": [],
        "created_at": "2025-01-01T00:00:00Z",
        "updated_at": "2025-01-15T00:00:00Z",
    }


@respx.mock
def test_list_datasets(sample_dataset):
    respx.get(f"{BASE}/datasets").mock(
        return_value=Response(
            200,
            json={"items": [sample_dataset], "total": 1, "page": 1, "page_size": 20},
        )
    )
    client = DataguineeClient(BASE)
    page = client.list_datasets(q="santé")
    assert page.total == 1
    assert page.items[0].title == "Indicateurs santé"
    assert page.items[0].organization is not None
    assert page.items[0].organization.name == "Ministère Santé"
    client.close()


@respx.mock
def test_get_dataset(sample_dataset):
    respx.get(f"{BASE}/datasets/indicateurs-sante").mock(
        return_value=Response(200, json=sample_dataset)
    )
    client = DataguineeClient(BASE)
    ds = client.get_dataset("indicateurs-sante")
    assert ds.slug == "indicateurs-sante"
    client.close()


@respx.mock
def test_get_dataset_not_found():
    respx.get(f"{BASE}/datasets/inexistant").mock(return_value=Response(404, json={"detail": "Introuvable"}))
    client = DataguineeClient(BASE)
    with pytest.raises(NotFoundError):
        client.get_dataset("inexistant")
    client.close()


@respx.mock
def test_download_resource(tmp_path):
    respx.get(f"{BASE}/datasets/test/resources/{RESOURCE_ID}/download").mock(
        return_value=Response(200, content=b"col1,col2\n1,2\n")
    )
    client = DataguineeClient(BASE)
    dest = client.download_resource("test", RESOURCE_ID, tmp_path / "data.csv")
    assert dest.read_bytes() == b"col1,col2\n1,2\n"
    client.close()


@respx.mock
def test_list_organizations():
    org = {
        "id": DATASET_ID,
        "name": "Ministère",
        "slug": "ministere",
        "description": None,
        "status": "active",
        "dataset_count": 5,
        "member_count": 3,
        "created_at": "2025-01-01T00:00:00Z",
        "updated_at": "2025-01-01T00:00:00Z",
    }
    respx.get(f"{BASE}/organizations").mock(
        return_value=Response(200, json={"items": [org], "total": 1, "page": 1, "page_size": 20})
    )
    client = DataguineeClient(BASE)
    page = client.list_organizations()
    assert page.items[0].name == "Ministère"
    client.close()


@respx.mock
def test_datasets_search_pagination(sample_dataset):
    page1 = {"items": [sample_dataset], "total": 2, "page": 1, "page_size": 1}
    page2 = {
        "items": [{**sample_dataset, "id": str(uuid.uuid4()), "slug": "autre", "title": "Autre"}],
        "total": 2,
        "page": 2,
        "page_size": 1,
    }
    route = respx.get(f"{BASE}/datasets").mock(side_effect=[
        Response(200, json=page1),
        Response(200, json=page2),
    ])
    client = DataguineeClient(BASE)
    results = list(client.datasets.search(page_size=1))
    assert len(results) == 2
    assert route.call_count == 2
    client.close()


@respx.mock
def test_api_key_header():
    route = respx.get(f"{BASE}/datasets").mock(
        return_value=Response(200, json={"items": [], "total": 0, "page": 1, "page_size": 20})
    )
    client = DataguineeClient(BASE, api_key="dg_live_testkey123")
    client.list_datasets()
    assert route.calls[0].request.headers["Authorization"] == "Bearer dg_live_testkey123"
    client.close()


@respx.mock
def test_client_context_manager(sample_dataset):
    respx.get(f"{BASE}/datasets").mock(
        return_value=Response(200, json={"items": [], "total": 0, "page": 1, "page_size": 20})
    )
    with DataguineeClient(BASE) as client:
        client.list_datasets()


@respx.mock
def test_get_organization():
    org = {
        "id": DATASET_ID,
        "name": "Ministère",
        "slug": "ministere",
        "status": "active",
        "dataset_count": 1,
        "member_count": 1,
        "created_at": "2025-01-01T00:00:00Z",
        "updated_at": "2025-01-01T00:00:00Z",
    }
    respx.get(f"{BASE}/organizations/ministere").mock(return_value=Response(200, json=org))
    with DataguineeClient(BASE) as client:
        assert client.get_organization("ministere").slug == "ministere"

