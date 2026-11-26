from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class AdminUserOut(BaseModel):
    id: UUID
    email: str
    full_name: str
    is_active: bool
    roles: list[str]
    created_at: datetime


class AdminUserUpdate(BaseModel):
    is_active: bool | None = None
    roles: list[str] | None = None


class AdminUsersOut(BaseModel):
    items: list[AdminUserOut]
    total: int
    page: int
    page_size: int


class AdminProviderUpdate(BaseModel):
    enabled: bool


class AdminDownloadOut(BaseModel):
    id: UUID
    user_id: UUID
    scene_id: str
    provider_id: str
    output_type: str
    status: str
    progress: int
    file_size: int | None
    error_code: str | None
    created_at: datetime
    completed_at: datetime | None


class AdminDownloadsOut(BaseModel):
    items: list[AdminDownloadOut]
    total: int
    page: int
    page_size: int


class AuditLogOut(BaseModel):
    id: UUID
    actor_id: UUID | None
    action: str
    target_type: str | None
    target_id: str | None
    detail: dict[str, Any] | None
    ip_address: str | None
    created_at: datetime


class AdminLogsOut(BaseModel):
    items: list[AuditLogOut]
    total: int
    page: int
    page_size: int


class OverviewCounts(BaseModel):
    users: int
    active_users: int
    downloads: int
    downloads_today: int
    analysis_jobs: int
    analysis_today: int
    providers_enabled: int
    providers_configured: int


class StorageUsageOut(BaseModel):
    backend: str
    stored_downloads: int
    stored_download_bytes: int
    stored_analysis: int
    stored_analysis_bytes: int
    total_bytes: int


class UsagePoint(BaseModel):
    day: str
    downloads: int
    analysis: int


class AdminOverviewOut(BaseModel):
    counts: OverviewCounts
    storage: StorageUsageOut
    providers: list[dict[str, Any]] = Field(default_factory=list)
