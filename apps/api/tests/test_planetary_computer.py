import asyncio
import json

import httpx
import pytest

from app.core.config import Settings
from app.domains.providers.base import SearchQuery
from app.integrations.satellite.planetary_computer import PlanetaryComputerProvider


@pytest.fixture
def provider() -> PlanetaryComputerProvider:
    return PlanetaryComputerProvider(Settings(provider_max_retries=0, provider_timeout_seconds=5))


def _feature(collection: str) -> dict:
    return {
        "type": "Feature",
        "id": f"item-{collection}",
        "collection": collection,
        "bbox": [0, 0, 1, 1],
        "geometry": {"type": "Polygon", "coordinates": [[[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]]},
        "properties": {"datetime": "2026-01-01T00:00:00Z"},
        "assets": {},
    }


def test_pc_splits_multi_collection_search(provider: PlanetaryComputerProvider) -> None:
    """Planetary Computer rejects a query spanning backends, so the adapter fans out per collection."""
    seen: list[list[str]] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        collections = json.loads(request.content)["collections"]
        seen.append(collections)
        if len(collections) > 1:
            return httpx.Response(
                400,
                json={"error": "Cross-collection searches require all collections to use the same backend."},
            )
        return httpx.Response(
            200,
            json={
                "type": "FeatureCollection",
                "features": [_feature(collections[0])],
                "links": [],
                "context": {"matched": 1},
            },
        )

    provider.client._client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url="https://planetarycomputer.microsoft.com/api/stac/v1/",
    )

    result = asyncio.run(
        provider.search(
            SearchQuery(bbox=(0, 0, 1, 1), limit=10, collections=["sentinel-2-l2a", "landsat-c2-l2"])
        )
    )

    assert all(len(collections) == 1 for collections in seen)
    assert sorted(item["provider_item_id"] for item in result.items) == [
        "item-landsat-c2-l2",
        "item-sentinel-2-l2a",
    ]
    assert result.matched == 2
