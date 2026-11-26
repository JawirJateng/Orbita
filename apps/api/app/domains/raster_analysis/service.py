from __future__ import annotations

import asyncio
import logging
import math
import tempfile
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.config import Settings
from app.core.errors import AppError, NotFoundError
from app.core.time import as_utc
from app.domains.catalog.models import Provider
from app.domains.downloads.storage import Storage
from app.domains.geospatial.validation import validate_geometry
from app.domains.identity.models import User
from app.domains.providers.normalize import decode_scene_id
from app.domains.providers.registry import ProviderRegistry
from app.domains.raster_analysis.indices import (
    INDEX_SPECS,
    NIR_ALIASES,
    colorize,
    compute_index,
)
from app.domains.raster_analysis.models import AnalysisJob
from app.domains.raster_analysis.schemas import AnalysisCreate

logger = logging.getLogger("orbita.analysis")

ACTIVE_STATUSES = {"queued", "processing", "uploading"}
TERMINAL_STATUSES = {"completed", "failed", "cancelled", "expired"}


class AnalysisCancelledError(Exception):
    pass


class AnalysisFailure(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def resolve_band_assets(scene: dict[str, Any], index_name: str) -> dict[str, dict[str, Any]]:
    if index_name not in INDEX_SPECS:
        raise AppError(422, "unsupported_index", f"Unsupported index: {index_name}")
    required = INDEX_SPECS[index_name]["bands"]
    by_band: dict[str, dict[str, Any]] = {}
    for asset in scene.get("assets", []):
        if not asset.get("download_supported") or asset.get("media_type") != "image/tiff":
            continue
        for band in asset.get("bands", []):
            by_band.setdefault(band, asset)
    resolved: dict[str, dict[str, Any]] = {}
    for band in required:
        candidates = NIR_ALIASES if band == "nir" else (band,)
        asset = next((by_band[c] for c in candidates if c in by_band), None)
        if asset is None:
            raise AppError(
                422,
                "band_unavailable",
                f"This scene does not expose a public COG for the '{band}' band",
            )
        resolved[band] = {
            "key": asset["key"],
            "href": asset["href"],
            "scale": asset.get("scale"),
            "offset": asset.get("offset"),
            "gsd": asset.get("gsd"),
            "bands": asset.get("bands", []),
        }
    return resolved


async def create_analysis_job(
    session: AsyncSession,
    user: User,
    payload: AnalysisCreate,
    registry: ProviderRegistry,
    settings: Settings,
) -> AnalysisJob:
    index_name = payload.index_name
    if not index_name:
        raise AppError(422, "index_required", "index_name is required")
    if index_name not in INDEX_SPECS:
        raise AppError(422, "unsupported_index", f"Unsupported index: {index_name}")
    provider_id, collection_id, item_id = decode_scene_id(payload.scene_id)
    provider_row = await session.get(Provider, provider_id)
    if provider_row is None or not provider_row.enabled:
        raise AppError(422, "provider_unavailable", "This provider is not available")
    adapter = registry.get(provider_id)
    if adapter is None or not adapter.info.capabilities.item_detail:
        raise AppError(422, "analysis_unsupported", "Provider does not support analysis inputs")
    try:
        scene = await asyncio.wait_for(
            adapter.get_item(item_id, collection_id),
            timeout=settings.provider_timeout_seconds + 5,
        )
    except Exception as exc:
        raise AppError(502, "provider_error", "Could not load scene metadata") from exc
    band_assets = resolve_band_assets(scene, index_name)

    aoi_geometry = None
    if payload.aoi_geometry:
        aoi_geometry = validate_geometry(payload.aoi_geometry, settings).geometry

    day_ago = datetime.now(UTC) - timedelta(days=1)
    used_today = await session.scalar(
        select(func.count(AnalysisJob.id)).where(
            AnalysisJob.user_id == user.id, AnalysisJob.created_at >= day_ago
        )
    )
    if (used_today or 0) >= settings.analysis_daily_limit:
        raise AppError(429, "quota_exceeded", "Daily analysis job limit reached")
    active = await session.scalar(
        select(func.count(AnalysisJob.id)).where(
            AnalysisJob.user_id == user.id, AnalysisJob.status.in_(ACTIVE_STATUSES)
        )
    )
    if (active or 0) >= settings.active_job_limit:
        raise AppError(429, "too_many_jobs", "Too many active jobs. Wait for one to finish.")

    job = AnalysisJob(
        user_id=user.id,
        scene_id=payload.scene_id,
        provider_id=provider_id,
        collection_id=collection_id,
        provider_item_id=item_id,
        index_name=index_name,
        band_assets=band_assets,
        params={"formula": INDEX_SPECS[index_name]["formula"], "version": "orbita-1.0"},
        aoi_geometry=aoi_geometry,
    )
    session.add(job)
    await session.commit()
    await session.refresh(job)
    return job


def _vsi(href: str) -> str:
    return f"/vsicurl/{href}" if href.startswith("https://") else href


def _raster_env() -> Any:
    import rasterio

    return rasterio.Env(
        GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
        CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif,.tiff,.jp2",
        GDAL_HTTP_TIMEOUT="60",
        GDAL_HTTP_MAX_RETRY="2",
    )


def _clipped_window(src: Any, aoi: dict[str, Any] | None) -> Any:
    import rasterio.windows
    from rasterio.warp import transform_geom

    full = rasterio.windows.Window(0, 0, src.width, src.height)
    if not aoi:
        return full
    geom_src = transform_geom("EPSG:4326", src.crs, aoi)
    from shapely.geometry import shape

    minx, miny, maxx, maxy = shape(geom_src).bounds
    window = rasterio.windows.from_bounds(minx, miny, maxx, maxy, transform=src.transform)
    col_off = max(0, int(math.floor(window.col_off)))
    row_off = max(0, int(math.floor(window.row_off)))
    width = min(src.width - col_off, int(math.ceil(window.width)))
    height = min(src.height - row_off, int(math.ceil(window.height)))
    if width <= 0 or height <= 0:
        raise AnalysisFailure("aoi_outside_scene", "AOI does not intersect the scene")
    return rasterio.windows.Window(col_off, row_off, width, height)


def process_analysis(job_id: uuid.UUID, job: AnalysisJob, settings: Settings) -> dict[str, Any]:
    import rasterio

    band_assets: dict[str, dict[str, Any]] = job.band_assets
    ref_asset = band_assets[INDEX_SPECS[job.index_name]["bands"][0]]
    with _raster_env(), rasterio.open(_vsi(ref_asset["href"])) as ref:
        window = _clipped_window(ref, job.aoi_geometry)
        width = max(1, int(round(window.width)))
        height = max(1, int(round(window.height)))
        factor = min(1.0, math.sqrt(settings.analysis_max_pixels / (width * height)))
        out_width = max(1, int(width * factor))
        out_height = max(1, int(height * factor))
        bounds = rasterio.windows.bounds(window, ref.transform)
        out_transform = rasterio.transform.from_bounds(
            bounds[0], bounds[1], bounds[2], bounds[3], out_width, out_height
        )

        arrays: dict[str, np.ndarray] = {}
        valid: dict[str, np.ndarray] = {}
        band_meta: dict[str, Any] = {}
        for band, asset in band_assets.items():
            with rasterio.open(_vsi(asset["href"])) as ds:
                if ds.crs != ref.crs:
                    raise AnalysisFailure(
                        "crs_mismatch", "Selected bands use different coordinate systems"
                    )
                band_window = rasterio.windows.from_bounds(
                    bounds[0], bounds[1], bounds[2], bounds[3], transform=ds.transform
                )
                data = ds.read(
                    1,
                    window=band_window,
                    out_shape=(out_height, out_width),
                    masked=True,
                )
                array = np.asarray(data.filled(0), dtype="float64")
                mask = np.ma.getmaskarray(data)
                scale = asset.get("scale")
                offset = asset.get("offset")
                if scale is not None:
                    array = array * float(scale)
                if offset is not None:
                    array = array + float(offset)
                arrays[band] = array
                valid[band] = (~mask) & np.isfinite(array)
                band_meta[band] = {
                    "asset_key": asset["key"],
                    "scale": scale,
                    "offset": offset,
                    "gsd": asset.get("gsd"),
                }
        result = compute_index(job.index_name, arrays, valid)
        if result.valid_pixels == 0:
            raise AnalysisFailure("no_valid_pixels", "No valid pixels remain after masking")

        profile = {
            "driver": "GTiff",
            "height": out_height,
            "width": out_width,
            "count": 1,
            "dtype": "float32",
            "crs": ref.crs,
            "transform": out_transform,
            "nodata": -9999.0,
            "compress": "deflate",
        }
        tiff_path = Path(tempfile.gettempdir()) / f"orbita-{job_id}.tif"
        png_path = Path(tempfile.gettempdir()) / f"orbita-{job_id}.png"
        with rasterio.open(tiff_path, "w", **profile) as dst:
            dst.write(result.array.filled(-9999.0).astype("float32"), 1)
        rgba = colorize(job.index_name, result)
        from PIL import Image

        image = Image.fromarray(rgba, mode="RGBA")
        if max(image.size) > 1600:
            image.thumbnail((1600, 1600))
        image.save(png_path, format="PNG", optimize=True)
        return {
            "tiff_path": tiff_path,
            "png_path": png_path,
            "statistics": result.statistics,
            "metadata": {
                "index": job.index_name,
                "label": INDEX_SPECS[job.index_name]["label"],
                "formula": INDEX_SPECS[job.index_name]["formula"],
                "bands": band_meta,
                "crs": str(ref.crs),
                "width": out_width,
                "height": out_height,
                "resolution": [abs(out_transform.a), abs(out_transform.e)],
                "bounds": list(bounds),
                "aoi_applied": job.aoi_geometry is not None,
                "software": {
                    "rasterio": rasterio.__version__,
                    "numpy": np.__version__,
                },
                "version": "orbita-1.0",
            },
        }


async def _check_cancelled(session: AsyncSession, job: AnalysisJob) -> None:
    await session.refresh(job)
    if job.status == "cancelled":
        raise AnalysisCancelledError


async def run_analysis_job(
    job_id: str | uuid.UUID,
    session_factory: async_sessionmaker[AsyncSession],
    settings: Settings,
    storage: Storage,
) -> None:
    async with session_factory() as session:
        job = await session.get(AnalysisJob, job_id)
        if job is None or job.status != "queued":
            return
        job.status = "processing"
        job.progress = 20
        job.started_at = datetime.now(UTC)
        await session.commit()
        try:
            await _check_cancelled(session, job)
            result = await asyncio.to_thread(process_analysis, job.id, job, settings)
            await _check_cancelled(session, job)
            job.progress = 80
            job.status = "uploading"
            await session.commit()
            base = f"analysis/{job.user_id}/{job.id}"
            await storage.put_file(f"{base}/result.tif", result["tiff_path"], "image/tiff")
            await storage.put_bytes(f"{base}/preview.png", result["png_path"].read_bytes(), "image/png")
            job.result_key = f"{base}/result.tif"
            job.preview_key = f"{base}/preview.png"
            job.result_size = result["tiff_path"].stat().st_size
            job.statistics = result["statistics"]
            job.metadata_json = result["metadata"]
            job.status = "completed"
            job.progress = 100
            job.completed_at = datetime.now(UTC)
            job.expires_at = datetime.now(UTC) + timedelta(days=settings.download_retention_days)
            await session.commit()
        except AnalysisCancelledError:
            job.status = "cancelled"
            job.error_code = "cancelled"
            job.error_message = "Job was cancelled"
            await session.commit()
        except AnalysisFailure as exc:
            job.status = "failed"
            job.error_code = exc.code
            job.error_message = exc.message
            await session.commit()
        except Exception:
            logger.exception("analysis job failed", extra={"job_id": str(job.id)})
            job.status = "failed"
            job.error_code = "internal_error"
            job.error_message = "Unexpected error while processing the raster"
            await session.commit()
        finally:
            for suffix in (".tif", ".png"):
                path = Path(tempfile.gettempdir()) / f"orbita-{job.id}{suffix}"
                path.unlink(missing_ok=True)


async def get_owned_analysis(
    session: AsyncSession, job_id: uuid.UUID, user: User
) -> AnalysisJob:
    job = await session.scalar(
        select(AnalysisJob).where(AnalysisJob.id == job_id, AnalysisJob.user_id == user.id)
    )
    if job is None:
        raise NotFoundError("Analysis job not found")
    return job


async def cancel_analysis(session: AsyncSession, job: AnalysisJob) -> AnalysisJob:
    if job.status in TERMINAL_STATUSES:
        raise AppError(409, "job_finished", "This job has already finished")
    job.status = "cancelled"
    job.error_code = "cancelled"
    job.error_message = "Cancelled by user"
    await session.commit()
    return job


async def analysis_result_urls(
    session: AsyncSession, job: AnalysisJob, storage: Storage
) -> tuple[str, str, datetime]:
    if job.status != "completed" or not job.result_key or not job.preview_key:
        raise AppError(409, "job_incomplete", "Analysis is not ready yet")
    now = datetime.now(UTC)
    if job.expires_at and as_utc(job.expires_at) <= now:
        job.status = "expired"
        await session.commit()
        raise AppError(410, "analysis_expired", "This analysis result has expired")
    result_url, expires_at = await storage.signed_url(job.result_key, str(job.user_id))
    preview_url, _ = await storage.signed_url(job.preview_key, str(job.user_id))
    return result_url, preview_url, expires_at
