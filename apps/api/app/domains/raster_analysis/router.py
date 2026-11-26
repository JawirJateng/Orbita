from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Query, Request
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.deps import get_current_user, get_db, get_settings
from app.core.errors import AppError
from app.domains.administration.audit import write_audit
from app.domains.identity.models import User
from app.domains.raster_analysis.indices import INDEX_SPECS
from app.domains.raster_analysis.models import AnalysisJob
from app.domains.raster_analysis.schemas import (
    AnalysisCreate,
    AnalysisList,
    AnalysisOut,
    AnalysisResultOut,
)
from app.domains.raster_analysis.service import (
    analysis_result_urls,
    cancel_analysis,
    create_analysis_job,
    get_owned_analysis,
    run_analysis_job,
)

router = APIRouter(prefix="/analysis", tags=["analysis"], dependencies=[Depends(get_current_user)])


def _out(job: AnalysisJob) -> AnalysisOut:
    return AnalysisOut(
        id=job.id,
        scene_id=job.scene_id,
        provider_id=job.provider_id,
        collection_id=job.collection_id,
        provider_item_id=job.provider_item_id,
        index_name=job.index_name,
        status=job.status,
        progress=job.progress,
        error_code=job.error_code,
        error_message=job.error_message,
        statistics=job.statistics,
        metadata=job.metadata_json,
        created_at=job.created_at,
        started_at=job.started_at,
        completed_at=job.completed_at,
        expires_at=job.expires_at,
    )


def enqueue_analysis(
    job_id: uuid.UUID, request: Request, background_tasks: BackgroundTasks
) -> None:
    settings: Settings = request.app.state.settings
    if settings.tasks_eager:
        background_tasks.add_task(
            run_analysis_job,
            job_id,
            request.app.state.session_factory,
            settings,
            request.app.state.storage,
        )
    else:
        from app.workers.celery_app import celery_app

        celery_app.send_task("orbita.analysis.run", args=[str(job_id)])


async def _start(
    payload: AnalysisCreate,
    request: Request,
    background_tasks: BackgroundTasks,
    user: User,
    session: AsyncSession,
    settings: Settings,
) -> AnalysisOut:
    job = await create_analysis_job(
        session, user, payload, request.app.state.registry, settings
    )
    await write_audit(
        session, user.id, "analysis.created", "analysis_job", str(job.id), None, request
    )
    enqueue_analysis(job.id, request, background_tasks)
    return _out(job)


@router.get("/indices")
async def list_indices() -> list[dict[str, object]]:
    return [
        {
            "name": name,
            "label": spec["label"],
            "description": spec["description"],
            "formula": spec["formula"],
            "bands": list(spec["bands"]),
        }
        for name, spec in INDEX_SPECS.items()
    ]


@router.post("/jobs", response_model=AnalysisOut, status_code=201)
async def create_job(
    payload: AnalysisCreate,
    request: Request,
    background_tasks: BackgroundTasks,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AnalysisOut:
    return await _start(payload, request, background_tasks, user, session, settings)


@router.get("/jobs", response_model=AnalysisList)
async def list_jobs(
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
    status: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> AnalysisList:
    base = select(AnalysisJob).where(AnalysisJob.user_id == user.id)
    count_stmt = select(func.count(AnalysisJob.id)).where(AnalysisJob.user_id == user.id)
    if status:
        base = base.where(AnalysisJob.status == status)
        count_stmt = count_stmt.where(AnalysisJob.status == status)
    total = await session.scalar(count_stmt) or 0
    rows = (
        await session.scalars(
            base.order_by(AnalysisJob.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    ).all()
    return AnalysisList(
        items=[_out(job) for job in rows], total=total, page=page, page_size=page_size
    )


@router.get("/jobs/{job_id}", response_model=AnalysisOut)
async def job_detail(
    job_id: uuid.UUID,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> AnalysisOut:
    return _out(await get_owned_analysis(session, job_id, user))


@router.post("/jobs/{job_id}/cancel", response_model=AnalysisOut)
async def cancel_job(
    job_id: uuid.UUID,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> AnalysisOut:
    return _out(await cancel_analysis(session, await get_owned_analysis(session, job_id, user)))


@router.get("/jobs/{job_id}/result", response_model=AnalysisResultOut)
async def job_result(
    job_id: uuid.UUID,
    request: Request,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> AnalysisResultOut:
    job = await get_owned_analysis(session, job_id, user)
    result_url, preview_url, expires_at = await analysis_result_urls(
        session, job, request.app.state.storage
    )
    return AnalysisResultOut(
        result_url=result_url,
        preview_url=preview_url,
        expires_at=expires_at,
        statistics=job.statistics,
    )


@router.post("/{index_name}", response_model=AnalysisOut, status_code=201)
async def create_index_job(
    index_name: str,
    payload: AnalysisCreate,
    request: Request,
    background_tasks: BackgroundTasks,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AnalysisOut:
    if index_name not in INDEX_SPECS:
        raise AppError(404, "unsupported_index", f"Unsupported index: {index_name}")
    payload = payload.model_copy(update={"index_name": index_name})
    return await _start(payload, request, background_tasks, user, session, settings)
