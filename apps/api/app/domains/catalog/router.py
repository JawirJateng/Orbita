from __future__ import annotations

import logging
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.core.errors import NotFoundError
from app.domains.catalog.models import (
    Collection,
    Mission,
    Provider,
    ProviderHealthCheck,
    Sensor,
)
from app.domains.catalog.schemas import (
    CollectionOut,
    HealthCheckOut,
    MissionOut,
    ProviderOut,
    PublicCatalog,
    SensorOut,
)
from app.domains.providers.registry import ProviderRegistry

logger = logging.getLogger("orbita.catalog")

public_router = APIRouter(tags=["catalog"])
router = APIRouter(tags=["catalog"], dependencies=[Depends(get_current_user)])


async def _providers(session: AsyncSession) -> list[ProviderOut]:
    providers = (await session.scalars(select(Provider).order_by(Provider.name))).all()
    return [
        ProviderOut(
            id=p.id,
            name=p.name,
            kind=p.kind,
            homepage_url=p.homepage_url,
            docs_url=p.docs_url,
            description=p.description,
            enabled=p.enabled,
            capabilities=p.capabilities,
            last_status=p.last_status,
            last_checked_at=p.last_checked_at,
            collections=[CollectionOut.from_model(c) for c in p.collections if c.enabled],
        )
        for p in providers
    ]


@public_router.get("/public/catalog", response_model=PublicCatalog)
async def public_catalog(session: Annotated[AsyncSession, Depends(get_db)]) -> PublicCatalog:
    missions = (await session.scalars(select(Mission).order_by(Mission.name))).all()
    sensors = (await session.scalars(select(Sensor).order_by(Sensor.name))).all()
    return PublicCatalog(
        providers=await _providers(session),
        missions=[MissionOut.model_validate(m) for m in missions],
        sensors=[SensorOut.model_validate(s) for s in sensors],
    )


@router.get("/providers", response_model=list[ProviderOut])
async def list_providers(session: Annotated[AsyncSession, Depends(get_db)]) -> list[ProviderOut]:
    return await _providers(session)


@router.get("/providers/{provider_id}", response_model=ProviderOut)
async def get_provider(
    provider_id: str, session: Annotated[AsyncSession, Depends(get_db)]
) -> ProviderOut:
    provider = await session.get(Provider, provider_id)
    if provider is None:
        raise NotFoundError("Provider not found")
    return next(p for p in await _providers(session) if p.id == provider_id)


@router.get("/providers/{provider_id}/health", response_model=HealthCheckOut)
async def provider_health(
    provider_id: str,
    request: Request,
    session: Annotated[AsyncSession, Depends(get_db)],
) -> HealthCheckOut:
    provider = await session.get(Provider, provider_id)
    if provider is None:
        raise NotFoundError("Provider not found")
    registry: ProviderRegistry = request.app.state.registry
    adapter = registry.get(provider_id)
    if adapter is None:
        raise NotFoundError("Provider adapter is not configured")
    ok, latency, detail = await adapter.health_check()
    status = "healthy" if ok else "unavailable"
    checked_at = datetime.now(UTC)
    session.add(
        ProviderHealthCheck(
            provider_id=provider_id,
            status=status,
            latency_ms=latency,
            detail=detail,
            checked_at=checked_at,
        )
    )
    provider.last_status = status
    provider.last_checked_at = checked_at
    await session.commit()
    return HealthCheckOut(
        provider_id=provider_id,
        status=status,
        latency_ms=latency,
        detail=detail,
        checked_at=checked_at,
    )


@router.get("/collections", response_model=list[CollectionOut])
async def list_collections(
    session: Annotated[AsyncSession, Depends(get_db)], provider_id: str | None = None
) -> list[CollectionOut]:
    stmt = select(Collection).where(Collection.enabled.is_(True)).order_by(Collection.title)
    if provider_id:
        stmt = stmt.where(Collection.provider_id == provider_id)
    collections = (await session.scalars(stmt)).all()
    return [CollectionOut.from_model(c) for c in collections]


@router.get("/missions", response_model=list[MissionOut])
async def list_missions(session: Annotated[AsyncSession, Depends(get_db)]) -> list[MissionOut]:
    missions = (await session.scalars(select(Mission).order_by(Mission.name))).all()
    return [MissionOut.model_validate(m) for m in missions]


@router.get("/sensors", response_model=list[SensorOut])
async def list_sensors(session: Annotated[AsyncSession, Depends(get_db)]) -> list[SensorOut]:
    sensors = (await session.scalars(select(Sensor).order_by(Sensor.name))).all()
    return [SensorOut.model_validate(s) for s in sensors]
