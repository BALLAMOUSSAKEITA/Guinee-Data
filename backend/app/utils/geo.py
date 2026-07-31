"""Utilitaires géographiques — extraction bbox GeoJSON."""

import json


def extract_bbox_from_geojson(content: bytes) -> tuple[float, float, float, float] | None:
    """Retourne (min_lon, min_lat, max_lon, max_lat) ou None."""
    try:
        data = json.loads(content.decode("utf-8", errors="replace"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None

    coords: list[tuple[float, float]] = []

    def collect(node: object) -> None:
        if isinstance(node, (int, float)):
            return
        if isinstance(node, list):
            if len(node) >= 2 and isinstance(node[0], (int, float)) and isinstance(node[1], (int, float)):
                coords.append((float(node[0]), float(node[1])))
            else:
                for item in node:
                    collect(item)

    geom_type = data.get("type")
    if geom_type == "FeatureCollection":
        for feature in data.get("features", []):
            geometry = feature.get("geometry") if isinstance(feature, dict) else None
            if isinstance(geometry, dict):
                collect(geometry.get("coordinates"))
    elif geom_type == "Feature":
        geometry = data.get("geometry")
        if isinstance(geometry, dict):
            collect(geometry.get("coordinates"))
    elif geom_type in ("Point", "LineString", "Polygon", "MultiPolygon", "GeometryCollection"):
        collect(data.get("coordinates"))

    if not coords:
        return None

    lons = [c[0] for c in coords]
    lats = [c[1] for c in coords]
    return min(lons), min(lats), max(lons), max(lats)


def merge_bbox(
    existing: tuple[float, float, float, float] | None,
    new: tuple[float, float, float, float],
) -> tuple[float, float, float, float]:
    if existing is None:
        return new
    return (
        min(existing[0], new[0]),
        min(existing[1], new[1]),
        max(existing[2], new[2]),
        max(existing[3], new[3]),
    )


def parse_bbox_param(bbox: str) -> tuple[float, float, float, float]:
    parts = [p.strip() for p in bbox.split(",")]
    if len(parts) != 4:
        raise ValueError("bbox doit être lon_min,lat_min,lon_max,lat_max")
    values = tuple(float(p) for p in parts)
    lon_min, lat_min, lon_max, lat_max = values
    if lon_min >= lon_max or lat_min >= lat_max:
        raise ValueError("bbox invalide")
    return values
