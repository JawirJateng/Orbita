from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.deps import get_current_user, get_db, get_settings
from app.core.errors import NotFoundError
from app.domains.administration.audit import write_audit
from app.domains.geospatial.validation import validate_geometry
from app.domains.identity.models import User
from app.domains.workspace.models import SavedAOI
from app.domains.workspace.schemas import AOICreate, AOIOut, AOIUpdate

router = APIRouter(prefix="/aois", tags=["workspace"])


def _out(aoi: SavedAOI) -> AOIOut:
    return AOIOut(
        id=aoi.id,
        name=aoi.name,
        geometry=aoi.geometry,
        bbox=aoi.bbox,
        area_km2=aoi.area_km2,
        created_at=aoi.created_at,
        updated_at=aoi.updated_at,
    )


async def _get_owned(session: AsyncSession, aoi_id: UUID, user_id: UUID) -> SavedAOI:
    aoi = await session.scalar(
        select(SavedAOI).where(SavedAOI.id == aoi_id, SavedAOI.user_id == user_id)
    )
    if aoi is None:
        raise NotFoundError("AOI not found")
    return aoi


@router.get("", response_model=list[AOIOut])
async def list_aois(
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> list[AOIOut]:
    rows = (
        await session.scalars(
            select(SavedAOI)
            .where(SavedAOI.user_id == user.id)
            .order_by(SavedAOI.created_at.desc())
        )
    ).all()
    return [_out(aoi) for aoi in rows]


@router.post("", response_model=AOIOut, status_code=201)
async def create_aoi(
    payload: AOICreate,
    request: Request,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AOIOut:
    validated = validate_geometry(payload.geometry, settings)
    aoi = SavedAOI(
        user_id=user.id,
        name=payload.name.strip(),
        geometry=validated.geometry,
        bbox=list(validated.bbox),
        area_km2=validated.area_km2,
    )
    session.add(aoi)
    await session.commit()
    await session.refresh(aoi)
    await write_audit(
        session, user.id, "aoi.created", "saved_aoi", str(aoi.id), None, request
    )
    return _out(aoi)


@router.get("/{aoi_id}", response_model=AOIOut)
async def get_aoi(
    aoi_id: UUID,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> AOIOut:
    return _out(await _get_owned(session, aoi_id, user.id))


@router.patch("/{aoi_id}", response_model=AOIOut)
async def update_aoi(
    aoi_id: UUID,
    payload: AOIUpdate,
    request: Request,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AOIOut:
    aoi = await _get_owned(session, aoi_id, user.id)
    if payload.name is not None:
        aoi.name = payload.name.strip()
    if payload.geometry is not None:
        validated = validate_geometry(payload.geometry, settings)
        aoi.geometry = validated.geometry
        aoi.bbox = list(validated.bbox)
        aoi.area_km2 = validated.area_km2
    await session.commit()
    await session.refresh(aoi)
    await write_audit(session, user.id, "aoi.updated", "saved_aoi", str(aoi.id), None, request)
    return _out(aoi)


@router.delete("/{aoi_id}", status_code=204)
async def delete_aoi(
    aoi_id: UUID,
    request: Request,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> Response:
    aoi = await _get_owned(session, aoi_id, user.id)
    await session.delete(aoi)
    await session.commit()
    await write_audit(session, user.id, "aoi.deleted", "saved_aoi", str(aoi_id), None, request)
    return Response(status_code=204)
