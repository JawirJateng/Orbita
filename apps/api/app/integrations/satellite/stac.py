from __future__ import annotations

import asyncio
import random
from typing import Any
from urllib.parse import quote

import httpx

from app.core.config import Settings
from app.domains.providers.base import (
    ProviderAdapter,
    ProviderCallError,
    ProviderCollectionDef,
    ProviderInfo,
    ProviderSearchResult,
    SearchQuery,
)
from app.domains.providers.normalize import normalize_scene

RETRYABLE_STATUS = {429, 500, 502, 503, 504}


class StacClient:
    def __init__(self, base_url: str, settings: Settings, headers: dict[str, str] | None = None):
        self._client = httpx.AsyncClient(
            base_url=base_url.rstrip("/") + "/",
            timeout=httpx.Timeout(settings.provider_timeout_seconds),
            headers={"User-Agent": "ORBITA/0.1 (catalog integration)", **(headers or {})},
            limits=httpx.Limits(max_connections=8, max_keepalive_connections=4),
            follow_redirects=False,
        )
        self._retries = max(0, settings.provider_max_retries)

    async def request(
        self,
        method: str,
        path: str,
        *,
        json: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        last_error = "Provider unavailable"
        for attempt in range(self._retries + 1):
            try:
                response = await self._client.request(method, path, json=json, params=params)
            except httpx.HTTPError as exc:
                last_error = f"Network error ({exc.__class__.__name__})"
                if attempt < self._retries:
                    await self._sleep(attempt, None)
                    continue
                raise ProviderCallError(last_error) from exc

            if response.status_code in RETRYABLE_STATUS and attempt < self._retries:
                await self._sleep(attempt, response.headers.get("retry-after"))
                continue
            if response.status_code >= 400:
                raise ProviderCallError(
                    f"Provider returned HTTP {response.status_code}",
                    retriable=response.status_code in RETRYABLE_STATUS,
                )
            try:
                payload = response.json()
            except ValueError as exc:
                raise ProviderCallError("Provider returned malformed JSON", retriable=False) from exc
            if not isinstance(payload, dict):
                raise ProviderCallError("Provider returned an unexpected payload", retriable=False)
            return payload
        raise ProviderCallError(last_error)

    async def _sleep(self, attempt: int, retry_after: str | None) -> None:
        delay = min(8.0, 0.5 * (2**attempt)) + random.uniform(0, 0.25)  # noqa: S311
        if retry_after:
            try:
                delay = min(8.0, max(delay, float(retry_after)))
            except ValueError:
                pass
        await asyncio.sleep(delay)

    async def aclose(self) -> None:
        await self._client.aclose()


class StacProvider(ProviderAdapter):
    provider_id: str
    provider_name: str
    kind: str
    homepage_url: str
    docs_url: str
    description: str
    catalog_url: str
    collection_defs: tuple[ProviderCollectionDef, ...]
    capabilities: Any
    allowed_download_hosts: frozenset[str] = frozenset()
    supports_cloud_filter: bool = True
    # Some STAC deployments (Planetary Computer) reject one query spanning
    # collections served by different backends; those need one request per collection.
    per_collection_search: bool = False
    request_headers: dict[str, str] | None = None
    tile_layers: tuple[dict[str, str], ...] = ()
    enabled_by_default: bool = True

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self.client = StacClient(self.catalog_url, settings, self.request_headers)
        self.info = ProviderInfo(
            id=self.provider_id,
            name=self.provider_name,
            kind=self.kind,
            homepage_url=self.homepage_url,
            docs_url=self.docs_url,
            description=self.description,
            capabilities=self.capabilities,
            collections=self.collection_defs,
            tile_layers=self.tile_layers,
            enabled_by_default=self.enabled_by_default,
        )

    def _collection(self, collection_id: str | None) -> ProviderCollectionDef | None:
        if not collection_id:
            return None
        return next((c for c in self.collection_defs if c.external_id == collection_id), None)

    def _body(self, query: SearchQuery, collections: list[str]) -> dict[str, Any]:
        body: dict[str, Any] = {"collections": collections, "limit": min(query.limit, 50)}
        if query.bbox:
            body["bbox"] = list(query.bbox)
        elif query.intersects:
            body["intersects"] = query.intersects
        if query.datetime_range:
            body["datetime"] = query.datetime_range
        if query.page_token:
            body["token"] = query.page_token
        if query.max_cloud_cover is not None and self.supports_cloud_filter:
            body["query"] = {"eo:cloud_cover": {"lt": query.max_cloud_cover}}
        return body

    def _next_token(self, payload: dict[str, Any]) -> str | None:
        for link in payload.get("links") or []:
            if link.get("rel") == "next":
                body = link.get("body") or {}
                token = body.get("token") if isinstance(body, dict) else None
                if token:
                    return str(token)
                href = str(link.get("href") or "")
                if "token=" in href:
                    return href.split("token=", 1)[1].split("&", 1)[0]
        return None

    def _normalize_items(
        self, payload: dict[str, Any], requested: list[str]
    ) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        for feature in payload.get("features") or []:
            if not isinstance(feature, dict) or not feature.get("id"):
                continue
            collection_id = feature.get("collection") or (requested[0] if requested else None)
            collection = self._collection(str(collection_id)) if collection_id else None
            items.append(
                normalize_scene(feature, self.info, collection, self.allowed_download_hosts)
            )
        return items

    async def search(self, query: SearchQuery) -> ProviderSearchResult:
        all_collections = [c.external_id for c in self.collection_defs]
        collections = [c for c in query.collections if c in all_collections] or all_collections
        if self.per_collection_search and len(collections) > 1:
            return await self._search_per_collection(query, collections)
        payload = await self.client.request("POST", "search", json=self._body(query, collections))
        items = self._normalize_items(payload, collections)
        context = payload.get("context")
        matched = context.get("matched") if isinstance(context, dict) else None
        return ProviderSearchResult(
            items=items, next_token=self._next_token(payload), matched=matched
        )

    async def _search_per_collection(
        self, query: SearchQuery, collections: list[str]
    ) -> ProviderSearchResult:
        responses = await asyncio.gather(
            *(self.client.request("POST", "search", json=self._body(query, [c])) for c in collections),
            return_exceptions=True,
        )
        items: list[dict[str, Any]] = []
        matched = 0
        failures = 0
        for collection_id, payload in zip(collections, responses, strict=True):
            if isinstance(payload, BaseException):
                failures += 1
                continue
            items.extend(self._normalize_items(payload, [collection_id]))
            context = payload.get("context")
            if isinstance(context, dict) and isinstance(context.get("matched"), int):
                matched += int(context["matched"])
        if failures == len(collections):
            raise ProviderCallError("Provider rejected every collection query")
        items.sort(key=lambda item: item.get("datetime") or "", reverse=True)
        return ProviderSearchResult(items=items[: max(query.limit, 1)], next_token=None, matched=matched)

    async def get_item(self, item_id: str, collection_id: str | None) -> dict[str, Any]:
        if collection_id:
            try:
                feature = await self.client.request(
                    "GET", f"collections/{quote(collection_id, safe='')}/items/{quote(item_id, safe='')}"
                )
                return normalize_scene(
                    feature, self.info, self._collection(collection_id), self.allowed_download_hosts
                )
            except ProviderCallError as exc:
                if not str(exc).endswith("HTTP 404"):
                    raise
        payload = await self.client.request(
            "POST",
            "search",
            json={"ids": [item_id], "limit": 1, "collections": [collection_id] if collection_id else []},
        )
        features = payload.get("features") or []
        if not features:
            raise ProviderCallError("Item not found", retriable=False)
        feature = features[0]
        return normalize_scene(
            feature, self.info, self._collection(collection_id), self.allowed_download_hosts
        )

    async def health_check(self) -> tuple[bool, float, dict[str, Any]]:
        import time

        started = time.perf_counter()
        try:
            payload = await self.client.request("GET", "collections")
            latency = round((time.perf_counter() - started) * 1000, 1)
            count = len(payload.get("collections") or [])
            return True, latency, {"collections": count}
        except ProviderCallError as exc:
            latency = round((time.perf_counter() - started) * 1000, 1)
            return False, latency, {"error": exc.message}

    async def aclose(self) -> None:
        await self.client.aclose()
