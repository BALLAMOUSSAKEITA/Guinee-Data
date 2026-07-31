"""Client principal Data Guinée."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

from dataguinee.http import DEFAULT_TIMEOUT, HttpClient
from dataguinee.models import Dataset, DatasetListPage, Organization, OrganizationListPage
from dataguinee.resources import DatasetsResource, OrganizationsResource


class DataguineeClient:
    """Client Python pour l'API REST publique Data Guinée v1."""

    def __init__(
        self,
        base_url: str,
        api_key: str | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self._http = HttpClient(base_url, api_key=api_key, timeout=timeout)
        self.datasets = DatasetsResource(self)
        self.organizations = OrganizationsResource(self)

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> DataguineeClient:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def list_datasets(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        q: str | None = None,
        theme: str | None = None,
        organization: str | None = None,
        format: str | None = None,
    ) -> DatasetListPage:
        params: dict[str, Any] = {"page": page, "page_size": page_size}
        if q:
            params["q"] = q
        if theme:
            params["theme"] = theme
        if organization:
            params["organization"] = organization
        if format:
            params["format"] = format
        data = self._http.get_json("/datasets", params=params)
        return DatasetListPage.model_validate(data)

    def get_dataset(self, slug: str) -> Dataset:
        data = self._http.get_json(f"/datasets/{slug}")
        return Dataset.model_validate(data)

    def download_resource(
        self,
        dataset_slug: str,
        resource_id: str | uuid.UUID,
        path: str | Path,
    ) -> Path:
        dest = Path(path)
        content = self._http.download(
            f"/datasets/{dataset_slug}/resources/{resource_id}/download",
        )
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(content)
        return dest

    def list_organizations(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        q: str | None = None,
        org_type: str | None = None,
    ) -> OrganizationListPage:
        params: dict[str, Any] = {"page": page, "page_size": page_size}
        if q:
            params["q"] = q
        if org_type:
            params["org_type"] = org_type
        data = self._http.get_json("/organizations", params=params)
        return OrganizationListPage.model_validate(data)

    def get_organization(self, slug: str) -> Organization:
        data = self._http.get_json(f"/organizations/{slug}")
        return Organization.model_validate(data)
