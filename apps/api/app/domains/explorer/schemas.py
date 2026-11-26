from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class AssetOut(BaseModel):
    key: str
    title: str
    media_type: str
    roles: list[str]
    href: str
    gsd: float | None = None
    bands: list[str] = Field(default_factory=list)
    scale: float | None = None
    offset: float | None = None
    nodata: float | None = None
    access: str
    download_supported: bool


class ItemCapabilitiesOut(BaseModel):
    preview: bool
    download: bool
    analysis: bool
    requires_auth_for_download: bool


class SceneOut(BaseModel):
    id: str
    provider_id: str
    provider_name: str
    provider_item_id: str
    collection_id: str
    collection_title: str | None = None
    mission_id: str | None = None
    mission_name: str | None = None
    sensor_id: str | None = None
    sensor_name: str | None = None
    platform_type: str
    platform: str | None = None
    data_family: str
    datetime: str | None = None
    geometry: dict[str, Any] | None = None
    bbox: list[float] | None = None
    gsd: float | None = None
    cloud_cover: float | None = None
    processing_level: str | None = None
    license: str | None = None
    preview_url: str | None = None
    assets: list[AssetOut] = Field(default_factory=list)
    available_indices: list[str] = Field(default_factory=list)
    item_capabilities: ItemCapabilitiesOut
    source_metadata: dict[str, Any]


class SearchRequest(BaseModel):
    bbox: list[float] | None = None
    intersects: dict[str, Any] | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None
    providers: list[str] = Field(default_factory=list)
    collections: list[str] = Field(default_factory=list)
    max_cloud_cover: float | None = Field(default=None, ge=0, le=100)
    max_gsd: float | None = Field(default=None, gt=0)
    limit: int = Field(default=20, ge=1, le=50)
    page_tokens: dict[str, str] = Field(default_factory=dict)


class ProviderStatusOut(BaseModel):
    provider_id: str
    provider_name: str
    status: str
    count: int = 0
    error: str | None = None
    next_token: str | None = None


class SearchResponse(BaseModel):
    scenes: list[SceneOut]
    total: int
    provider_statuses: list[ProviderStatusOut]
    partial: bool
    date_from: datetime
    date_to: datetime
    generated_at: datetime


class TileLayerOut(BaseModel):
    id: str
    name: str
    layer: str
    format: str
    attribution: str
    template: str
    date: str


class LayersResponse(BaseModel):
    layers: list[TileLayerOut]


class SceneAssetsResponse(BaseModel):
    scene_id: str
    assets: list[AssetOut]
    item_capabilities: ItemCapabilitiesOut
