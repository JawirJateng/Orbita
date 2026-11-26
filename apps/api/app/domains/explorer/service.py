from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.errors import AppError, NotFoundError, ProviderError
from app.domains.catalog.models import Provider
from app.domains.explorer.schemas import (
    ProviderStatusOut,
    SceneAssetsResponse,
    SceneOut,
    SearchRequest,
    SearchResponse,
)
from app.domains.geospatial.validation import validate_bbox, validate_date_range, validate_geometry
from app.domains.providers.base import SearchQuery
from app.domains.providers.normalize import decode_scene_id
from app.domains.providers.registry import ProviderRegistry

logger = logging.getLogger("orbita.explorer")


def _parse_dt(value: str | None) -> datetime:
    if not value:
        return datetime.min.replace(tzinfo=UTC)
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return datetime.min.replace(tzinfo=UTC)


async def _enabled_provider_rows(session: AsyncSession) -> dict[str, Provider]:
    rows = (await session.scalars(select(Provider))).all()
    return {row.id: row for row in rows}


async def execute_search(
    session: AsyncSession,
    registry: ProviderRegistry,
    request: SearchRequest,
    settings: Settings,
) -> SearchResponse:
    if not request.bbox and not request.intersects:
        raise AppError(422, "aoi_required", "Provide a bbox or a GeoJSON AOI geometry")
    if request.bbox:
        bbox = validate_bbox(request.bbox)
    else:
        validated = validate_geometry(request.intersects or {}, settings)
        bbox = validated.bbox
    date_from, date_to, datetime_range = validate_date_range(
        request.date_from, request.date_to, settings
    )
    limit = min(request.limit, settings.search_max_limit)

    provider_rows = await _enabled_provider_rows(session)
    if request.providers:
        unknown = [p for p in request.providers if p not in registry.all_ids]
        if unknown:
            raise AppError(422, "unknown_provider", f"Unknown provider: {', '.join(unknown)}")
        selected = [registry.get(p) for p in request.providers if registry.get(p) is not None]
    else:
        selected = registry.searchable()

    adapters = []
    statuses: dict[str, ProviderStatusOut] = {}
    for adapter in selected:
        if adapter is None:
            continue
        row = provider_rows.get(adapter.info.id)
        if row is None or not row.enabled:
            statuses[adapter.info.id] = ProviderStatusOut(
                provider_id=adapter.info.id,
                provider_name=adapter.info.name,
                status="disabled",
                error="Provider is disabled by the administrator",
            )
            continue
        if not adapter.info.capabilities.search:
            statuses[adapter.info.id] = ProviderStatusOut(
                provider_id=adapter.info.id,
                provider_name=adapter.info.name,
                status="unsupported",
                error="Provider does not expose a scene search API",
            )
            continue
        if request.collections:
            supported = {c.external_id for c in adapter.info.collections}
            if not supported.intersection(request.collections):
                statuses[adapter.info.id] = ProviderStatusOut(
                    provider_id=adapter.info.id,
                    provider_name=adapter.info.name,
                    status="unsupported",
                    error="None of the requested collections are available here",
                )
                continue
        adapters.append(adapter)

    async def run(adapter: Any) -> tuple[str, Any]:
        query = SearchQuery(
            bbox=bbox,
            intersects=request.intersects,
            datetime_range=datetime_range,
            collections=request.collections,
            max_cloud_cover=request.max_cloud_cover,
            max_gsd=request.max_gsd,
            limit=limit,
            page_token=request.page_tokens.get(adapter.info.id),
        )
        try:
            result = await asyncio.wait_for(
                adapter.search(query), timeout=settings.provider_timeout_seconds + 5
            )
            return adapter.info.id, result
        except TimeoutError:
            return adapter.info.id, ProviderError("Provider timed out")
        except Exception as exc:  # isolate every provider failure
            logger.warning("provider search failed", extra={"provider_id": adapter.info.id})
            message = getattr(exc, "message", None) or "Provider request failed"
            return adapter.info.id, ProviderError(str(message))

    outcomes = await asyncio.gather(*(run(a) for a in adapters))
    scenes: list[dict[str, Any]] = []
    for adapter, (provider_id, result) in zip(adapters, outcomes, strict=True):
        if isinstance(result, Exception):
            statuses[provider_id] = ProviderStatusOut(
                provider_id=provider_id,
                provider_name=adapter.info.name,
                status="error",
                error=str(getattr(result, "message", "Provider request failed")),
            )
            continue
        items = result.items
        if request.max_gsd is not None:
            items = [i for i in items if i.get("gsd") is not None and i["gsd"] <= request.max_gsd]
        if request.max_cloud_cover is not None and not adapter.supports_cloud_filter:
            items = [
                i
                for i in items
                if i.get("cloud_cover") is None or i["cloud_cover"] <= request.max_cloud_cover
            ]
        seen: set[tuple[str, str]] = set()
        deduped: list[dict[str, Any]] = []
        for item in items:
            key = (item["collection_id"], item["provider_item_id"])
            if key in seen:
                continue
            seen.add(key)
            deduped.append(item)
        scenes.extend(deduped)
        statuses[provider_id] = ProviderStatusOut(
            provider_id=provider_id,
            provider_name=adapter.info.name,
            status="ok",
            count=len(deduped),
            next_token=result.next_token,
        )

    scenes.sort(key=lambda s: _parse_dt(s.get("datetime")), reverse=True)
    status_list = list(statuses.values())
    partial = any(status.status == "error" for status in status_list)
    return SearchResponse(
        scenes=[SceneOut.model_validate(scene) for scene in scenes],
        total=len(scenes),
        provider_statuses=status_list,
        partial=partial,
        date_from=date_from,
        date_to=date_to,
        generated_at=datetime.now(UTC),
    )


async def get_scene(
    session: AsyncSession, registry: ProviderRegistry, scene_id: str, settings: Settings
) -> SceneOut:
    provider_id, collection_id, item_id = decode_scene_id(scene_id)
    row = await session.get(Provider, provider_id)
    if row is None or not row.enabled:
        raise NotFoundError("Provider is not available")
    adapter = registry.get(provider_id)
    if adapter is None or not adapter.info.capabilities.item_detail:
        raise NotFoundError("Scene provider does not support item detail")
    try:
        scene = await asyncio.wait_for(
            adapter.get_item(item_id, collection_id),
            timeout=settings.provider_timeout_seconds + 5,
        )
    except Exception as exc:
        message = getattr(exc, "message", None) or "Could not load scene from provider"
        raise ProviderError(str(message)) from exc
    return SceneOut.model_validate(scene)


async def get_scene_assets(
    session: AsyncSession, registry: ProviderRegistry, scene_id: str, settings: Settings
) -> SceneAssetsResponse:
    scene = await get_scene(session, registry, scene_id, settings)
    return SceneAssetsResponse(
        scene_id=scene.id,
        assets=scene.assets,
        item_capabilities=scene.item_capabilities,
    )
