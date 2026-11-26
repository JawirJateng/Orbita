from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CollectionOut(BaseModel):
    id: UUID
    provider_id: str
    external_id: str
    title: str
    description: str | None
    mission_id: str | None
    mission_name: str | None
    sensor_id: str | None
    sensor_name: str | None
    platform_type: str
    data_family: str
    gsd: float | None
    license: str | None
    processing_level: str | None
    enabled: bool

    @classmethod
    def from_model(cls, model: Any) -> CollectionOut:
        return cls(
            id=model.id,
            provider_id=model.provider_id,
            external_id=model.external_id,
            title=model.title,
            description=model.description,
            mission_id=model.mission_id,
            mission_name=model.mission.name if model.mission else None,
            sensor_id=model.sensor_id,
            sensor_name=model.sensor.name if model.sensor else None,
            platform_type=model.platform_type,
            data_family=model.data_family,
            gsd=model.gsd,
            license=model.license,
            processing_level=model.processing_level,
            enabled=model.enabled,
        )


class ProviderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    kind: str
    homepage_url: str
    docs_url: str
    description: str
    enabled: bool
    capabilities: dict[str, Any]
    last_status: str
    last_checked_at: datetime | None
    collections: list[CollectionOut] = Field(default_factory=list)


class MissionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    agency: str | None
    data_family: str
    description: str | None


class SensorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: str | None


class PublicCatalog(BaseModel):
    providers: list[ProviderOut]
    missions: list[MissionOut]
    sensors: list[SensorOut]


class HealthCheckOut(BaseModel):
    provider_id: str
    status: str
    latency_ms: float
    detail: dict[str, Any]
    checked_at: datetime


class TileLayerOut(BaseModel):
    id: str
    name: str
    layer: str
    format: str
    attribution: str
    template: str
