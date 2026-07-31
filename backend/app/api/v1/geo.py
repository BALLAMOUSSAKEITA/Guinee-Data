from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

router = APIRouter(prefix="/geo", tags=["geo"])

_DATA_DIR = Path(__file__).resolve().parents[3] / "data"


@router.get("/regions")
async def guinea_regions() -> FileResponse:
    """Contours administratifs simplifiés de Guinée (régions)."""
    path = _DATA_DIR / "guinea_regions.geojson"
    return FileResponse(path, media_type="application/geo+json", filename="guinea_regions.geojson")
