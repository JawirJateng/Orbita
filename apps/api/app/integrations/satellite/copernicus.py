from __future__ import annotations

from app.domains.providers.base import ProviderCapabilities, ProviderCollectionDef
from app.integrations.satellite.stac import StacProvider

COPERNICUS_LICENSE = "Copernicus Sentinel Data Terms"


class CopernicusProvider(StacProvider):
    provider_id = "copernicus"
    provider_name = "Copernicus Data Space Ecosystem"
    kind = "catalog"
    homepage_url = "https://dataspace.copernicus.eu/"
    docs_url = "https://documentation.dataspace.copernicus.eu/APIs.html"
    description = (
        "ESA Copernicus Sentinel catalog and data access. Search and public "
        "quicklooks are available; original product download requires an account."
    )
    catalog_url = "https://stac.dataspace.copernicus.eu/v1"
    capabilities = ProviderCapabilities(
        search=True,
        item_detail=True,
        preview=True,
        download=False,
        tiles=False,
        requires_auth_for_download=True,
        notes="Original products require Copernicus Data Space credentials (not configured).",
    )
    allowed_download_hosts = frozenset()
    supports_cloud_filter = False
    collection_defs = (
        ProviderCollectionDef(
            external_id="sentinel-2-l2a",
            title="Sentinel-2 Level-2A",
            mission_id="sentinel-2",
            mission_name="Sentinel-2",
            sensor_id="msi",
            sensor_name="MultiSpectral Instrument (MSI)",
            platform_type="satellite",
            data_family="optical",
            gsd=10,
            license=COPERNICUS_LICENSE,
            processing_level="L2A",
        ),
        ProviderCollectionDef(
            external_id="sentinel-1-grd",
            title="Sentinel-1 Ground Range Detected",
            mission_id="sentinel-1",
            mission_name="Sentinel-1",
            sensor_id="c-sar",
            sensor_name="C-band Synthetic Aperture Radar",
            platform_type="satellite",
            data_family="sar",
            gsd=10,
            license=COPERNICUS_LICENSE,
            processing_level="GRD",
        ),
    )
