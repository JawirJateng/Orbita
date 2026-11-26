from __future__ import annotations

from app.domains.providers.base import ProviderCapabilities, ProviderCollectionDef
from app.integrations.satellite.stac import StacProvider


class PlanetaryComputerProvider(StacProvider):
    provider_id = "planetary_computer"
    provider_name = "Microsoft Planetary Computer"
    kind = "catalog"
    homepage_url = "https://planetarycomputer.microsoft.com/"
    docs_url = "https://planetarycomputer.microsoft.com/docs/"
    description = (
        "STAC catalog and cloud-hosted geospatial datasets. Search and rendered "
        "previews are public; asset access requires Planetary Computer SAS signing."
    )
    catalog_url = "https://planetarycomputer.microsoft.com/api/stac/v1"
    capabilities = ProviderCapabilities(
        search=True,
        item_detail=True,
        preview=True,
        download=False,
        tiles=False,
        requires_auth_for_download=True,
        notes="Asset SAS signing is not configured; downloads are disabled.",
    )
    allowed_download_hosts = frozenset()
    per_collection_search = True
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
            license="Copernicus Sentinel Data Terms",
            processing_level="L2A",
        ),
        ProviderCollectionDef(
            external_id="landsat-c2-l2",
            title="Landsat Collection 2 Level-2",
            mission_id="landsat",
            mission_name="Landsat",
            sensor_id="oli-tirs",
            sensor_name="Operational Land Imager / Thermal Infrared Sensor",
            platform_type="satellite",
            data_family="optical",
            gsd=30,
            license="USGS Landsat public domain",
            processing_level="L2",
        ),
        ProviderCollectionDef(
            external_id="naip",
            title="National Agriculture Imagery Program",
            mission_id="naip",
            mission_name="NAIP",
            sensor_id="aerial-camera",
            sensor_name="Aerial camera (unspecified)",
            platform_type="aircraft",
            data_family="aerial",
            gsd=1,
            license="USDA NAIP (public domain)",
        ),
        ProviderCollectionDef(
            external_id="cop-dem-glo-30",
            title="Copernicus DEM GLO-30",
            mission_id="copernicus-dem",
            mission_name="Copernicus DEM",
            sensor_id="insar-dem",
            sensor_name="Interferometric SAR elevation model",
            platform_type="satellite",
            data_family="elevation",
            gsd=30,
            license="Copernicus DEM licence",
        ),
    )
