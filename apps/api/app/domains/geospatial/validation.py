from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

from pyproj import Geod
from shapely.geometry import shape
from shapely.geometry.base import BaseGeometry

from app.core.config import Settings
from app.core.errors import AppError

_GEOD = Geod(ellps="WGS84")


@dataclass(frozen=True)
class ValidatedGeometry:
    geometry: dict[str, Any]
    bbox: tuple[float, float, float, float]
    area_km2: float
    vertex_count: int


def _coords_out_of_range(geometry: BaseGeometry) -> bool:
    minx, miny, maxx, maxy = geometry.bounds
    return minx < -180 or maxx > 180 or miny < -90 or maxy > 90


def validate_geometry(raw: dict[str, Any], settings: Settings) -> ValidatedGeometry:
    try:
        geometry = shape(raw)
    except Exception as exc:
        raise AppError(422, "invalid_geometry", "GeoJSON geometry could not be parsed") from exc
    if geometry.geom_type not in {"Polygon", "MultiPolygon"}:
        raise AppError(422, "invalid_geometry", "AOI must be a Polygon or MultiPolygon")
    if geometry.is_empty:
        raise AppError(422, "invalid_geometry", "AOI geometry is empty")
    if not geometry.is_valid:
        raise AppError(422, "invalid_geometry", "AOI geometry is not valid (self-intersections?)")
    if _coords_out_of_range(geometry):
        raise AppError(422, "invalid_geometry", "AOI coordinates must be in EPSG:4326")
    vertex_count = len(geometry.exterior.coords) if geometry.geom_type == "Polygon" else sum(
        len(part.exterior.coords) for part in geometry.geoms
    )
    if vertex_count > settings.max_aoi_vertices:
        raise AppError(
            422,
            "aoi_too_complex",
            f"AOI exceeds {settings.max_aoi_vertices} vertices",
        )
    area_m2, _ = _GEOD.geometry_area_perimeter(geometry)
    area_km2 = abs(area_m2) / 1_000_000
    if area_km2 > settings.max_aoi_area_km2:
        raise AppError(
            422,
            "aoi_too_large",
            f"AOI area {area_km2:,.0f} km² exceeds the {settings.max_aoi_area_km2:,.0f} km² limit",
        )
    minx, miny, maxx, maxy = geometry.bounds
    return ValidatedGeometry(
        geometry=raw,
        bbox=(minx, miny, maxx, maxy),
        area_km2=round(area_km2, 3),
        vertex_count=vertex_count,
    )


def validate_bbox(values: list[float] | tuple[float, ...]) -> tuple[float, float, float, float]:
    if len(values) != 4:
        raise AppError(422, "invalid_bbox", "bbox must contain [west, south, east, north]")
    west, south, east, north = (float(v) for v in values)
    if not (-180 <= west < east <= 180):
        raise AppError(422, "invalid_bbox", "Longitude bounds are invalid or cross the antimeridian")
    if not (-90 <= south < north <= 90):
        raise AppError(422, "invalid_bbox", "Latitude bounds are invalid")
    return west, south, east, north


def validate_date_range(
    date_from: datetime | None, date_to: datetime | None, settings: Settings
) -> tuple[datetime, datetime, str]:
    now = datetime.now(UTC)
    end = date_to or now
    start = date_from or (end - timedelta(days=30))
    if start.tzinfo is None:
        start = start.replace(tzinfo=UTC)
    if end.tzinfo is None:
        end = end.replace(tzinfo=UTC)
    start = start.astimezone(UTC)
    end = end.astimezone(UTC)
    if start >= end:
        raise AppError(422, "invalid_date_range", "date_from must be earlier than date_to")
    if end > now + timedelta(days=1):
        raise AppError(422, "invalid_date_range", "date_to cannot be in the future")
    if (end - start).days > settings.search_max_range_days:
        raise AppError(
            422,
            "date_range_too_large",
            f"Date range cannot exceed {settings.search_max_range_days} days",
        )
    return start, end, f"{start.isoformat().replace('+00:00', 'Z')}/{end.isoformat().replace('+00:00', 'Z')}"
