from __future__ import annotations

import asyncio
import sys

from app.core.config import get_settings
from app.core.db import Base, make_engine, make_session_factory
from app.domains.administration.audit import AuditLog  # noqa: F401
from app.domains.catalog.models import Collection, Mission, Provider, Sensor  # noqa: F401
from app.domains.catalog.seed import seed_all
from app.domains.downloads.models import DownloadEvent, DownloadJob  # noqa: F401
from app.domains.identity.models import RefreshToken, Role, User  # noqa: F401
from app.domains.providers.registry import ProviderRegistry
from app.domains.raster_analysis.models import AnalysisJob  # noqa: F401
from app.domains.workspace.models import SavedAOI  # noqa: F401


async def run() -> None:
    settings = get_settings()
    engine = make_engine(settings)
    registry = ProviderRegistry(settings)
    try:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        async with make_session_factory(engine)() as session:
            await seed_all(session, registry, settings)
        print("Seed complete: roles, providers, collections and admin account are in place.")
    finally:
        await registry.aclose()
        await engine.dispose()


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except Exception as exc:  # pragma: no cover - CLI guard
        print(f"Seed failed: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
