from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class AnalysisCreate(BaseModel):
    scene_id: str = Field(min_length=10, max_length=500)
    index_name: str | None = None
    aoi_geometry: dict[str, Any] | None = None


class AnalysisOut(BaseModel):
    id: UUID
    scene_id: str
    provider_id: str
    collection_id: str
    provider_item_id: str
    index_name: str
    status: str
    progress: int
    error_code: str | None
    error_message: str | None
    statistics: dict[str, Any] | None
    metadata: dict[str, Any] | None = None
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    expires_at: datetime | None


class AnalysisList(BaseModel):
    items: list[AnalysisOut]
    total: int
    page: int
    page_size: int


class AnalysisResultOut(BaseModel):
    result_url: str
    preview_url: str
    expires_at: datetime
    statistics: dict[str, Any] | None
