from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import Settings, get_settings
from app.core.db import Base, make_engine, make_session_factory
from app.core.errors import register_error_handlers
from app.core.logging import configure_logging
from app.core.middleware import (
    CsrfOriginMiddleware,
    RequestContextMiddleware,
    SecurityHeadersMiddleware,
)
from app.domains.administration import router as admin_router
from app.domains.catalog import router as catalog_router
from app.domains.catalog.seed import seed_all
from app.domains.downloads import router as downloads_router
from app.domains.downloads.storage import Storage
from app.domains.explorer import router as explorer_router
from app.domains.identity import router as identity_router
from app.domains.providers.registry import ProviderRegistry
from app.domains.raster_analysis import router as analysis_router
from app.domains.workspace import router as workspace_router

logger = logging.getLogger("orbita.app")

API_PREFIX = "/api/v1"


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = make_engine(settings)
        session_factory = make_session_factory(engine)
        registry = ProviderRegistry(settings)
        storage = Storage(settings)
        app.state.engine = engine
        app.state.session_factory = session_factory
        app.state.registry = registry
        app.state.storage = storage
        await storage.ensure_bucket()
        if settings.auto_create_tables:
            async with engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
        async with session_factory() as session:
            await seed_all(session, registry, settings)
        logger.info("ORBITA API started", extra={"env": settings.app_env})
        try:
            yield
        finally:
            await registry.aclose()
            await engine.dispose()

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="Multi-source Earth observation and aerial imagery platform.",
        docs_url="/docs",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )
    app.state.settings = settings

    app.add_middleware(CsrfOriginMiddleware)
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "X-Request-ID", "Idempotency-Key"],
        expose_headers=["X-Request-ID"],
        max_age=600,
    )
    app.add_middleware(RequestContextMiddleware)

    register_error_handlers(app)

    app.include_router(identity_router.router, prefix=API_PREFIX)
    app.include_router(catalog_router.public_router, prefix=API_PREFIX)
    app.include_router(catalog_router.router, prefix=API_PREFIX)
    app.include_router(explorer_router.router, prefix=API_PREFIX)
    app.include_router(workspace_router.router, prefix=API_PREFIX)
    app.include_router(downloads_router.router, prefix=f"{API_PREFIX}/downloads")
    app.include_router(downloads_router.files_router, prefix=API_PREFIX)
    app.include_router(analysis_router.router, prefix=API_PREFIX)
    app.include_router(admin_router.router, prefix=API_PREFIX)

    @app.get("/healthz", tags=["meta"])
    async def healthz() -> dict[str, str]:
        return {"status": "ok", "service": settings.app_name, "env": settings.app_env}

    return app


app = create_app()
