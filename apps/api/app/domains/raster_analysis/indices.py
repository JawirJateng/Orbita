from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

NIR_ALIASES = ("nir", "nir08")
# Surface reflectance is non-negative; anything at or below zero is offset artefact.
REFLECTANCE_FLOOR = 0.0
# Sum of two reflectances below this makes the normalized ratio pure noise.
DENOMINATOR_FLOOR = 0.01
INDEX_SPECS: dict[str, dict[str, Any]] = {
    "ndvi": {
        "label": "NDVI",
        "formula": "(NIR - Red) / (NIR + Red)",
        "bands": ("nir", "red"),
        "description": "Normalized Difference Vegetation Index",
    },
    "ndwi": {
        "label": "NDWI (McFeeters)",
        "formula": "(Green - NIR) / (Green + NIR)",
        "bands": ("green", "nir"),
        "description": "McFeeters water index",
    },
    "mndwi": {
        "label": "MNDWI",
        "formula": "(Green - SWIR1) / (Green + SWIR1)",
        "bands": ("green", "swir16"),
        "description": "Modified Normalized Difference Water Index",
    },
    "ndbi": {
        "label": "NDBI",
        "formula": "(SWIR1 - NIR) / (SWIR1 + NIR)",
        "bands": ("swir16", "nir"),
        "description": "Normalized Difference Built-up Index",
    },
    "ndmi": {
        "label": "NDMI",
        "formula": "(NIR - SWIR1) / (NIR + SWIR1)",
        "bands": ("nir", "swir16"),
        "description": "Normalized Difference Moisture Index",
    },
    "savi": {
        "label": "SAVI",
        "formula": "((NIR - Red) / (NIR + Red + L)) * (1 + L)",
        "bands": ("nir", "red"),
        "description": "Soil Adjusted Vegetation Index (L = 0.5)",
    },
}

COLORMAPS: dict[str, list[tuple[float, tuple[int, int, int]]]] = {
    "ndvi": [
        (0.0, (165, 0, 38)),
        (0.25, (215, 48, 39)),
        (0.45, (253, 174, 97)),
        (0.55, (255, 255, 191)),
        (0.7, (166, 217, 106)),
        (0.85, (26, 152, 80)),
        (1.0, (0, 104, 55)),
    ],
    "savi": [
        (0.0, (165, 0, 38)),
        (0.4, (253, 174, 97)),
        (0.6, (255, 255, 191)),
        (0.8, (26, 152, 80)),
        (1.0, (0, 104, 55)),
    ],
    "ndwi": [
        (0.0, (140, 81, 10)),
        (0.4, (255, 255, 224)),
        (0.55, (199, 233, 255)),
        (0.75, (66, 146, 198)),
        (1.0, (8, 48, 107)),
    ],
    "mndwi": [
        (0.0, (140, 81, 10)),
        (0.4, (255, 255, 224)),
        (0.55, (199, 233, 255)),
        (0.75, (66, 146, 198)),
        (1.0, (8, 48, 107)),
    ],
    "ndmi": [
        (0.0, (140, 81, 10)),
        (0.45, (255, 255, 224)),
        (0.65, (144, 205, 244)),
        (0.85, (33, 113, 181)),
        (1.0, (5, 48, 97)),
    ],
    "ndbi": [
        (0.0, (0, 104, 55)),
        (0.4, (255, 255, 191)),
        (0.6, (253, 174, 97)),
        (0.8, (215, 48, 39)),
        (1.0, (103, 0, 13)),
    ],
}


@dataclass(frozen=True)
class IndexResult:
    array: np.ma.MaskedArray
    vmin: float
    vmax: float
    valid_pixels: int
    total_pixels: int
    statistics: dict[str, float | int]


def band_aliases(name: str) -> tuple[str, ...]:
    if name == "nir":
        return NIR_ALIASES
    return (name,)


def compute_index(
    name: str, bands: dict[str, np.ndarray], valid: dict[str, np.ndarray] | None = None
) -> IndexResult:
    if name not in INDEX_SPECS:
        raise ValueError(f"Unsupported index: {name}")
    spec = INDEX_SPECS[name]
    required = spec["bands"]
    arrays: list[np.ndarray] = []
    masks: list[np.ndarray] = []
    for band in required:
        if band not in bands:
            raise ValueError(f"Missing band: {band}")
        array = np.asarray(bands[band], dtype="float64")
        arrays.append(array)
        band_valid = valid.get(band) if valid else None
        if band_valid is None:
            band_valid = np.isfinite(array)
        masks.append(np.asarray(band_valid, dtype=bool) & np.isfinite(array))
    combined = masks[0].copy()
    for band_mask in masks[1:]:
        combined &= band_mask

    a, b = arrays
    # Sentinel-2 BOA offsets push dark pixels slightly below zero; measured surface
    # reflectance cannot, so those pixels carry no usable signal.
    for array in arrays:
        combined &= array > REFLECTANCE_FLOOR
    with np.errstate(divide="ignore", invalid="ignore"):
        if name == "ndvi":
            numerator, denominator = a - b, a + b
            result = numerator / denominator
        elif name == "ndwi":
            numerator, denominator = a - b, a + b
            result = numerator / denominator
        elif name == "mndwi":
            numerator, denominator = a - b, a + b
            result = numerator / denominator
        elif name == "ndbi":
            numerator, denominator = a - b, a + b
            result = numerator / denominator
        elif name == "ndmi":
            numerator, denominator = a - b, a + b
            result = numerator / denominator
        else:  # savi
            soil = 0.5
            numerator, denominator = (a - b) * (1 + soil), a + b + soil
            result = numerator / denominator
    # A sum this close to zero makes the ratio noise, not a measurement.
    combined &= np.abs(denominator) > (1e-6 if name == "savi" else DENOMINATOR_FLOOR)
    combined &= np.isfinite(result)
    # Guard the remaining sign-mixed pixels; each band is already near zero.
    if name != "savi":
        result = np.clip(result, -1.0, 1.0)
    masked = np.ma.masked_array(result, mask=~combined, dtype="float32")
    total = int(result.size)
    valid_count = int(combined.sum())
    if valid_count:
        values = result[combined]
        statistics = {
            "min": float(np.min(values)),
            "max": float(np.max(values)),
            "mean": float(np.mean(values)),
            "median": float(np.median(values)),
            "std": float(np.std(values)),
            "valid_pixels": valid_count,
            "total_pixels": total,
        }
    else:
        statistics = {
            "min": 0.0,
            "max": 0.0,
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "valid_pixels": 0,
            "total_pixels": total,
        }
    return IndexResult(
        array=masked,
        vmin=float(masked.min()) if valid_count else 0.0,
        vmax=float(masked.max()) if valid_count else 1.0,
        valid_pixels=valid_count,
        total_pixels=total,
        statistics=statistics,
    )


def colorize(name: str, result: IndexResult, size: int = 2048) -> np.ndarray:
    stops = COLORMAPS.get(name, COLORMAPS["ndvi"])
    array = result.array
    normalized = np.clip((array.filled(0.0) + 1.0) / 2.0, 0, 1)
    positions = np.array([stop[0] for stop in stops], dtype="float64")
    colors = np.array([stop[1] for stop in stops], dtype="float64")
    rgba = np.zeros((*normalized.shape, 4), dtype="uint8")
    for channel in range(3):
        rgba[..., channel] = np.interp(normalized, positions, colors[:, channel]).astype("uint8")
    rgba[..., 3] = np.where(np.ma.getmaskarray(array), 0, 255).astype("uint8")
    return rgba
