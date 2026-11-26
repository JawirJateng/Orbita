import type { Metadata } from "next";
import { PublicShell } from "@/components/public-shell";

export const metadata: Metadata = { title: "Features" };

const FEATURES = [
  {
    title: "Map-centric explorer",
    body: "Draw a rectangle AOI or enter a bbox, filter by date, cloud cover and ground resolution, then search every enabled provider at once.",
  },
  {
    title: "Honest provider matrix",
    body: "Search, item detail, preview, download and tiles are tracked per provider. Unsupported actions are not shown.",
  },
  {
    title: "Scene inspection",
    body: "Footprints, acquisition time, cloud cover, licence, processing level and the full asset list with access status.",
  },
  {
    title: "Raster index analysis",
    body: "NDVI, NDWI, MNDWI, NDBI, NDMI and SAVI on Cloud Optimized GeoTIFFs, computed server-side with statistics and a colourised preview.",
  },
  {
    title: "Download manager",
    body: "Queued jobs with progress, cancellation, retry, daily quotas and signed, expiring links. Clipped GeoTIFF and rendered PNG where the raster supports it.",
  },
  {
    title: "Workspace and admin",
    body: "Saved AOIs per account; administrators get provider status, download monitoring, storage usage, usage history and the audit log.",
  },
];

export default function FeaturesPage() {
  return (
    <PublicShell>
      <p className="eyebrow mb-3">Features</p>
      <h1 className="text-3xl font-semibold tracking-tight">What the platform actually does</h1>
      <p className="mt-3 max-w-2xl text-sm text-fg-2">
        These features are implemented against live provider APIs. Anything depending on provider
        credentials is marked as such rather than simulated.
      </p>
      <ul className="mt-8 grid gap-4 md:grid-cols-2">
        {FEATURES.map((feature) => (
          <li key={feature.title} className="panel">
            <h2 className="text-sm font-semibold">{feature.title}</h2>
            <p className="mt-1.5 text-sm text-fg-2">{feature.body}</p>
          </li>
        ))}
      </ul>
    </PublicShell>
  );
}
