from __future__ import annotations

from datetime import UTC, datetime, timedelta

import httpx

from app.core.config import Settings
from app.domains.providers.base import (
    ProviderAdapter,
    ProviderCallError,
    ProviderCapabilities,
    ProviderInfo,
)

_LAYERS = (
    {
        "id": "modis-true-color",
        "name": "MODIS Terra · true color",
        "layer": "MODIS_Terra_CorrectedReflectance_TrueColor",
        "format": "jpg",
        "attribution": "NASA GIBS / MODIS",
    },
    {
        "id": "viirs-true-color",
        "name": "VIIRS SNPP · true color",
        "layer": "VIIRS_SNPP_CorrectedReflectance_TrueColor",
        "format": "jpg",
        "attribution": "NASA GIBS / VIIRS",
    },
)


class NasaGibsProvider(ProviderAdapter):
    provider_id = "nasa_gibs"
    provider_name = "NASA GIBS"
    kind = "visualization"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = httpx.AsyncClient(
            timeout=httpx.Timeout(settings.provider_timeout_seconds),
            headers={"User-Agent": "ORBITA/0.1 (tile visualization)"},
        )
        self._tile_layers = tuple(
            {
                **layer,
                "template": (
                    "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/"
                    f"{layer['layer']}/default/{{date}}/GoogleMapsCompatible_Level9/"
                    "{z}/{y}/{x}." + layer["format"]
                ),
            }
            for layer in _LAYERS
        )
        self.info = ProviderInfo(
            id=self.provider_id,
            name=self.provider_name,
            kind=self.kind,
            homepage_url="https://earthdata.nasa.gov/gibs",
            docs_url="https://nasa-gibs.github.io/gibs-api-docs/",
            description=(
                "NASA visualization tile service. Provides rendering layers, not "
                "original science product downloads or a unified scene catalog."
            ),
            capabilities=ProviderCapabilities(
                search=False,
                item_detail=False,
                preview=False,
                download=False,
                tiles=True,
                notes="Visualization-only provider; tile layers are not downloadable products.",
            ),
            tile_layers=self._tile_layers,
        )

    async def health_check(self) -> tuple[bool, float, dict[str, object]]:
        import time

        date = (datetime.now(UTC) - timedelta(days=1)).strftime("%Y-%m-%d")
        url = (
            "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/"
            f"MODIS_Terra_CorrectedReflectance_TrueColor/default/{date}/"
            "GoogleMapsCompatible_Level9/0/0/0.jpg"
        )
        started = time.perf_counter()
        try:
            response = await self._client.get(url)
            latency = round((time.perf_counter() - started) * 1000, 1)
            ok = response.status_code < 400 and response.headers.get("content-type", "").startswith("image/")
            return ok, latency, {"date": date, "status": response.status_code}
        except httpx.HTTPError as exc:
            latency = round((time.perf_counter() - started) * 1000, 1)
            return False, latency, {"error": exc.__class__.__name__}

    async def aclose(self) -> None:
        await self._client.aclose()


def gibs_tile_layers() -> list[dict[str, str]]:
    return [dict(layer) for layer in _LAYERS]


__all__ = ["NasaGibsProvider", "ProviderCallError", "gibs_tile_layers"]
