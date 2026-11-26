from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Query, Request, Response
from fastapi.responses import FileResponse
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.deps import get_current_user, get_db, get_settings
from app.core.errors import AppError
from app.domains.administration.audit import write_audit
from app.domains.downloads.models import DownloadEvent, DownloadJob
from app.domains.downloads.schemas import (
    DownloadCreate,
    DownloadEventOut,
    DownloadFileOut,
    DownloadList,
    DownloadOut,
)
from app.domains.downloads.service import (
    cancel_job,
    create_download_job,
    delete_job,
    get_download_url,
    get_owned_job,
    retry_job,
    run_download_job,
)
from app.domains.identity.models import User

router = APIRouter(tags=["downloads"], dependencies=[Depends(get_current_user)])
files_router = APIRouter(tags=["files"])


def _out(job: DownloadJob) -> DownloadOut:
    return DownloadOut(
        id=job.id,
        scene_id=job.scene_id,
        provider_id=job.provider_id,
        collection_id=job.collection_id,
        provider_item_id=job.provider_item_id,
        asset_key=job.asset_key,
        output_type=job.output_type,
        output_format=job.output_format,
        status=job.status,
        progress=job.progress,
        error_code=job.error_code,
        error_message=job.error_message,
        file_name=job.file_name,
        file_size=job.file_size,
        content_type=job.content_type,
        created_at=job.created_at,
        started_at=job.started_at,
        completed_at=job.completed_at,
        expires_at=job.expires_at,
    )


def enqueue_download(
    job_id: uuid.UUID, request: Request, background_tasks: BackgroundTasks
) -> None:
    settings: Settings = request.app.state.settings
    if settings.tasks_eager:
        background_tasks.add_task(
            run_download_job,
            job_id,
            request.app.state.session_factory,
            settings,
            request.app.state.registry,
            request.app.state.storage,
        )
    else:
        from app.workers.celery_app import celery_app

        celery_app.send_task("orbita.downloads.run", args=[str(job_id)])


@router.post("", response_model=DownloadOut, status_code=201)
async def create_download(
    payload: DownloadCreate,
    request: Request,
    background_tasks: BackgroundTasks,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> DownloadOut:
    job = await create_download_job(
        session, user, payload, request.app.state.registry, settings
    )
    await write_audit(
        session, user.id, "download.created", "download_job", str(job.id), None, request
    )
    if job.status == "queued":
        enqueue_download(job.id, request, background_tasks)
    return _out(job)


@router.get("", response_model=DownloadList)
async def list_downloads(
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
    status: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> DownloadList:
    base = select(DownloadJob).where(DownloadJob.user_id == user.id)
    count_stmt = select(func.count(DownloadJob.id)).where(DownloadJob.user_id == user.id)
    if status:
        base = base.where(DownloadJob.status == status)
        count_stmt = count_stmt.where(DownloadJob.status == status)
    total = await session.scalar(count_stmt) or 0
    rows = (
        await session.scalars(
            base.order_by(DownloadJob.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    ).all()
    return DownloadList(items=[_out(job) for job in rows], total=total, page=page, page_size=page_size)


@router.get("/{download_id}", response_model=DownloadOut)
async def download_detail(
    download_id: uuid.UUID,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> DownloadOut:
    return _out(await get_owned_job(session, download_id, user))


@router.get("/{download_id}/events", response_model=list[DownloadEventOut])
async def download_events(
    download_id: uuid.UUID,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> list[DownloadEventOut]:
    job = await get_owned_job(session, download_id, user)
    events = (
        await session.scalars(
            select(DownloadEvent)
            .where(DownloadEvent.job_id == job.id)
            .order_by(DownloadEvent.created_at)
        )
    ).all()
    return [
        DownloadEventOut(
            id=event.id,
            status=event.status,
            message=event.message,
            created_at=event.created_at,
        )
        for event in events
    ]


@router.post("/{download_id}/cancel", response_model=DownloadOut)
async def cancel_download(
    download_id: uuid.UUID,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> DownloadOut:
    job = await get_owned_job(session, download_id, user)
    return _out(await cancel_job(session, job))


@router.post("/{download_id}/retry", response_model=DownloadOut)
async def retry_download(
    download_id: uuid.UUID,
    request: Request,
    background_tasks: BackgroundTasks,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> DownloadOut:
    job = await get_owned_job(session, download_id, user)
    job = await retry_job(session, job)
    enqueue_download(job.id, request, background_tasks)
    return _out(job)


@router.get("/{download_id}/file", response_model=DownloadFileOut)
async def download_file(
    download_id: uuid.UUID,
    request: Request,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> DownloadFileOut:
    job = await get_owned_job(session, download_id, user)
    url, file_name, file_size, expires_at = await get_download_url(
        session, job, request.app.state.storage
    )
    return DownloadFileOut(url=url, file_name=file_name, file_size=file_size, expires_at=expires_at)


@router.delete("/{download_id}", status_code=204)
async def remove_download(
    download_id: uuid.UUID,
    request: Request,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> Response:
    job = await get_owned_job(session, download_id, user)
    await delete_job(session, job, request.app.state.storage)
    await write_audit(
        session, user.id, "download.deleted", "download_job", str(download_id), None, request
    )
    return Response(status_code=204)


@files_router.get("/files/{token}")
async def local_file(request: Request, token: str) -> FileResponse:
    try:
        path = request.app.state.storage.verify_local_token(token)
    except ValueError as exc:
        raise AppError(404, "file_not_found", "This download link is invalid or expired") from exc
    if not path.exists():
        raise AppError(404, "file_not_found", "File is no longer available")
    return FileResponse(path, filename=path.name)
