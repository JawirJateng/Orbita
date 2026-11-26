from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.config import Settings
from app.domains.catalog.models import Provider
from app.domains.explorer.schemas import SearchRequest
from app.domains.explorer.service import execute_search
from app.domains.providers.base import (
    ProviderCallError,
    ProviderCapabilities,
    ProviderCollectionDef,
    ProviderInfo,
    ProviderSearchResult,
)
from app.domains.providers.normalize import normalize_scene

COLLECTION = ProviderCollectionDef(
    external_id="sentinel-2-l2a",
    title="Sentinel-2 Level-2A",
    mission_id="sentinel-2",
    mission_name="Sentinel-2",
    sensor_id="msi",
    sensor_name="MSI",
    platform_type="satellite",
    data_family="optical",
    gsd=10,
)

FEATURE = {
    "id": "ITEM_1",
    "collection": "sentinel-2-l2a",
    "bbox": [9.0, 44.0, 11.0, 46.0],
    "geometry": None,
    "properties": {"datetime": "2024-05-01T10:00:00Z"},
    "assets": {},
}


def _info(provider_id: str, name: str) -> ProviderInfo:
    return ProviderInfo(
        id=provider_id,
        name=name,
        kind="catalog",
        homepage_url="https://example.test",
        docs_url="https://example.test",
        description="test",
        capabilities=ProviderCapabilities(search=True, item_detail=True),
        collections=(COLLECTION,),
    )


@dataclass
class FakeAdapter:
    info: ProviderInfo
    fails: bool = False
    supports_cloud_filter: bool = True

    async def search(self, query):  # noqa: ANN001
        if self.fails:
            raise ProviderCallError("upstream exploded")
        scene = normalize_scene(FEATURE, self.info, COLLECTION, frozenset())
        return ProviderSearchResult(items=[scene, scene])


class FakeRegistry:
    def __init__(self, adapters: list[FakeAdapter]) -> None:
        self._adapters = {adapter.info.id: adapter for adapter in adapters}

    def get(self, provider_id: str):
        return self._adapters.get(provider_id)

    @property
    def all_ids(self) -> set[str]:
        return set(self._adapters)

    def searchable(self) -> list[FakeAdapter]:
        return list(self._adapters.values())


async def test_search_isolates_partial_failure_and_dedupes(
    session_factory: async_sessionmaker[AsyncSession], settings: Settings
) -> None:
    async with session_factory() as session:
        for provider_id in ("alpha", "beta"):
            session.add(
                Provider(
                    id=provider_id,
                    name=provider_id,
                    kind="catalog",
                    homepage_url="https://example.test",
                    docs_url="https://example.test",
                    description="test",
                    enabled=True,
                    capabilities={},
                )
            )
        await session.commit()

        registry = FakeRegistry(
            [FakeAdapter(_info("alpha", "Alpha")), FakeAdapter(_info("beta", "Beta"), fails=True)]
        )
        response = await execute_search(
            session, registry, SearchRequest(bbox=[9, 44, 11, 46], limit=10), settings
        )

    assert response.total == 1
    assert len(response.scenes) == 1
    assert response.partial is True
    statuses = {status.provider_id: status for status in response.provider_statuses}
    assert statuses["alpha"].status == "ok"
    assert statuses["alpha"].count == 1
    assert statuses["beta"].status == "error"
