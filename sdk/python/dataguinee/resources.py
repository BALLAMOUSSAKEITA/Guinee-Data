"""Ressources API (datasets, organizations)."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING, Any

from dataguinee.models import Dataset, Organization
from dataguinee.pagination import Paginator

if TYPE_CHECKING:
    from dataguinee.client import DataguineeClient


class DatasetsResource:
    def __init__(self, client: DataguineeClient) -> None:
        self._client = client

    def search(
        self,
        *,
        q: str | None = None,
        theme: str | None = None,
        organization: str | None = None,
        format: str | None = None,
        page_size: int = 100,
    ) -> Iterator[Dataset]:
        """Itère sur tous les jeux publiés correspondant aux filtres."""

        def fetch(page: int, size: int) -> tuple[list[Dataset], int]:
            result = self._client.list_datasets(
                page=page,
                page_size=size,
                q=q,
                theme=theme,
                organization=organization,
                format=format,
            )
            return result.items, result.total

        return iter(Paginator(fetch, page_size=page_size))

    def get(self, slug: str) -> Dataset:
        return self._client.get_dataset(slug)


class OrganizationsResource:
    def __init__(self, client: DataguineeClient) -> None:
        self._client = client

    def search(
        self,
        *,
        q: str | None = None,
        org_type: str | None = None,
        page_size: int = 100,
    ) -> Iterator[Organization]:
        def fetch(page: int, size: int) -> tuple[list[Organization], int]:
            result = self._client.list_organizations(page=page, page_size=size, q=q, org_type=org_type)
            return result.items, result.total

        return iter(Paginator(fetch, page_size=page_size))

    def get(self, slug: str) -> Organization:
        return self._client.get_organization(slug)
