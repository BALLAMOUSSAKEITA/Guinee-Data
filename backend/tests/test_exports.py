import csv
import io
import xml.etree.ElementTree as ET

import pytest

from app.services.export_service import CSV_COLUMNS, _row_from_dataset


class TestExportFormats:
    def test_csv_columns_defined(self):
        assert "slug" in CSV_COLUMNS
        assert "api_url" in CSV_COLUMNS

    def test_row_from_dataset_structure(self):
        class FakeOrg:
            name = "Ministère Test"

        class FakeLicense:
            name = "ODbL"

        class FakeResource:
            format = "csv"

        class FakeTheme:
            name = "Santé"

        class FakeDataset:
            id = "00000000-0000-0000-0000-000000000001"
            slug = "test-dataset"
            title = "Jeu test"
            description = "Description test"
            organization = FakeOrg()
            license = FakeLicense()
            themes = [FakeTheme()]
            resources = [FakeResource()]
            updated_at = None

        row = _row_from_dataset(FakeDataset())
        assert row["slug"] == "test-dataset"
        assert row["organization"] == "Ministère Test"
        assert "Santé" in row["themes"]

    def test_xml_well_formed_empty(self):
        root = ET.Element("catalog")
        ET.SubElement(root, "dataset")
        xml_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
        parsed = ET.fromstring(xml_bytes)
        assert parsed.tag == "catalog"


class TestPublicApiExports:
    @pytest.mark.asyncio
    async def test_export_json_public(self, client):
        response = await client.get("/api/v1/export/datasets.json")
        assert response.status_code == 200
        data = response.json()
        assert "datasets" in data
        assert "total" in data

    @pytest.mark.asyncio
    async def test_export_csv_public(self, client):
        response = await client.get("/api/v1/export/datasets.csv")
        assert response.status_code == 200
        assert "text/csv" in response.headers.get("content-type", "")
        reader = csv.reader(io.StringIO(response.text))
        header = next(reader)
        assert "slug" in header
        assert "title" in header

    @pytest.mark.asyncio
    async def test_export_xml_public(self, client):
        response = await client.get("/api/v1/export/datasets.xml")
        assert response.status_code == 200
        root = ET.fromstring(response.content)
        assert root.tag == "catalog"

    @pytest.mark.asyncio
    async def test_openapi_spec_available(self, client):
        response = await client.get("/api/v1/openapi.json")
        assert response.status_code == 200
        spec = response.json()
        assert "openapi" in spec
        assert "paths" in spec

    @pytest.mark.asyncio
    async def test_admin_api_usage_requires_auth(self, client):
        response = await client.get("/admin/api-usage")
        assert response.status_code == 401
