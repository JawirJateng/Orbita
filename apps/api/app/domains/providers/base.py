from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ProviderCapabilities:
    search: bool = False
    item_detail: bool = False
    preview: bool = False
    download: bool = False
    tiles: bool = False
    requires_auth_for_download: bool = False
    notes: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "search": self.search,
            "item_detail": self.item_detail,
            "preview": self.preview,
            "download": self.download,
            "tiles": self.tiles,
            "requires_auth_for_download": self.requires_auth_for_download,
            "notes": self.notes,
        }


@dataclass(frozen=True)
class ProviderCollectionDef:
    external_id: str
    title: str
    mission_id: str
    mission_name: str
    sensor_id: str
    sensor_name: str
    platform_type: str
    data_family: str
    gsd: float | None = None
    license: str | None = None
    processing_level: str | None = None
    description: str | None = None


@dataclass(frozen=True)
class ProviderInfo:
    id: str
    name: str
    kind: str
    homepage_url: str
    docs_url: str
    description: str
    capabilities: ProviderCapabilities
    collections: tuple[ProviderCollectionDef, ...] = ()
    tile_layers: tuple[dict[str, str], ...] = ()
    enabled_by_default: bool = True


@dataclass
class SearchQuery:
    bbox: tuple[float, float, float, float] | None = None
    intersects: dict[str, Any] | None = None
    datetime_range: str | None = None
    collections: list[str] = field(default_factory=list)
    max_cloud_cover: float | None = None
    max_gsd: float | None = None
    limit: int = 20
    page_token: str | None = None


@dataclass
class ProviderSearchResult:
    items: list[dict[str, Any]]
    next_token: str | None = None
    matched: int | None = None


class ProviderCallError(Exception):
    def __init__(self, message: str, *, retriable: bool = True) -> None:
        super().__init__(message)
        self.message = message
        self.retriable = retriable


class ProviderAdapter:
    info: ProviderInfo
    allowed_download_hosts: frozenset[str] = frozenset()
    supports_cloud_filter: bool = True

    async def search(self, query: SearchQuery) -> ProviderSearchResult:
        raise ProviderCallError("Search is not supported by this provider", retriable=False)

    async def get_item(self, item_id: str, collection_id: str | None) -> dict[str, Any]:
        raise ProviderCallError("Item detail is not supported by this provider", retriable=False)

    async def health_check(self) -> tuple[bool, float, dict[str, Any]]:
        raise ProviderCallError("Health check is not implemented", retriable=False)

    async def aclose(self) -> None:
        return None
