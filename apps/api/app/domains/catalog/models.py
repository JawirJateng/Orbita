from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


def utcnow() -> datetime:
    return datetime.now(UTC)


class Provider(Base):
    __tablename__ = "providers"

    id: Mapped[str] = mapped_column(String(40), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    kind: Mapped[str] = mapped_column(String(30), nullable=False)
    homepage_url: Mapped[str] = mapped_column(String(300), nullable=False)
    docs_url: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    capabilities: Mapped[dict[str, Any]] = mapped_column(
        JSON().with_variant(JSONB, "postgresql"), default=dict, nullable=False
    )
    last_status: Mapped[str] = mapped_column(String(20), default="unknown", nullable=False)
    last_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    collections: Mapped[list[Collection]] = relationship(
        back_populates="provider", cascade="all, delete-orphan", lazy="selectin"
    )
    health_checks: Mapped[list[ProviderHealthCheck]] = relationship(
        back_populates="provider", cascade="all, delete-orphan"
    )


class Mission(Base):
    __tablename__ = "missions"

    id: Mapped[str] = mapped_column(String(60), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    agency: Mapped[str | None] = mapped_column(String(160))
    data_family: Mapped[str] = mapped_column(String(30), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    collections: Mapped[list[Collection]] = relationship(back_populates="mission")


class Sensor(Base):
    __tablename__ = "sensors"

    id: Mapped[str] = mapped_column(String(60), primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    collections: Mapped[list[Collection]] = relationship(back_populates="sensor")


class Collection(Base):
    __tablename__ = "collections"
    __table_args__ = (UniqueConstraint("provider_id", "external_id", name="uq_collection_provider"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    provider_id: Mapped[str] = mapped_column(
        String(40), ForeignKey("providers.id", ondelete="CASCADE"), index=True, nullable=False
    )
    external_id: Mapped[str] = mapped_column(String(160), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    mission_id: Mapped[str | None] = mapped_column(
        String(60), ForeignKey("missions.id", ondelete="SET NULL"), index=True
    )
    sensor_id: Mapped[str | None] = mapped_column(
        String(60), ForeignKey("sensors.id", ondelete="SET NULL"), index=True
    )
    platform_type: Mapped[str] = mapped_column(String(20), default="unknown", nullable=False)
    data_family: Mapped[str] = mapped_column(String(30), default="unknown", nullable=False)
    gsd: Mapped[float | None] = mapped_column(Float)
    license: Mapped[str | None] = mapped_column(String(300))
    processing_level: Mapped[str | None] = mapped_column(String(40))
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    metadata_json: Mapped[dict[str, Any] | None] = mapped_column(
        JSON().with_variant(JSONB, "postgresql")
    )

    provider: Mapped[Provider] = relationship(back_populates="collections", lazy="joined")
    mission: Mapped[Mission | None] = relationship(back_populates="collections", lazy="joined")
    sensor: Mapped[Sensor | None] = relationship(back_populates="collections", lazy="joined")


class ProviderHealthCheck(Base):
    __tablename__ = "provider_health_checks"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    provider_id: Mapped[str] = mapped_column(
        String(40), ForeignKey("providers.id", ondelete="CASCADE"), index=True, nullable=False
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    latency_ms: Mapped[float | None] = mapped_column(Float)
    detail: Mapped[dict[str, Any] | None] = mapped_column(
        JSON().with_variant(JSONB, "postgresql")
    )
    checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, index=True, nullable=False
    )

    provider: Mapped[Provider] = relationship(back_populates="health_checks")


class UsageMetric(Base):
    __tablename__ = "usage_metrics"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    metric: Mapped[str] = mapped_column(String(60), index=True, nullable=False)
    provider_id: Mapped[str | None] = mapped_column(String(40), index=True)
    user_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, index=True)
    value: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, index=True, nullable=False
    )
