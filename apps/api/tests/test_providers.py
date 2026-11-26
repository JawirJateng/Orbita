from __future__ import annotations

from app.domains.providers.base import ProviderCapabilities, ProviderCollectionDef, ProviderInfo
from app.domains.providers.normalize import decode_scene_id, encode_scene_id, normalize_scene

COLLECTION = ProviderCollectionDef(
    external_id="sentinel-2-l2a",
    title="Sentinel-2 Level-2A",
    mission_id="sentinel-2",
    mission_name="Sentinel-2",
    sensor_id="msi",
    sensor_name="MSI",
    platform_type="satellite",
    data_family="optical",
    gsd=10,
)
INFO = ProviderInfo(
    id="earth_search",
    name="Earth Search",
    kind="catalog",
    homepage_url="https://example.test",
    docs_url="https://example.test/docs",
    description="test",
    capabilities=ProviderCapabilities(search=True, item_detail=True, preview=True, download=True),
    collections=(COLLECTION,),
)
HOSTS = frozenset({"sentinel-cogs.s3.us-west-2.amazonaws.com"})

FEATURE = {
    "id": "S2B_TEST_ITEM",
    "collection": "sentinel-2-l2a",
    "bbox": [9.0, 44.0, 11.0, 46.0],
    "geometry": {
        "type": "Polygon",
        "coordinates": [[[9.0, 44.0], [11.0, 44.0], [11.0, 46.0], [9.0, 46.0], [9.0, 44.0]]],
    },
    "properties": {"datetime": "2024-05-01T10:00:00Z", "eo:cloud_cover": 12.5},
    "assets": {
        "red": {
            "href": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/B04.tif",
            "type": "image/tiff",
            "roles": ["data"],
            "eo:bands": [{"common_name": "red"}],
            "raster:bands": [{"scale": 0.0001}],
        },
        "nir": {
            "href": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/B08.tif",
            "type": "image/tiff",
            "roles": ["data"],
            "eo:bands": [{"common_name": "nir"}],
        },
        "thumbnail": {
            "href": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/preview.png",
            "type": "image/png",
            "roles": ["thumbnail"],
        },
        "private": {
            "href": "https://private.example.com/secret.tif",
            "type": "image/tiff",
            "roles": ["data"],
        },
    },
}


def test_normalize_scene_capabilities() -> None:
    scene = normalize_scene(FEATURE, INFO, COLLECTION, HOSTS)
    assert scene["provider_id"] == "earth_search"
    assert scene["preview_url"].endswith("preview.png")
    assert scene["available_indices"] == ["ndvi", "savi"]
    assert scene["item_capabilities"]["download"] is True
    assert scene["cloud_cover"] == 12.5

    assets = {asset["key"]: asset for asset in scene["assets"]}
    assert assets["red"]["download_supported"] is True
    assert assets["red"]["scale"] == 0.0001
    assert assets["private"]["download_supported"] is False
    assert assets["private"]["access"] == "requires_auth"


def test_scene_id_roundtrip() -> None:
    scene = normalize_scene(FEATURE, INFO, COLLECTION, HOSTS)
    assert decode_scene_id(scene["id"]) == (
        "earth_search",
        "sentinel-2-l2a",
        "S2B_TEST_ITEM",
    )


def test_invalid_scene_id_rejected() -> None:
    import pytest

    from app.core.errors import AppError

    with pytest.raises(AppError):
        decode_scene_id("not-a-real-id")


def test_encode_scene_id_handles_unicode() -> None:
    encoded = encode_scene_id("p", "c", "item/with ünicode")
    assert decode_scene_id(encoded)[2] == "item/with ünicode"
