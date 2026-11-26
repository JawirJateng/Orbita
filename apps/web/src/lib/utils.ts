import type { GeoJSONGeometry } from "./types";

export const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(
  /\/$/,
  "",
);

export function cx(...values: Array<string | false | null | undefined>): string {
  return values.filter(Boolean).join(" ");
}

export function formatDate(value: string | null | undefined): string {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "—";
  return new Intl.DateTimeFormat("en", {
    year: "numeric",
    month: "short",
    day: "2-digit",
  }).format(date);
}

export function formatDateTime(value: string | null | undefined): string {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "—";
  return new Intl.DateTimeFormat("en", {
    year: "numeric",
    month: "short",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    timeZoneName: "short",
  }).format(date);
}

export function formatBytes(value: number | null | undefined): string {
  if (value === null || value === undefined) return "—";
  if (value === 0) return "0 B";
  const units = ["B", "KB", "MB", "GB", "TB"];
  const exponent = Math.min(Math.floor(Math.log(value) / Math.log(1024)), units.length - 1);
  const scaled = value / 1024 ** exponent;
  return `${scaled.toFixed(scaled >= 10 || exponent === 0 ? 0 : 1)} ${units[exponent]}`;
}

export function formatNumber(value: number | null | undefined): string {
  if (value === null || value === undefined) return "—";
  return new Intl.NumberFormat("en").format(value);
}

export function formatArea(value: number | null | undefined): string {
  if (value === null || value === undefined) return "—";
  return `${new Intl.NumberFormat("en", { maximumFractionDigits: 1 }).format(value)} km²`;
}

export function shortId(value: string, length = 8): string {
  return value.length <= length ? value : value.slice(0, length);
}

export function bboxToPolygon(bbox: [number, number, number, number]): GeoJSONGeometry {
  const [west, south, east, north] = bbox;
  return {
    type: "Polygon",
    coordinates: [
      [
        [west, south],
        [east, south],
        [east, north],
        [west, north],
        [west, south],
      ],
    ],
  };
}

export function parseBbox(value: string): [number, number, number, number] | null {
  const parts = value
    .split(",")
    .map((part) => Number.parseFloat(part.trim()))
    .filter((part) => Number.isFinite(part));
  if (parts.length !== 4) return null;
  const [west, south, east, north] = parts as [number, number, number, number];
  if (!(west >= -180 && east <= 180 && west < east && south >= -90 && north <= 90 && south < north)) {
    return null;
  }
  return [west, south, east, north];
}

export function bboxFromGeometry(geometry: GeoJSONGeometry | null): [number, number, number, number] | null {
  if (!geometry) return null;
  const coordinates = geometry.coordinates as number[][][] | undefined;
  if (!coordinates) return null;
  const points = coordinates.flat();
  if (!points.length) return null;
  const xs = points.map((point) => point[0]).filter((value): value is number => typeof value === "number");
  const ys = points.map((point) => point[1]).filter((value): value is number => typeof value === "number");
  if (!xs.length || !ys.length) return null;
  return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
}

export function statusTone(
  status: string | null | undefined,
): "success" | "warning" | "danger" | "accent" | "default" {
  switch (status) {
    case "completed":
    case "ok":
    case "healthy":
      return "success";
    case "queued":
    case "downloading":
    case "processing":
    case "uploading":
      return "warning";
    case "failed":
    case "error":
    case "unavailable":
    case "expired":
      return "danger";
    case "cancelled":
    case "unsupported":
    case "disabled":
      return "default";
    default:
      return "accent";
  }
}

export function isActiveStatus(status: string): boolean {
  return ["queued", "downloading", "processing", "uploading"].includes(status);
}

export function isoDate(value: Date): string {
  return value.toISOString().slice(0, 10);
}

export function daysAgo(days: number): string {
  const date = new Date();
  date.setUTCDate(date.getUTCDate() - days);
  return isoDate(date);
}

export function todayIso(): string {
  return isoDate(new Date());
}

export function getYesterdayUtc(): string {
  return daysAgo(1);
}
