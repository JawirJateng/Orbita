from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, require_admin
from app.core.errors import AppError, NotFoundError
from app.domains.administration.audit import AuditLog, write_audit
from app.domains.administration.schemas import (
    AdminDownloadOut,
    AdminDownloadsOut,
    AdminLogsOut,
    AdminOverviewOut,
    AdminProviderUpdate,
    AdminUserOut,
    AdminUsersOut,
    AdminUserUpdate,
    AuditLogOut,
    OverviewCounts,
    StorageUsageOut,
    UsagePoint,
)
from app.domains.catalog.models import Provider
from app.domains.catalog.schemas import ProviderOut
from app.domains.downloads.models import DownloadJob
from app.domains.identity.models import User
from app.domains.identity.service import get_or_create_role
from app.domains.raster_analysis.models import AnalysisJob

router = APIRouter(
    prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)]
)
VALID_ROLES = {"user", "admin"}


def _user_out(user: User) -> AdminUserOut:
    return AdminUserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        roles=user.role_names,
        created_at=user.created_at,
    )


async def _storage_usage(session: AsyncSession, backend: str) -> StorageUsageOut:
    dl_count, dl_bytes = (
        await session.execute(
            select(
                func.count(DownloadJob.id),
                func.coalesce(func.sum(DownloadJob.file_size), 0),
            ).where(DownloadJob.status == "completed")
        )
    ).one()
    an_count, an_bytes = (
        await session.execute(
            select(
                func.count(AnalysisJob.id),
                func.coalesce(func.sum(AnalysisJob.result_size), 0),
            ).where(AnalysisJob.status == "completed")
        )
    ).one()
    return StorageUsageOut(
        backend=backend,
        stored_downloads=int(dl_count or 0),
        stored_download_bytes=int(dl_bytes or 0),
        stored_analysis=int(an_count or 0),
        stored_analysis_bytes=int(an_bytes or 0),
        total_bytes=int(dl_bytes or 0) + int(an_bytes or 0),
    )


@router.get("/overview", response_model=AdminOverviewOut)
async def overview(
    request: Request, session: Annotated[AsyncSession, Depends(get_db)]
) -> AdminOverviewOut:
    today = datetime.now(UTC) - timedelta(days=1)
    users = await session.scalar(select(func.count(User.id))) or 0
    active_users = (
        await session.scalar(select(func.count(User.id)).where(User.is_active.is_(True))) or 0
    )
    downloads = await session.scalar(select(func.count(DownloadJob.id))) or 0
    downloads_today = (
        await session.scalar(
            select(func.count(DownloadJob.id)).where(DownloadJob.created_at >= today)
        )
        or 0
    )
    analysis_jobs = await session.scalar(select(func.count(AnalysisJob.id))) or 0
    analysis_today = (
        await session.scalar(
            select(func.count(AnalysisJob.id)).where(AnalysisJob.created_at >= today)
        )
        or 0
    )
    providers = (await session.scalars(select(Provider).order_by(Provider.name))).all()
    return AdminOverviewOut(
        counts=OverviewCounts(
            users=int(users),
            active_users=int(active_users),
            downloads=int(downloads),
            downloads_today=int(downloads_today),
            analysis_jobs=int(analysis_jobs),
            analysis_today=int(analysis_today),
            providers_enabled=sum(1 for p in providers if p.enabled),
            providers_configured=len(providers),
        ),
        storage=await _storage_usage(session, request.app.state.storage.backend),
        providers=[
            {
                "id": p.id,
                "name": p.name,
                "enabled": p.enabled,
                "last_status": p.last_status,
                "last_checked_at": p.last_checked_at,
            }
            for p in providers
        ],
    )


