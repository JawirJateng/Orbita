from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class DownloadCreate(BaseModel):
    scene_id: str = Field(min_length=10, max_length=500)
    asset_key: str = Field(min_length=1, max_length=80)
    output_type: str = Field(default="original", pattern="^(original|clipped_geotiff|rendered_png)$")
    aoi_geometry: dict[str, Any] | None = None
    idempotency_key: str | None = Field(default=None, max_length=80)


class DownloadOut(BaseModel):
    id: UUID
    scene_id: str
    provider_id: str
    collection_id: str
    provider_item_id: str
    asset_key: str
    output_type: str
    output_format: str
    status: str
    progress: int
    error_code: str | None
    error_message: str | None
    file_name: str | None
    file_size: int | None
    content_type: str | None
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    expires_at: datetime | None


class DownloadEventOut(BaseModel):
    id: UUID
    status: str
    message: str | None
    created_at: datetime


class DownloadList(BaseModel):
    items: list[DownloadOut]
    total: int
    page: int
    page_size: int


class DownloadFileOut(BaseModel):
    url: str
    file_name: str
    file_size: int | None
    expires_at: datetime
