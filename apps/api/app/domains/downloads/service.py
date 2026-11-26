from __future__ import annotations

import asyncio
import logging
import re
import shutil
import tempfile
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import httpx
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.config import Settings
from app.core.errors import AppError, NotFoundError
from app.core.time import as_utc
from app.domains.administration.audit import write_audit
from app.domains.catalog.models import Provider
from app.domains.downloads.models import DownloadEvent, DownloadJob
from app.domains.downloads.schemas import DownloadCreate
from app.domains.downloads.storage import Storage
from app.domains.geospatial.validation import validate_geometry
from app.domains.identity.models import User
from app.domains.providers.normalize import decode_scene_id
from app.domains.providers.registry import ProviderRegistry

logger = logging.getLogger("orbita.downloads")

ACTIVE_STATUSES = {"queued", "downloading", "processing", "uploading"}
TERMINAL_STATUSES = {"completed", "failed", "cancelled", "expired"}
ALLOWED_CONTENT_TYPES = {
    "image/tiff": "tif",
    "image/jp2": "jp2",
    "image/png": "png",
    "image/jpeg": "jpg",
    "application/zip": "zip",
    "application/gzip": "gz",
    "application/octet-stream": "bin",
}


class JobCancelledError(Exception):
    pass


class DownloadFailure(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def _safe_name(value: str, fallback: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("._-")
    return (cleaned or fallback)[:120]


def _detect_extension(content_type: str, href: str) -> str:
    parsed = Path(urlparse(href).path)
    suffix = parsed.suffix.lower().lstrip(".")
    if suffix in {"tif", "tiff", "jp2", "png", "jpg", "jpeg", "zip", "gz"}:
        return "jpg" if suffix == "jpeg" else suffix
    return ALLOWED_CONTENT_TYPES.get(content_type.split(";")[0].strip().lower(), "bin")


def _validate_magic(content_type: str, head: bytes) -> bool:
    media = content_type.split(";")[0].strip().lower()
    if media == "image/png":
        return head.startswith(b"\x89PNG")
    if media == "image/jpeg":
        return head.startswith(b"\xff\xd8\xff")
    if media == "image/tiff":
        return head.startswith(b"II*\x00") or head.startswith(b"MM\x00*")
    if media == "image/jp2":
        return head[4:12] == b"jP  \r\n\x87\n" or head[:4] == b"\x00\x00\x00\x0c"
    if media == "application/zip":
        return head.startswith(b"PK\x03\x04")
    if media == "application/gzip":
        return head.startswith(b"\x1f\x8b")
    return True


async def _event(
    session: AsyncSession, job_id: uuid.UUID, status: str, message: str | None = None
) -> None:
    session.add(DownloadEvent(job_id=job_id, status=status, message=message))
    await session.commit()


async def create_download_job(
    session: AsyncSession,
    user: User,
    payload: DownloadCreate,
    registry: ProviderRegistry,
    settings: Settings,
) -> DownloadJob:
    if payload.idempotency_key:
        existing = await session.scalar(
            select(DownloadJob).where(
                DownloadJob.user_id == user.id,
                DownloadJob.idempotency_key == payload.idempotency_key,
            )
        )
        if existing is not None:
            return existing

    provider_id, collection_id, item_id = decode_scene_id(payload.scene_id)
    provider_row = await session.get(Provider, provider_id)
    if provider_row is None or not provider_row.enabled:
        raise AppError(422, "provider_unavailable", "This provider is not available")
    adapter = registry.get(provider_id)
    if adapter is None or not adapter.info.capabilities.download:
        raise AppError(
            422, "download_unsupported", "This provider does not expose downloadable assets"
        )

    try:
        scene = await asyncio.wait_for(
            adapter.get_item(item_id, collection_id),
            timeout=settings.provider_timeout_seconds + 5,
        )
    except Exception as exc:
        raise AppError(502, "provider_error", "Could not verify this asset with the provider") from exc
    asset = next((a for a in scene.get("assets", []) if a.get("key") == payload.asset_key), None)
    if asset is None:
        raise AppError(422, "asset_not_found", "Asset was not found on this scene")
    if not asset.get("download_supported"):
        raise AppError(
            422,
            "download_unavailable",
            "This asset is not publicly downloadable. It may require provider credentials.",
        )
    if payload.output_type in {"clipped_geotiff", "rendered_png"}:
        if asset.get("media_type") not in {"image/tiff", "image/jp2"}:
            raise AppError(422, "unsupported_format", "Raster processing requires a TIFF or JP2 asset")
        if payload.output_type == "clipped_geotiff" and not payload.aoi_geometry:
            raise AppError(422, "aoi_required", "AOI geometry is required for a clipped GeoTIFF")

    aoi_geometry = None
    if payload.aoi_geometry:
        validated = validate_geometry(payload.aoi_geometry, settings)
        aoi_geometry = validated.geometry

    day_ago = datetime.now(UTC) - timedelta(days=1)
    used_today = await session.scalar(
        select(func.count(DownloadJob.id)).where(
            DownloadJob.user_id == user.id, DownloadJob.created_at >= day_ago
        )
    )
    if (used_today or 0) >= settings.download_daily_limit:
        raise AppError(429, "quota_exceeded", "Daily download job limit reached")
    active = await session.scalar(
        select(func.count(DownloadJob.id)).where(
            DownloadJob.user_id == user.id, DownloadJob.status.in_(ACTIVE_STATUSES)
        )
    )
    if (active or 0) >= settings.active_job_limit:
        raise AppError(429, "too_many_jobs", "Too many active jobs. Wait for one to finish.")

    output_format = {
        "original": _detect_extension(asset.get("media_type", ""), asset["href"]),
        "clipped_geotiff": "tif",
        "rendered_png": "png",
    }[payload.output_type]
    stem = _safe_name(Path(urlparse(asset["href"]).path).stem or asset["key"], "orbita_asset")
    if payload.output_type == "original":
        suffix = _detect_extension(asset.get("media_type", ""), asset["href"])
        file_name = f"{stem}.{suffix}"
    elif payload.output_type == "clipped_geotiff":
        file_name = f"{stem}_aoi_clip.tif"
    else:
        file_name = f"{stem}_preview.png"

    job = DownloadJob(
        user_id=user.id,
        scene_id=payload.scene_id,
        provider_id=provider_id,
        collection_id=collection_id,
        provider_item_id=item_id,
        asset_key=payload.asset_key,
        asset_href=asset["href"],
        output_type=payload.output_type,
        output_format=output_format,
        aoi_geometry=aoi_geometry,
        file_name=file_name,
        idempotency_key=payload.idempotency_key,
    )
    session.add(job)
    await session.commit()
    await session.refresh(job)
    await _event(session, job.id, "queued", "Job validated and queued")
    return job


def _allowed_asset_url(href: str, allowed_hosts: frozenset[str]) -> bool:
    if not href.startswith("https://"):
        return False
    host = (urlparse(href).hostname or "").lower()
    return host in allowed_hosts


async def _fetch_asset(
    job: DownloadJob,
    allowed_hosts: frozenset[str],
    destination: Path,
    max_bytes: int,
) -> str:
    if not _allowed_asset_url(job.asset_href, allowed_hosts):
        raise DownloadFailure("invalid_asset_url", "Asset host is not allowlisted")
    timeout = httpx.Timeout(60.0, connect=15.0)
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as client:
        try:
            async with client.stream("GET", job.asset_href) as response:
                if 300 <= response.status_code < 400:
                    raise DownloadFailure("invalid_asset_url", "Provider returned an unexpected redirect")
                if response.status_code >= 400:
                    raise DownloadFailure(
                        "provider_error", f"Provider returned HTTP {response.status_code}"
                    )
                content_type = response.headers.get("content-type", "application/octet-stream")
                content_type = content_type.split(";")[0].strip().lower()
                if content_type not in ALLOWED_CONTENT_TYPES:
                    raise DownloadFailure("invalid_file_type", "Asset content type is not allowed")
                declared = response.headers.get("content-length")
                if declared and int(declared) > max_bytes:
                    raise DownloadFailure("content_too_large", "Asset exceeds the size limit")
                written = 0
                head = b""
                with destination.open("wb") as handle:
                    async for chunk in response.aiter_bytes(65536):
                        if not chunk:
                            continue
                        if not head:
                            head = chunk[:16]
                        written += len(chunk)
                        if written > max_bytes:
                            raise DownloadFailure("content_too_large", "Asset exceeds the size limit")
                        handle.write(chunk)
                if written == 0:
                    raise DownloadFailure("provider_error", "Provider returned an empty file")
                if not _validate_magic(content_type, head):
                    raise DownloadFailure("invalid_file_type", "File signature does not match content type")
                return content_type
        except httpx.HTTPError as exc:
            raise DownloadFailure(
                "provider_error", f"Asset download failed ({exc.__class__.__name__})"
            ) from exc


def _raster_env() -> Any:
    import rasterio

    return rasterio.Env(
        GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
        CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif,.tiff,.jp2",
        GDAL_HTTP_TIMEOUT="60",
        GDAL_HTTP_MAX_RETRY="2",
    )


def process_clip(href: str, aoi: dict[str, Any], out_path: Path, max_pixels: int) -> None:
    import rasterio
    from rasterio.mask import mask
    from rasterio.warp import transform_geom

    with _raster_env(), rasterio.open(f"/vsicurl/{href}") as src:
        geom_src = transform_geom("EPSG:4326", src.crs, aoi)
        window = rasterio.windows.from_bounds(*_bounds(geom_src), transform=src.transform)
        if window.width * window.height > max_pixels:
            raise DownloadFailure(
                "aoi_too_large",
                "AOI needs too many native-resolution pixels. Use a smaller AOI or the PNG preview.",
            )
        data, transform = mask(src, [geom_src], crop=True, all_touched=True, filled=True)
        profile = src.profile.copy()
        profile.update(
            driver="GTiff",
            height=data.shape[1],
            width=data.shape[2],
            transform=transform,
            count=data.shape[0],
            compress="deflate",
            tiled=True,
            blockxsize=256,
            blockysize=256,
        )
        with rasterio.open(out_path, "w", **profile) as dst:
            dst.write(data)


def _bounds(geom: dict[str, Any]) -> tuple[float, float, float, float]:
    from shapely.geometry import shape

    return shape(geom).bounds


def render_png(href: str, out_path: Path, max_dim: int = 2048) -> None:
    import numpy as np
    import rasterio
    from PIL import Image

    with _raster_env(), rasterio.open(f"/vsicurl/{href}") as src:
        factor = min(1.0, max_dim / max(src.width, src.height))
        out_shape = (max(1, int(src.height * factor)), max(1, int(src.width * factor)))
        data = src.read(out_shape=(src.count, *out_shape), masked=True)
        array = np.asarray(data.filled(0), dtype="float32")
        mask_array = np.ma.getmaskarray(data)
        bands = 3 if src.count >= 3 else 1
        channels: list[np.ndarray] = []
        for index in range(bands):
            band = array[index]
            valid = (~mask_array[index]) & np.isfinite(band)
            if not valid.any():
                raise DownloadFailure("processing_failed", "Raster has no valid pixels")
            low, high = np.percentile(band[valid], [2, 98])
            if high <= low:
                high = low + 1
            scaled = np.clip((band - low) / (high - low), 0, 1) * 255
            scaled[~valid] = 0
            channels.append(scaled.astype("uint8"))
        rgb = np.stack(channels, axis=-1)
        if bands == 1:
            rgb = rgb[..., 0]
        Image.fromarray(rgb).save(out_path, format="PNG", optimize=True)


async def _check_cancelled(session: AsyncSession, job: DownloadJob) -> None:
    await session.refresh(job)
    if job.status == "cancelled":
        raise JobCancelledError


async def run_download_job(
    job_id: str | uuid.UUID,
    session_factory: async_sessionmaker[AsyncSession],
    settings: Settings,
    registry: ProviderRegistry,
    storage: Storage,
) -> None:
    async with session_factory() as session:
        job = await session.get(DownloadJob, job_id)
        if job is None or job.status != "queued":
            return
        adapter = registry.get(job.provider_id)
        if adapter is None:
            job.status = "failed"
            job.error_code = "provider_unavailable"
            job.error_message = "Provider is no longer configured"
            await session.commit()
            return
        job.status = "downloading"
        job.progress = 5
        job.started_at = datetime.now(UTC)
        await session.commit()
        await _event(session, job.id, "downloading", "Fetching asset")

        tmpdir = Path(tempfile.mkdtemp(prefix="orbita-dl-"))
        try:
            await _check_cancelled(session, job)
            content_type = "application/octet-stream"
            file_name = job.file_name or f"asset.{job.output_format}"
            if job.output_type == "original":
                tmp_file = tmpdir / file_name
                content_type = await _fetch_asset(
                    job, adapter.allowed_download_hosts, tmp_file, settings.download_max_bytes
                )
                job.progress = 70
                await session.commit()
            else:
                job.status = "processing"
                job.progress = 40
                await session.commit()
                await _event(session, job.id, "processing", f"Processing {job.output_type}")
                if job.output_type == "clipped_geotiff":
                    tmp_file = tmpdir / (job.file_name or "clip.tif")
                    await asyncio.to_thread(
                        process_clip,
                        job.asset_href,
                        job.aoi_geometry or {},
                        tmp_file,
                        settings.max_clip_pixels,
                    )
                    content_type = "image/tiff"
                else:
                    tmp_file = tmpdir / (job.file_name or "preview.png")
                    await asyncio.to_thread(render_png, job.asset_href, tmp_file)
                    content_type = "image/png"
                job.progress = 70
                await session.commit()

            await _check_cancelled(session, job)
            job.status = "uploading"
            job.progress = 85
            await session.commit()
            await _event(session, job.id, "uploading", "Storing result")
            key = f"downloads/{job.user_id}/{job.id}/{file_name}"
            await storage.put_file(key, tmp_file, content_type)
            size = tmp_file.stat().st_size
            job.storage_key = key
            job.file_name = file_name
            job.file_size = size
            job.content_type = content_type
            job.status = "completed"
            job.progress = 100
            job.completed_at = datetime.now(UTC)
            job.expires_at = datetime.now(UTC) + timedelta(days=settings.download_retention_days)
            await session.commit()
            await _event(session, job.id, "completed", "Download is ready")
        except JobCancelledError:
            job.status = "cancelled"
            job.progress = 0
            job.error_code = "cancelled"
            job.error_message = "Job was cancelled"
            await session.commit()
            await _event(session, job.id, "cancelled", "Job was cancelled")
        except DownloadFailure as exc:
            job.status = "failed"
            job.error_code = exc.code
            job.error_message = exc.message
            await session.commit()
            await _event(session, job.id, "failed", exc.message)
        except Exception:
            logger.exception("download job failed", extra={"job_id": str(job.id)})
            job.status = "failed"
            job.error_code = "internal_error"
            job.error_message = "Unexpected error while processing the download"
            await session.commit()
            await _event(session, job.id, "failed", job.error_message)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)


async def cancel_job(session: AsyncSession, job: DownloadJob) -> DownloadJob:
    if job.status in TERMINAL_STATUSES:
        raise AppError(409, "job_finished", "This job has already finished")
    job.status = "cancelled"
    job.error_code = "cancelled"
    job.error_message = "Cancelled by user"
    await session.commit()
    await _event(session, job.id, "cancelled", "Cancelled by user")
    return job


async def retry_job(session: AsyncSession, job: DownloadJob) -> DownloadJob:
    if job.status not in {"failed", "cancelled", "expired"}:
        raise AppError(409, "job_not_retryable", "Only failed, cancelled or expired jobs can retry")
    job.status = "queued"
    job.progress = 0
    job.error_code = None
    job.error_message = None
    job.started_at = None
    job.completed_at = None
    job.expires_at = None
    job.storage_key = None
    job.file_size = None
    await session.commit()
    await _event(session, job.id, "queued", "Retry requested")
    return job


async def delete_job(session: AsyncSession, job: DownloadJob, storage: Storage) -> None:
    if job.status in ACTIVE_STATUSES:
        raise AppError(409, "job_active", "Cancel the job before deleting it")
    if job.storage_key:
        try:
            await storage.delete(job.storage_key)
        except Exception:
            logger.warning("failed to remove stored object", extra={"job_id": str(job.id)})
    await session.delete(job)
    await session.commit()


async def get_owned_job(
    session: AsyncSession, job_id: uuid.UUID, user: User
) -> DownloadJob:
    job = await session.scalar(
        select(DownloadJob).where(DownloadJob.id == job_id, DownloadJob.user_id == user.id)
    )
    if job is None:
        raise NotFoundError("Download job not found")
    return job


async def get_download_url(
    session: AsyncSession, job: DownloadJob, storage: Storage
) -> tuple[str, str, int | None, datetime]:
    if job.status != "completed" or not job.storage_key:
        raise AppError(409, "job_incomplete", "Download is not ready yet")
    now = datetime.now(UTC)
    if job.expires_at and as_utc(job.expires_at) <= now:
        job.status = "expired"
        await session.commit()
        raise AppError(410, "download_expired", "This download has expired")
    url, expires_at = await storage.signed_url(job.storage_key, str(job.user_id))
    return url, job.file_name or "download", job.file_size, expires_at


async def record_delete_audit(
    session: AsyncSession, user: User, job_id: uuid.UUID, request: Any = None
) -> None:
    await write_audit(session, user.id, "download.deleted", "download_job", str(job_id), None, request)
