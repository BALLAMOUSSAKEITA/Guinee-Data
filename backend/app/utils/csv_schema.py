import csv
import io
from typing import Any


def _infer_type(value: str) -> str:
    value = value.strip()
    if not value:
        return "string"
    if value.lower() in ("true", "false"):
        return "boolean"
    try:
        int(value)
        return "integer"
    except ValueError:
        pass
    try:
        float(value)
        return "number"
    except ValueError:
        pass
    return "string"


def detect_csv_schema(content: bytes, encoding: str = "utf-8") -> dict[str, Any]:
    text = content.decode(encoding, errors="replace")
    reader = csv.reader(io.StringIO(text))
    headers = next(reader, None)
    if not headers:
        return {"columns": []}

    sample_row = next(reader, None) or []
    columns = []
    for idx, name in enumerate(headers):
        sample = sample_row[idx] if idx < len(sample_row) else ""
        columns.append({
            "name": name.strip(),
            "type": _infer_type(sample),
        })

    return {"columns": columns}


def csv_to_data_dictionary(schema: dict[str, Any]) -> list[dict[str, str]]:
    return [
        {
            "field": col["name"],
            "description": "",
            "type": col["type"],
            "example": "",
        }
        for col in schema.get("columns", [])
    ]
