from __future__ import annotations

import asyncio
from typing import Any

from celery import Celery
from sqlalchemy import select

from app.core.config import get_settings
from app.core.db import make_engine, make_session_factory
from app.domains.downloads.models import DownloadJob
from app.domains.downloads.service import run_download_job
from app.domains.downloads.storage import Storage
from app.domains.providers.registry import ProviderRegistry
from app.domains.raster_analysis.models import AnalysisJob
from app.domains.raster_analysis.service import run_analysis_job

settings = get_settings()
celery_app = Celery("orbita", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_time_limit=1800,
)


async def _download(job_id: str) -> None:
    engine = make_engine(settings)
    try:
        await run_download_job(
            job_id,
            make_session_factory(engine),
            settings,
            ProviderRegistry(settings),
            Storage(settings),
        )
    finally:
        await engine.dispose()


async def _analysis(job_id: str) -> None:
    engine = make_engine(settings)
    try:
        await run_analysis_job(
            job_id, make_session_factory(engine), settings, Storage(settings)
        )
    finally:
        await engine.dispose()


async def _cleanup() -> dict[str, int]:
    from datetime import UTC, datetime

    engine = make_engine(settings)
    storage = Storage(settings)
    counts = {"downloads": 0, "analysis": 0}
    try:
        async with make_session_factory(engine)() as session:
            now = datetime.now(UTC)
            for model, key in ((DownloadJob, "downloads"), (AnalysisJob, "analysis")):
                rows = (
                    await session.scalars(
                        select(model).where(
                            model.status == "completed",
                            model.expires_at.is_not(None),
                            model.expires_at <= now,
                        )
                    )
                ).all()
                for row in rows:
                    storage_key = getattr(row, "storage_key", None) or getattr(
                        row, "result_key", None
                    )
                    if storage_key:
                        await storage.delete(storage_key)
                    row.status = "expired"
                    counts[key] += 1
            await session.commit()
    finally:
        await engine.dispose()
    return counts


@celery_app.task(name="orbita.downloads.run")
def run_download_task(job_id: str) -> None:
    asyncio.run(_download(job_id))


@celery_app.task(name="orbita.analysis.run")
def run_analysis_task(job_id: str) -> None:
    asyncio.run(_analysis(job_id))


@celery_app.task(name="orbita.cleanup.expired")
def cleanup_expired_task() -> dict[str, Any]:
    return asyncio.run(_cleanup())
