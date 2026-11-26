from __future__ import annotations

from app.domains.providers.base import ProviderCapabilities, ProviderCollectionDef
from app.integrations.satellite.stac import StacProvider


class OpenAerialMapProvider(StacProvider):
    provider_id = "openaerialmap"
    provider_name = "OpenAerialMap (HOTOSM)"
    kind = "aerial"
    homepage_url = "https://openaerialmap.org/"
    docs_url = "https://docs.imagery.hotosm.org/"
    description = (
        "Community catalog of aerial and drone imagery. Platform type and license "
        "are item-specific and must be checked per scene."
    )
    catalog_url = "https://api.imagery.hotosm.org/stac"
    capabilities = ProviderCapabilities(
        search=True,
        item_detail=True,
        preview=True,
        download=True,
        tiles=False,
        requires_auth_for_download=False,
        notes="Public HTTPS assets for items hosted on the HOTOSM object store.",
    )
    allowed_download_hosts = frozenset({"oin-hotosm-prod.s3.us-east-1.amazonaws.com"})
    supports_cloud_filter = False
    collection_defs = (
        ProviderCollectionDef(
            external_id="openaerialmap",
            title="OpenAerialMap imagery",
            mission_id="openaerialmap",
            mission_name="OpenAerialMap",
            sensor_id="aerial-camera",
            sensor_name="Aerial camera (unspecified)",
            platform_type="unknown",
            data_family="aerial",
            gsd=None,
            license="Item-specific (see metadata)",
        ),
    )
