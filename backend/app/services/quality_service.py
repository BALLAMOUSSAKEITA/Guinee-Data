"""Score qualité des jeux de données et validation à l'upload."""

import csv
import io
import json
from datetime import datetime, timedelta, timezone

from app.models import Dataset

QUALITY_THRESHOLD = 80


def validate_csv_content(content: bytes) -> list[str]:
    errors: list[str] = []
    try:
        text = content.decode("utf-8", errors="replace")
        reader = csv.reader(io.StringIO(text))
        headers = next(reader, None)
        if not headers or not any(h.strip() for h in headers):
            errors.append("CSV sans en-têtes valides")
            return errors
        row_count = sum(1 for _ in reader)
        if row_count == 0:
            errors.append("CSV sans lignes de données")
    except Exception as exc:
        errors.append(f"CSV illisible: {exc}")
    return errors


def validate_json_content(content: bytes) -> list[str]:
    errors: list[str] = []
    try:
        data = json.loads(content.decode("utf-8", errors="replace"))
        if isinstance(data, list) and len(data) == 0:
            errors.append("JSON tableau vide")
        elif isinstance(data, dict) and not data:
            errors.append("JSON objet vide")
    except json.JSONDecodeError as exc:
        errors.append(f"JSON invalide: {exc.msg}")
    return errors


def validate_upload_content(content: bytes, fmt: str) -> list[str]:
    fmt = fmt.lower()
    if fmt == "csv":
        return validate_csv_content(content)
    if fmt == "json":
        return validate_json_content(content)
    return []


def compute_quality_score(dataset: Dataset) -> tuple[int, dict]:
    """Retourne (score 0-100, détails par critère)."""
    details: dict[str, bool] = {}
    score = 0

    if dataset.title and len(dataset.title.strip()) >= 3:
        details["title"] = True
        score += 5
    else:
        details["title"] = False

    if dataset.description and len(dataset.description.strip()) >= 100:
        details["description"] = True
        score += 15
    else:
        details["description"] = False

    if dataset.keywords and len(dataset.keywords) >= 1:
        details["keywords"] = True
        score += 10
    else:
        details["keywords"] = False

    if dataset.license_id:
        details["license"] = True
        score += 10
    else:
        details["license"] = False

    if dataset.themes and len(dataset.themes) >= 1:
        details["themes"] = True
        score += 10
    else:
        details["themes"] = False

    if dataset.temporal_coverage_start or dataset.temporal_coverage_end:
        details["temporal_coverage"] = True
        score += 10
    else:
        details["temporal_coverage"] = False

    if dataset.update_frequency:
        details["update_frequency"] = True
        score += 5
    else:
        details["update_frequency"] = False

    if dataset.resources and len(dataset.resources) >= 1:
        details["resources"] = True
        score += 15
    else:
        details["resources"] = False

    if dataset.schema or dataset.data_dictionary:
        details["schema"] = True
        score += 10
    else:
        details["schema"] = False

    if dataset.updated_at:
        age = datetime.now(timezone.utc) - dataset.updated_at.replace(tzinfo=timezone.utc)
        recent = age <= timedelta(days=365)
        details["recent_update"] = recent
        if recent:
            score += 10
    else:
        details["recent_update"] = False

    if dataset.bbox_min_lon is not None:
        details["geographic_coverage"] = True
        score += 5
    else:
        details["geographic_coverage"] = False

    formats = {r.format for r in (dataset.resources or [])}
    if formats and formats.issubset({"csv", "json", "xlsx", "pdf", "geojson", "xml", "zip"}):
        details["valid_formats"] = True
        score += 5
    else:
        details["valid_formats"] = bool(formats)

    return min(100, score), details


def is_quality_badge_eligible(score: int) -> bool:
    return score >= QUALITY_THRESHOLD


def is_stale(dataset: Dataset, threshold_days: int = 365) -> bool:
    if not dataset.updated_at:
        return True
    age = datetime.now(timezone.utc) - dataset.updated_at.replace(tzinfo=timezone.utc)
    return age > timedelta(days=threshold_days)
