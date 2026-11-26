from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.domains.catalog.models import Collection, Mission, Provider, Sensor
from app.domains.identity.models import User
from app.domains.identity.service import get_or_create_role, get_user_by_email
from app.domains.providers.registry import ProviderRegistry

logger = logging.getLogger("orbita.seed")

MISSION_AGENCY = {
    "sentinel-1": "ESA / European Union (Copernicus)",
    "sentinel-2": "ESA / European Union (Copernicus)",
    "landsat": "NASA / USGS",
    "naip": "USDA",
    "copernicus-dem": "ESA",
    "openaerialmap": "Humanitarian OpenStreetMap Team",
}


async def seed_roles(session: AsyncSession) -> None:
    for name in ("user", "admin"):
        await get_or_create_role(session, name)
    await session.commit()


async def seed_catalog(session: AsyncSession, registry: ProviderRegistry) -> None:
    for adapter in registry.all():
        info = adapter.info
        provider = await session.get(Provider, info.id)
        if provider is None:
            provider = Provider(
                id=info.id,
                name=info.name,
                kind=info.kind,
                homepage_url=info.homepage_url,
                docs_url=info.docs_url,
                description=info.description,
                enabled=registry.default_enabled(info.id),
                capabilities=info.capabilities.as_dict(),
            )
            session.add(provider)
        else:
            provider.name = info.name
            provider.kind = info.kind
            provider.homepage_url = info.homepage_url
            provider.docs_url = info.docs_url
            provider.description = info.description
            provider.capabilities = info.capabilities.as_dict()
        await session.flush()

        for definition in info.collections:
            mission = await session.get(Mission, definition.mission_id)
            if mission is None:
                mission = Mission(
                    id=definition.mission_id,
                    name=definition.mission_name,
                    agency=MISSION_AGENCY.get(definition.mission_id),
                    data_family=definition.data_family,
                )
                session.add(mission)
            sensor = await session.get(Sensor, definition.sensor_id)
            if sensor is None:
                sensor = Sensor(id=definition.sensor_id, name=definition.sensor_name)
                session.add(sensor)
            await session.flush()

            collection = await session.scalar(
                select(Collection).where(
                    Collection.provider_id == info.id,
                    Collection.external_id == definition.external_id,
                )
            )
            if collection is None:
                collection = Collection(
                    provider_id=info.id,
                    external_id=definition.external_id,
                    title=definition.title,
                )
                session.add(collection)
            collection.title = definition.title
            collection.description = definition.description
            collection.mission_id = definition.mission_id
            collection.sensor_id = definition.sensor_id
            collection.platform_type = definition.platform_type
            collection.data_family = definition.data_family
            collection.gsd = definition.gsd
            collection.license = definition.license
            collection.processing_level = definition.processing_level
    await session.commit()


async def seed_admin(session: AsyncSession, settings: Settings) -> None:
    if not settings.admin_email or not settings.admin_password:
        return
    existing = await get_user_by_email(session, settings.admin_email)
    if existing is not None:
        admin_role = await get_or_create_role(session, "admin")
        if admin_role not in existing.roles:
            existing.roles.append(admin_role)
            await session.commit()
        return
    from app.core.security import hash_password, validate_password_strength

    validate_password_strength(settings.admin_password)
    admin_role = await get_or_create_role(session, "admin")
    user_role = await get_or_create_role(session, "user")
    session.add(
        User(
            email=settings.admin_email.lower().strip(),
            full_name="ORBITA Administrator",
            password_hash=hash_password(settings.admin_password),
            roles=[user_role, admin_role],
        )
    )
    await session.commit()
    logger.info("bootstrap admin account created")


async def seed_all(session: AsyncSession, registry: ProviderRegistry, settings: Settings) -> None:
    await seed_roles(session)
    await seed_catalog(session, registry)
    await seed_admin(session, settings)
