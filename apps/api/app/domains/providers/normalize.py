from __future__ import annotations

from typing import Any
from urllib.parse import urlparse

from app.domains.providers.base import ProviderCollectionDef, ProviderInfo


def asset_media_type(asset: dict[str, Any]) -> str:
    return str(asset.get("type") or "").split(";")[0].strip().lower()


def is_public_https(href: str, allowed_hosts: frozenset[str]) -> bool:
    if not href.startswith("https://"):
        return False
    host = (urlparse(href).hostname or "").lower()
    return host in allowed_hosts


def is_image_media_type(media_type: str) -> bool:
    return media_type in {"image/png", "image/jpeg", "image/webp"}


def is_downloadable_media_type(media_type: str) -> bool:
    return media_type in {
        "image/tiff",
        "image/jp2",
        "image/png",
        "image/jpeg",
        "application/zip",
        "application/x-tar",
        "application/gzip",
        "application/octet-stream",
    }


def pick_preview(feature: dict[str, Any]) -> str | None:
    assets = feature.get("assets") or {}
    for key in ("thumbnail", "rendered_preview", "preview", "quicklook"):
        asset = assets.get(key)
        if asset and is_image_media_type(asset_media_type(asset)):
            href = str(asset.get("href") or "")
            if href.startswith("https://"):
                return href
    for key in ("visual", "overview"):
        asset = assets.get(key)
        if asset and is_image_media_type(asset_media_type(asset)):
            href = str(asset.get("href") or "")
            if href.startswith("https://"):
                return href
    return None


def extract_bands(asset: dict[str, Any]) -> list[str]:
    bands: list[str] = []
    for band in asset.get("eo:bands") or []:
        name = band.get("common_name") or band.get("name")
        if name:
            bands.append(str(name))
    return bands


def first_raster_band(asset: dict[str, Any]) -> dict[str, Any]:
    raster_bands = asset.get("raster:bands") or []
    return raster_bands[0] if raster_bands and isinstance(raster_bands[0], dict) else {}


def normalize_asset(
    key: str, asset: dict[str, Any], allowed_download_hosts: frozenset[str]
) -> dict[str, Any]:
    href = str(asset.get("href") or "")
    media_type = asset_media_type(asset)
    roles = [str(role) for role in (asset.get("roles") or [])]
    is_public = is_public_https(href, allowed_download_hosts)
    downloadable = is_public and is_downloadable_media_type(media_type)
    raster_band = first_raster_band(asset)
    return {
        "key": key,
        "title": asset.get("title") or key,
        "media_type": media_type or "application/octet-stream",
        "roles": roles,
        "href": href,
        "gsd": asset.get("gsd"),
        "bands": extract_bands(asset),
        "scale": raster_band.get("scale"),
        "offset": raster_band.get("offset"),
        "nodata": raster_band.get("nodata"),
        "access": (
            "public"
            if is_public
            else ("unavailable" if not href.startswith(("http", "s3")) else "requires_auth")
        ),
        "download_supported": downloadable,
    }


def normalize_scene(
    feature: dict[str, Any],
    provider: ProviderInfo,
    collection: ProviderCollectionDef | None,
    allowed_download_hosts: frozenset[str],
) -> dict[str, Any]:
    props = feature.get("properties") or {}
    assets_raw = feature.get("assets") or {}
    assets = [
        normalize_asset(key, asset, allowed_download_hosts)
        for key, asset in assets_raw.items()
        if isinstance(asset, dict)
        and set(str(role) for role in (asset.get("roles") or []))
        & {"data", "visual", "thumbnail", "overview"}
    ]
    gsd = props.get("gsd")
    if gsd is None:
        gsd_values = [a["gsd"] for a in assets if a.get("gsd")]
        gsd = min(gsd_values) if gsd_values else (collection.gsd if collection else None)
    downloadable_bands = {
        band
        for asset in assets
        if asset["download_supported"] and asset["media_type"] == "image/tiff"
        for band in asset["bands"]
    }
    has_nir = bool({"nir", "nir08"} & downloadable_bands)

    def has(*bands: str) -> bool:
        return set(bands) <= downloadable_bands

    indices: list[str] = []
    if has("red") and has_nir:
        indices.extend(["ndvi", "savi"])
    if has("green") and has_nir:
        indices.append("ndwi")
    if has("green", "swir16"):
        indices.append("mndwi")
    if has("swir16") and has_nir:
        indices.extend(["ndbi", "ndmi"])
    bbox = feature.get("bbox")
    geometry = feature.get("geometry")
    if bbox is None and geometry:
        from shapely.geometry import shape

        bbox = list(shape(geometry).bounds)
    return {
        "id": encode_scene_id(provider.id, str(feature.get("collection") or ""), str(feature.get("id"))),
        "provider_id": provider.id,
        "provider_name": provider.name,
        "provider_item_id": str(feature.get("id") or ""),
        "collection_id": str(feature.get("collection") or (collection.external_id if collection else "")),
        "collection_title": collection.title if collection else None,
        "mission_id": collection.mission_id if collection else None,
        "mission_name": collection.mission_name if collection else None,
        "sensor_id": collection.sensor_id if collection else None,
        "sensor_name": collection.sensor_name if collection else None,
        "platform_type": (
            props.get("oam:platform_type")
            or (collection.platform_type if collection else "unknown")
        ),
        "platform": props.get("platform"),
        "data_family": collection.data_family if collection else "unknown",
        "datetime": props.get("datetime") or props.get("start_datetime") or props.get("created"),
        "geometry": geometry,
        "bbox": bbox,
        "gsd": gsd,
        "cloud_cover": props.get("eo:cloud_cover", props.get("cloud_cover")),
        "processing_level": (
            props.get("processing:level")
            or (collection.processing_level if collection else None)
        ),
        "license": props.get("license") or (collection.license if collection else None),
        "preview_url": pick_preview(feature) if provider.capabilities.preview else None,
        "assets": assets,
        "available_indices": indices,
        "item_capabilities": {
            "preview": bool(pick_preview(feature) and provider.capabilities.preview),
            "download": any(a["download_supported"] for a in assets),
            "analysis": bool(indices),
            "requires_auth_for_download": provider.capabilities.requires_auth_for_download,
        },
        "source_metadata": feature,
    }


def encode_scene_id(provider_id: str, collection_id: str, item_id: str) -> str:
    import base64
    import json

    raw = json.dumps(
        {"p": provider_id, "c": collection_id, "i": item_id}, separators=(",", ":")
    ).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def decode_scene_id(scene_id: str) -> tuple[str, str, str]:
    import base64
    import json

    from app.core.errors import AppError

    try:
        padded = scene_id + "=" * (-len(scene_id) % 4)
        data = json.loads(base64.urlsafe_b64decode(padded.encode("ascii")))
        provider_id, collection_id, item_id = data["p"], data["c"], data["i"]
        if not all(isinstance(value, str) and value for value in (provider_id, collection_id, item_id)):
            raise ValueError
        return provider_id, collection_id, item_id
    except Exception as exc:
        raise AppError(400, "invalid_scene_id", "Scene identifier is invalid") from exc
