from __future__ import annotations

import asyncio
import base64
import hashlib
import hmac
import json
import shutil
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

from app.core.config import Settings


class Storage:
    """Private object storage with local-disk (development) and S3 backends."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.backend = settings.storage_backend
        self.root = Path(settings.storage_local_path).resolve()
        self._s3 = None
        self._s3_public = None
        if self.backend == "s3":
            import boto3
            from botocore.config import Config

            # MinIO and most S3-compatible endpoints need path-style bucket addressing.
            s3_config = Config(
                s3={"addressing_style": "path"}, signature_version="s3v4"
            )
            self._s3 = boto3.client(
                "s3",
                endpoint_url=settings.storage_endpoint or None,
                aws_access_key_id=settings.storage_access_key or None,
                aws_secret_access_key=settings.storage_secret_key or None,
                region_name=settings.storage_region,
                config=s3_config,
            )
            # Presigning signs the Host header, so a browser-reachable endpoint needs its own client.
            if settings.storage_public_endpoint:
                self._s3_public = boto3.client(
                    "s3",
                    endpoint_url=settings.storage_public_endpoint,
                    aws_access_key_id=settings.storage_access_key or None,
                    aws_secret_access_key=settings.storage_secret_key or None,
                    region_name=settings.storage_region,
                    config=s3_config,
                )
        else:
            self.root.mkdir(parents=True, exist_ok=True)

    async def ensure_bucket(self) -> None:
        """Create the bucket when the S3-compatible backend does not do it on first write."""
        if self.backend != "s3":
            return
        bucket = self.settings.storage_bucket

        def _ensure() -> None:
            client = self._s3
            try:
                client.head_bucket(Bucket=bucket)
            except Exception:
                try:
                    client.create_bucket(Bucket=bucket)
                except Exception:
                    client.head_bucket(Bucket=bucket)

        await asyncio.to_thread(_ensure)

    def _local_path(self, key: str) -> Path:
        candidate = (self.root / key).resolve()
        if not str(candidate).startswith(str(self.root)):
            raise ValueError("Invalid storage key")
        candidate.parent.mkdir(parents=True, exist_ok=True)
        return candidate

    async def put_file(self, key: str, source: Path, content_type: str) -> None:
        if self.backend == "s3":
            await asyncio.to_thread(
                self._s3.upload_file,
                str(source),
                self.settings.storage_bucket,
                key,
                {"ContentType": content_type},
            )
        else:
            await asyncio.to_thread(shutil.copyfile, source, self._local_path(key))

    async def put_bytes(self, key: str, data: bytes, content_type: str) -> None:
        if self.backend == "s3":
            await asyncio.to_thread(
                self._s3.put_object,
                Bucket=self.settings.storage_bucket,
                Key=key,
                Body=data,
                ContentType=content_type,
            )
        else:
            path = self._local_path(key)
            await asyncio.to_thread(path.write_bytes, data)

    async def delete(self, key: str) -> None:
        if self.backend == "s3":
            await asyncio.to_thread(
                self._s3.delete_object, Bucket=self.settings.storage_bucket, Key=key
            )
        else:
            path = self._local_path(key)
            if path.exists():
                await asyncio.to_thread(path.unlink)

    def _signing_key(self) -> bytes:
        return hashlib.sha256((self.settings.jwt_secret + ":storage").encode()).digest()

    def _token(self, key: str, user_id: str, expires: int) -> str:
        payload = json.dumps({"k": key, "u": user_id, "e": expires}, separators=(",", ":")).encode()
        signature = hmac.new(self._signing_key(), payload, hashlib.sha256).digest()
        return (
            base64.urlsafe_b64encode(payload).decode().rstrip("=")
            + "."
            + base64.urlsafe_b64encode(signature).decode().rstrip("=")
        )

    def verify_local_token(self, token: str) -> Path:
        try:
            payload_part, signature_part = token.split(".", 1)
            payload = base64.urlsafe_b64decode(payload_part + "=" * (-len(payload_part) % 4))
            signature = base64.urlsafe_b64decode(
                signature_part + "=" * (-len(signature_part) % 4)
            )
            expected = hmac.new(self._signing_key(), payload, hashlib.sha256).digest()
            if not hmac.compare_digest(signature, expected):
                raise ValueError
            data = json.loads(payload)
            if int(data["e"]) < int(time.time()):
                raise ValueError
            return self._local_path(str(data["k"]))
        except Exception as exc:
            raise ValueError("Invalid or expired download link") from exc

    async def signed_url(self, key: str, user_id: str) -> tuple[str, datetime]:
        expires_at = datetime.now(UTC) + timedelta(seconds=self.settings.signed_url_ttl_seconds)
        if self.backend == "s3":
            signer = self._s3_public or self._s3
            url = await asyncio.to_thread(
                signer.generate_presigned_url,
                "get_object",
                Params={"Bucket": self.settings.storage_bucket, "Key": key},
                ExpiresIn=self.settings.signed_url_ttl_seconds,
            )
            return str(url), expires_at
        token = self._token(key, user_id, int(expires_at.timestamp()))
        return f"{self.settings.api_url.rstrip('/')}/api/v1/files/{token}", expires_at
