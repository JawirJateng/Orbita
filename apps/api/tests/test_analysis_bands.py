from __future__ import annotations

import pytest

from app.core.errors import AppError
from app.domains.raster_analysis.service import resolve_band_assets


def _asset(key: str, band: str, href: str = "https://example.test/a.tif") -> dict:
    return {
        "key": key,
        "title": key,
        "media_type": "image/tiff",
        "roles": ["data"],
        "href": href,
        "gsd": 10,
        "bands": [band],
        "scale": 0.0001,
        "offset": -0.1,
        "nodata": 0,
        "access": "public",
        "download_supported": True,
    }


def test_resolves_nir08_alias() -> None:
    scene = {"assets": [_asset("red", "red"), _asset("nir08", "nir08")]}
    bands = resolve_band_assets(scene, "ndvi")
    assert bands["red"]["key"] == "red"
    assert bands["nir"]["key"] == "nir08"
    assert bands["nir"]["scale"] == 0.0001


def test_rejects_non_public_assets() -> None:
    asset = _asset("red", "red")
    asset["download_supported"] = False
    with pytest.raises(AppError) as exc:
        resolve_band_assets({"assets": [asset]}, "ndvi")
    assert exc.value.code == "band_unavailable"


def test_rejects_unsupported_index() -> None:
    with pytest.raises(AppError) as exc:
        resolve_band_assets({"assets": []}, "nope")
    assert exc.value.code == "unsupported_index"
