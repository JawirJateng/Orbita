from __future__ import annotations

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.errors import AppError
from app.domains.downloads.models import DownloadJob
from app.domains.downloads.service import (
    _allowed_asset_url,
    _detect_extension,
    _safe_name,
    _validate_magic,
    cancel_job,
    retry_job,
)
from app.domains.identity.models import User


def test_helpers() -> None:
    assert _safe_name("../../etc/passwd", "fallback") == "etc_passwd"
    assert _detect_extension("image/tiff", "https://x/y/B04.tif") == "tif"
    assert _detect_extension("image/png", "https://x/noext") == "png"
    assert _validate_magic("image/tiff", b"II*\x00rest")
    assert _validate_magic("image/png", b"\x89PNG\r\n\x1a\n")
    assert not _validate_magic("image/png", b"not a png")
    assert _allowed_asset_url(
        "https://sentinel-cogs.s3.us-west-2.amazonaws.com/a.tif",
        frozenset({"sentinel-cogs.s3.us-west-2.amazonaws.com"}),
    )
    assert not _allowed_asset_url(
        "https://evil.example.com/a.tif",
        frozenset({"sentinel-cogs.s3.us-west-2.amazonaws.com"}),
    )


async def test_s3_signed_url_uses_public_endpoint_signer() -> None:
    """Presigning signs the Host header, so a browser-reachable endpoint needs its own client."""
    from app.core.config import Settings
    from app.domains.downloads.storage import Storage

    settings = Settings(
        JWT_SECRET="x" * 40,
        storage_backend="s3",
        storage_bucket="orbita",
        storage_endpoint="http://minio:9000",
        storage_public_endpoint="http://localhost:9000",
    )

    class FakeS3:
        def __init__(self, host: str) -> None:
            self.host = host
            self.used = False

        def generate_presigned_url(self, _op, Params, ExpiresIn):  # noqa: N803
            self.used = True
            return f"{self.host}/orbita/{Params['Key']}?X-Amz-Signature=abc"

    internal, public = FakeS3("http://minio:9000"), FakeS3("http://localhost:9000")
    storage = Storage.__new__(Storage)
    storage.settings = settings
    storage.backend = "s3"
    storage._s3 = internal
    storage._s3_public = public

    url, _ = await storage.signed_url("downloads/u/job/file.png", "user")
    assert url == "http://localhost:9000/orbita/downloads/u/job/file.png?X-Amz-Signature=abc"
    assert public.used and not internal.used


async def test_cancel_and_retry_state_transitions(
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    async with session_factory() as session:
        user = User(email="jobs@orbita-demo.com", full_name="Jobs", password_hash="unused")
        session.add(user)
        await session.commit()
        await session.refresh(user)
        job = DownloadJob(
            user_id=user.id,
            scene_id="scene",
            provider_id="earth_search",
            collection_id="sentinel-2-l2a",
            provider_item_id="item",
            asset_key="red",
            asset_href="https://sentinel-cogs.s3.us-west-2.amazonaws.com/B04.tif",
            output_type="original",
            output_format="tif",
            file_name="B04.tif",
            status="queued",
        )
        session.add(job)
        await session.commit()
        await session.refresh(job)

        job = await cancel_job(session, job)
        assert job.status == "cancelled"
        with pytest.raises(AppError):
            await cancel_job(session, job)

        job = await retry_job(session, job)
        assert job.status == "queued"
        assert job.error_code is None

        job.status = "completed"
        await session.commit()
        with pytest.raises(AppError) as exc:
            await retry_job(session, job)
        assert exc.value.code == "job_not_retryable"
