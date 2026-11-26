import { describe, expect, it } from "vitest";
import {
  bboxFromGeometry,
  bboxToPolygon,
  daysAgo,
  formatBytes,
  formatDate,
  formatNumber,
  parseBbox,
  statusTone,
  isActiveStatus,
} from "./utils";

describe("parseBbox", () => {
  it("accepts a valid west,south,east,north box", () => {
    expect(parseBbox("-10.5, 35.5, 10.5, 44.5")).toEqual([-10.5, 35.5, 10.5, 44.5]);
  });

  it("rejects inverted or out-of-range boxes", () => {
    expect(parseBbox("10,35,-10,44")).toBeNull();
    expect(parseBbox("-181,0,10,10")).toBeNull();
    expect(parseBbox("0,0,10,95")).toBeNull();
  });

  it("rejects the wrong number of values or non-numeric input", () => {
    expect(parseBbox("1,2,3")).toBeNull();
    expect(parseBbox("a,b,c,d")).toBeNull();
  });

  it("rejects an antimeridian crossing box", () => {
    expect(parseBbox("170,-10,-170,10")).toBeNull();
  });
});

describe("bboxToPolygon / bboxFromGeometry", () => {
  it("round-trips a bbox through a closed polygon ring", () => {
    const bbox: [number, number, number, number] = [1, 2, 3, 4];
    const polygon = bboxToPolygon(bbox);
    expect(polygon.type).toBe("Polygon");
    const ring = (polygon.coordinates as number[][][])[0]!;
    expect(ring).toHaveLength(5);
    expect(ring[0]).toEqual(ring[4]);
    expect(bboxFromGeometry(polygon)).toEqual(bbox);
  });

  it("returns null when the geometry has no coordinates", () => {
    expect(bboxFromGeometry({ type: "Polygon", coordinates: [] })).toBeNull();
    expect(bboxFromGeometry(null)).toBeNull();
  });
});

describe("formatting", () => {
  it("formats byte sizes with sensible units", () => {
    expect(formatBytes(0)).toBe("0 B");
    expect(formatBytes(1024)).toBe("1.0 KB");
    expect(formatBytes(10 * 1024 ** 2)).toBe("10 MB");
    expect(formatBytes(null)).toBe("—");
  });

  it("formats numbers and invalid dates", () => {
    expect(formatNumber(1234567)).toBe("1,234,567");
    expect(formatNumber(null)).toBe("—");
    expect(formatDate("not-a-date")).toBe("—");
    expect(formatDate(null)).toBe("—");
  });

  it("produces ISO days in the past", () => {
    expect(daysAgo(0)).toMatch(/^\d{4}-\d{2}-\d{2}$/);
    expect(daysAgo(1) < daysAgo(0)).toBe(true);
  });
});

describe("job status helpers", () => {
  it("maps statuses to tones", () => {
    expect(statusTone("completed")).toBe("success");
    expect(statusTone("processing")).toBe("warning");
    expect(statusTone("failed")).toBe("danger");
    expect(statusTone("cancelled")).toBe("default");
    expect(statusTone(undefined)).toBe("accent");
  });

  it("identifies in-flight statuses only", () => {
    expect(isActiveStatus("queued")).toBe(true);
    expect(isActiveStatus("downloading")).toBe(true);
    expect(isActiveStatus("completed")).toBe(false);
    expect(isActiveStatus("failed")).toBe(false);
  });
});
