from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.deps import get_current_user, get_db, get_settings
from app.domains.explorer.schemas import (
    LayersResponse,
    SceneAssetsResponse,
    SceneOut,
    SearchRequest,
    SearchResponse,
    TileLayerOut,
)
from app.domains.explorer.service import execute_search, get_scene, get_scene_assets
from app.domains.providers.registry import ProviderRegistry

router = APIRouter(tags=["explorer"], dependencies=[Depends(get_current_user)])


@router.post("/scenes/search", response_model=SearchResponse)
@router.post("/explorer/search", response_model=SearchResponse)
async def search_scenes(
    payload: SearchRequest,
    request: Request,
    session: Annotated[AsyncSession, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> SearchResponse:
    registry: ProviderRegistry = request.app.state.registry
    return await execute_search(session, registry, payload, settings)


@router.get("/scenes/{scene_id}", response_model=SceneOut)
async def scene_detail(
    scene_id: str,
    request: Request,
    session: Annotated[AsyncSession, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> SceneOut:
    registry: ProviderRegistry = request.app.state.registry
    return await get_scene(session, registry, scene_id, settings)


@router.get("/scenes/{scene_id}/assets", response_model=SceneAssetsResponse)
async def scene_assets(
    scene_id: str,
    request: Request,
    session: Annotated[AsyncSession, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> SceneAssetsResponse:
    registry: ProviderRegistry = request.app.state.registry
    return await get_scene_assets(session, registry, scene_id, settings)


@router.get("/visualization/layers", response_model=LayersResponse)
async def visualization_layers(request: Request) -> LayersResponse:
    registry: ProviderRegistry = request.app.state.registry
    adapter = registry.get("nasa_gibs")
    date = (datetime.now(UTC) - timedelta(days=1)).strftime("%Y-%m-%d")
    layers = []
    if adapter:
        for layer in adapter.info.tile_layers:
            layers.append(
                TileLayerOut(
                    id=layer["id"],
                    name=layer["name"],
                    layer=layer["layer"],
                    format=layer["format"],
                    attribution=layer["attribution"],
                    template=layer["template"],
                    date=date,
                )
            )
    return LayersResponse(layers=layers)
