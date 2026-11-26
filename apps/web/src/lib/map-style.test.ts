import { describe, expect, it } from "vitest";
import { baseStyle, GIBS_BASEMAP } from "./map-style";

describe("map style", () => {
  it("uses a raster-only style with no glyph or sprite dependencies", () => {
    const style = baseStyle();
    expect(style.version).toBe(8);
    expect(style.sources["gibs-blue-marble"]).toMatchObject({ type: "raster" });
    expect(style).not.toHaveProperty("glyphs");
    expect(style).not.toHaveProperty("sprite");
  });

  it("requests XYZ tiles in z/y/x order", () => {
    expect(GIBS_BASEMAP).toContain("{z}/{y}/{x}");
    const style = baseStyle();
    expect(style.sources["gibs-blue-marble"].tiles[0]).toBe(GIBS_BASEMAP);
  });

  it("declares a maxzoom so GIBS level-8 tiles are not over-zoomed", () => {
    const style = baseStyle();
    expect(style.sources["gibs-blue-marble"].maxzoom).toBeLessThanOrEqual(8);
  });
});
