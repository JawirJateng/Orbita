from __future__ import annotations

from app.core.config import Settings
from app.domains.providers.base import ProviderAdapter
from app.integrations.aerial.openaerialmap import OpenAerialMapProvider
from app.integrations.satellite.copernicus import CopernicusProvider
from app.integrations.satellite.earth_search import EarthSearchProvider
from app.integrations.satellite.nasa_gibs import NasaGibsProvider
from app.integrations.satellite.planetary_computer import PlanetaryComputerProvider


class ProviderRegistry:
    def __init__(self, settings: Settings) -> None:
        adapters: list[ProviderAdapter] = [
            EarthSearchProvider(settings),
            CopernicusProvider(settings),
            PlanetaryComputerProvider(settings),
            OpenAerialMapProvider(settings),
            NasaGibsProvider(settings),
        ]
        self._adapters = {adapter.info.id: adapter for adapter in adapters}
        self._default_enabled = set(settings.enabled_provider_ids)

    def get(self, provider_id: str) -> ProviderAdapter | None:
        return self._adapters.get(provider_id)

    def all(self) -> list[ProviderAdapter]:
        return list(self._adapters.values())

    def searchable(self) -> list[ProviderAdapter]:
        return [a for a in self._adapters.values() if a.info.capabilities.search]

    @property
    def all_ids(self) -> set[str]:
        return set(self._adapters)

    def default_enabled(self, provider_id: str) -> bool:
        return provider_id in self._default_enabled

    async def aclose(self) -> None:
        for adapter in self._adapters.values():
            await adapter.aclose()
