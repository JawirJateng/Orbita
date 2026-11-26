from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class AOICreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    geometry: dict[str, Any]


class AOIUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    geometry: dict[str, Any] | None = None


class AOIOut(BaseModel):
    id: UUID
    name: str
    geometry: dict[str, Any]
    bbox: list[float]
    area_km2: float
    created_at: datetime
    updated_at: datetime
