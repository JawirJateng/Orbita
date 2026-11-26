from __future__ import annotations

from app.domains.providers.base import ProviderCapabilities, ProviderCollectionDef
from app.integrations.satellite.stac import StacProvider

COPERNICUS_LICENSE = "Copernicus Sentinel Data Terms"


class EarthSearchProvider(StacProvider):
    provider_id = "earth_search"
    provider_name = "Earth Search (Element 84)"
    kind = "catalog"
    homepage_url = "https://earth-search.aws.element84.com/v1"
    docs_url = "https://element84.com/earth-search/"
    description = (
        "Open STAC API over public Sentinel, Landsat, NAIP and Copernicus DEM "
        "collections hosted on AWS Open Data."
    )
    catalog_url = "https://earth-search.aws.element84.com/v1"
    capabilities = ProviderCapabilities(
        search=True,
        item_detail=True,
        preview=True,
        download=True,
        tiles=False,
        requires_auth_for_download=False,
        notes="Public HTTPS COG assets; original provider bundles are not exposed.",
    )
    allowed_download_hosts = frozenset({"sentinel-cogs.s3.us-west-2.amazonaws.com"})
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
            external_id="sentinel-2-l1c",
            title="Sentinel-2 Level-1C",
            mission_id="sentinel-2",
            mission_name="Sentinel-2",
            sensor_id="msi",
            sensor_name="MultiSpectral Instrument (MSI)",
            platform_type="satellite",
            data_family="optical",
            gsd=10,
            license=COPERNICUS_LICENSE,
            processing_level="L1C",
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