@router.get("/users", response_model=AdminUsersOut)
async def list_users(
    session: Annotated[AsyncSession, Depends(get_db)],
    search: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> AdminUsersOut:
    stmt = select(User)
    count_stmt = select(func.count(User.id))
    if search:
        term = f"%{search.strip().lower()}%"
        condition = or_(func.lower(User.email).like(term), func.lower(User.full_name).like(term))
        stmt = stmt.where(condition)
        count_stmt = count_stmt.where(condition)
    total = await session.scalar(count_stmt) or 0
    rows = (
        await session.scalars(
            stmt.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
        )
    ).all()
    return AdminUsersOut(
        items=[_user_out(user) for user in rows], total=total, page=page, page_size=page_size
    )


@router.patch("/users/{user_id}", response_model=AdminUserOut)
async def update_user(
    user_id: uuid.UUID,
    payload: AdminUserUpdate,
    request: Request,
    admin: Annotated[User, Depends(require_admin)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> AdminUserOut:
    user = await session.get(User, user_id)
    if user is None:
        raise NotFoundError("User not found")
    if user.id == admin.id:
        if payload.is_active is False:
            raise AppError(409, "self_lockout", "You cannot deactivate your own account")
        if payload.roles is not None and "admin" not in payload.roles:
            raise AppError(409, "self_lockout", "You cannot remove your own admin role")
    if payload.roles is not None:
        invalid = set(payload.roles) - VALID_ROLES
        if invalid:
            raise AppError(422, "invalid_role", f"Unknown roles: {', '.join(sorted(invalid))}")
        user.roles = [await get_or_create_role(session, name) for name in sorted(set(payload.roles))]
    if payload.is_active is not None:
        user.is_active = payload.is_active
    await session.commit()
    await session.refresh(user)
    await write_audit(
        session,
        admin.id,
        "admin.user_updated",
        "user",
        str(user.id),
        {"roles": payload.roles, "is_active": payload.is_active},
        request,
    )
    return _user_out(user)


@router.get("/providers", response_model=list[ProviderOut])
async def list_providers(session: Annotated[AsyncSession, Depends(get_db)]) -> list[ProviderOut]:
    providers = (await session.scalars(select(Provider).order_by(Provider.name))).all()
    return [
        ProviderOut(
            id=p.id,
            name=p.name,
            kind=p.kind,
            homepage_url=p.homepage_url,
            docs_url=p.docs_url,
            description=p.description,
            enabled=p.enabled,
            capabilities=p.capabilities,
            last_status=p.last_status,
            last_checked_at=p.last_checked_at,
            collections=[],
        )
        for p in providers
    ]


@router.patch("/providers/{provider_id}", response_model=ProviderOut)
async def update_provider(
    provider_id: str,
    payload: AdminProviderUpdate,
    request: Request,
    admin: Annotated[User, Depends(require_admin)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> ProviderOut:
    provider = await session.get(Provider, provider_id)
    if provider is None:
        raise NotFoundError("Provider not found")
    provider.enabled = payload.enabled
    await session.commit()
    await write_audit(
        session,
        admin.id,
        "admin.provider_updated",
        "provider",
        provider_id,
        {"enabled": payload.enabled},
        request,
    )
    return next(p for p in await list_providers(session) if p.id == provider_id)


@router.get("/downloads", response_model=AdminDownloadsOut)
async def list_downloads(
    session: Annotated[AsyncSession, Depends(get_db)],
    status: str | None = None,
    provider_id: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> AdminDownloadsOut:
    stmt = select(DownloadJob)
    count_stmt = select(func.count(DownloadJob.id))
    if status:
        stmt = stmt.where(DownloadJob.status == status)
        count_stmt = count_stmt.where(DownloadJob.status == status)
    if provider_id:
        stmt = stmt.where(DownloadJob.provider_id == provider_id)
        count_stmt = count_stmt.where(DownloadJob.provider_id == provider_id)
    total = await session.scalar(count_stmt) or 0
    rows = (
        await session.scalars(
            stmt.order_by(DownloadJob.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    ).all()
    return AdminDownloadsOut(
        items=[
            AdminDownloadOut(
                id=job.id,
                user_id=job.user_id,
                scene_id=job.scene_id,
                provider_id=job.provider_id,
                output_type=job.output_type,
                status=job.status,
                progress=job.progress,
                file_size=job.file_size,
                error_code=job.error_code,
                created_at=job.created_at,
                completed_at=job.completed_at,
            )
            for job in rows
        ],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/storage", response_model=StorageUsageOut)
async def storage_usage(
    request: Request, session: Annotated[AsyncSession, Depends(get_db)]
) -> StorageUsageOut:
    return await _storage_usage(session, request.app.state.storage.backend)


@router.get("/usage", response_model=list[UsagePoint])
async def usage(
    session: Annotated[AsyncSession, Depends(get_db)],
    days: int = Query(default=14, ge=1, le=90),
) -> list[UsagePoint]:
    since = datetime.now(UTC) - timedelta(days=days)
    downloads = (
        await session.scalars(
            select(DownloadJob.created_at).where(DownloadJob.created_at >= since)
        )
    ).all()
    analysis = (
        await session.scalars(
            select(AnalysisJob.created_at).where(AnalysisJob.created_at >= since)
        )
    ).all()
    buckets: dict[str, dict[str, int]] = {}
    for offset in range(days):
        day = (datetime.now(UTC) - timedelta(days=days - 1 - offset)).date().isoformat()
        buckets[day] = {"downloads": 0, "analysis": 0}
    for created in downloads:
        key = created.date().isoformat()
        if key in buckets:
            buckets[key]["downloads"] += 1
    for created in analysis:
        key = created.date().isoformat()
        if key in buckets:
            buckets[key]["analysis"] += 1
    return [
        UsagePoint(day=day, downloads=counts["downloads"], analysis=counts["analysis"])
        for day, counts in buckets.items()
    ]


@router.get("/logs", response_model=AdminLogsOut)
async def logs(
    session: Annotated[AsyncSession, Depends(get_db)],
    action: str | None = None,
    actor_id: uuid.UUID | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
) -> AdminLogsOut:
    stmt = select(AuditLog)
    count_stmt = select(func.count(AuditLog.id))
    if action:
        stmt = stmt.where(AuditLog.action == action)
        count_stmt = count_stmt.where(AuditLog.action == action)
    if actor_id:
        stmt = stmt.where(AuditLog.actor_id == actor_id)
        count_stmt = count_stmt.where(AuditLog.actor_id == actor_id)
    total = await session.scalar(count_stmt) or 0
    rows = (
        await session.scalars(
            stmt.order_by(AuditLog.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    ).all()
    return AdminLogsOut(
        items=[
            AuditLogOut(
                id=row.id,
                actor_id=row.actor_id,
                action=row.action,
                target_type=row.target_type,
                target_id=row.target_id,
                detail=row.detail,
                ip_address=row.ip_address,
                created_at=row.created_at,
            )
            for row in rows
        ],
        total=total,
        page=page,
        page_size=page_size,
    )
