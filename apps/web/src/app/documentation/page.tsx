import type { Metadata } from "next";
import Link from "next/link";
import { PublicShell } from "@/components/public-shell";

export const metadata: Metadata = { title: "Documentation" };

const SECTIONS = [
  {
    title: "Quick start",
    body: [
      "Create an account at /register. The first signed-in session stores rotated refresh tokens in HttpOnly cookies.",
      "Open Explorer, keep the default bbox or drag a rectangle with “Draw AOI”, then run a search.",
      "Results show which providers answered, how many scenes each returned, and any isolated failures.",
    ],
  },
  {
    title: "Search semantics",
    body: [
      "A search requires an AOI. Either bbox (west, south, east, north in EPSG:4326) or a drawn GeoJSON polygon; the polygon is sent as an intersects filter and its bbox is used for providers that only accept bounding boxes.",
      "Date ranges default to the last 30 days and are capped by SEARCH_MAX_RANGE_DAYS.",
      "Cloud and GSD filters are applied server-side. Providers that cannot filter natively are filtered after normalisation.",
    ],
  },
  {
    title: "Downloads and retention",
    body: [
      "Only assets marked “public download” can be queued; the backend re-verifies the asset with the provider before fetching.",
      "Completed files are exposed through signed, expiring links. Until the S3 gateway enforces credentials, the storage bucket also answers anonymous requests, so treat links as the only access control.",
      "A job becomes “expired” after DOWNLOAD_RETENTION_DAYS and its object is removed. Failed, cancelled and expired jobs can be retried.",
    ],
  },
  {
    title: "Analysis",
    body: [
      "Analysis runs on a Cloud Optimized GeoTIFF via HTTP range reads. Bands are resolved by common name (red, green, nir, swir16).",
      "Only indices supported by the scene's downloadable bands are offered, matching the backend's band-resolution rules.",
      "Statistics (min, max, mean, median, std, valid pixels) are stored with the job, alongside a GeoTIFF and a PNG preview.",
    ],
  },
  {
    title: "API",
    body: [
      "REST under /api/v1. Authentication uses the orbita_access and orbita_refresh cookies. Errors use {code, message, details, request_id}.",
      "OpenAPI is served at /docs and /openapi.json by the API itself.",
      "Unsafe methods require an Origin header matching CORS_ORIGINS.",
    ],
  },
];

export default function DocumentationPage() {
  return (
    <PublicShell>
      <p className="eyebrow mb-3">Documentation</p>
      <h1 className="text-3xl font-semibold tracking-tight">Using ORBITA</h1>
      <p className="mt-3 max-w-2xl text-sm text-fg-2">
        Behaviour described here matches the shipped backend defaults; deployment overrides are listed
        in the environment reference.
      </p>

      <div className="mt-8 space-y-6">
        {SECTIONS.map((section) => (
          <section key={section.title} className="panel">
            <h2 className="text-sm font-semibold">{section.title}</h2>
            <ul className="mt-2 list-disc space-y-1.5 pl-5 text-sm text-fg-2">
              {section.body.map((line) => (
                <li key={line}>{line}</li>
              ))}
            </ul>
          </section>
        ))}
      </div>

      <p className="mt-8 text-sm text-fg-2">
        Need the interactive surfaces?{" "}
        <Link className="link" href="/app/explorer">
          Explorer
        </Link>{" "}
        ·{" "}
        <Link className="link" href="/app/analysis">
          Analysis
        </Link>{" "}
        ·{" "}
        <Link className="link" href="/app/downloads">
          Downloads
        </Link>
      </p>
    </PublicShell>
  );
}
