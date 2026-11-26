export const GIBS_BASEMAP =
  "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg";

export const GIBS_ATTRIBUTION = "NASA GIBS · Blue Marble";

export const OSM_RASTER = {
  tiles: ["https://tile.openstreetmap.org/{z}/{x}/{y}.png"],
  attribution: "© OpenStreetMap contributors",
  tileSize: 256,
  maxzoom: 19,
};

/** Minimal MapLibre style object: raster basemaps only, no external glyph/sprite dependencies. */
export function baseStyle() {
  return {
    version: 8 as const,
    sources: {
      "gibs-blue-marble": {
        type: "raster" as const,
        tiles: [GIBS_BASEMAP],
        tileSize: 256,
        maxzoom: 8,
        attribution: GIBS_ATTRIBUTION,
      },
    },
    layers: [
      { id: "background", type: "background" as const, paint: { "background-color": "#08111f" } },
      { id: "gibs-blue-marble", type: "raster" as const, source: "gibs-blue-marble" },
    ],
  };
}
