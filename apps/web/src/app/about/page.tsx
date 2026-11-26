import type { Metadata } from "next";
import { PublicShell } from "@/components/public-shell";

export const metadata: Metadata = { title: "About" };

export default function AboutPage() {
  return (
    <PublicShell>
      <p className="eyebrow mb-3">About</p>
      <h1 className="max-w-3xl text-3xl font-semibold tracking-tight">
        One workspace over many open Earth observation archives.
      </h1>
      <div className="mt-8 grid max-w-4xl gap-6 text-sm leading-relaxed text-fg-2">
        <p>
          Earth observation data is fragmented. Sentinel products live in Copernicus, Landsat in USGS,
          aerial imagery in community archives, and low-level tiles in NASA GIBS. Each service has its
          own query dialect, asset layout, licence and access rules.
        </p>
        <p>
          ORBITA normalises those catalogues into one search flow while keeping the original provider
          identity on every result. When two providers expose the same collection, deduplication uses
          provider, collection and item identifiers — never display names.
        </p>
        <p>
          Capabilities are treated as facts, not marketing. If a provider cannot serve a preview or a
          bulk download to anonymous users, the interface says so and does not offer the action.
        </p>
        <h2 className="text-base font-semibold text-fg">Principles</h2>
        <ul className="list-disc space-y-2 pl-5">
          <li>No fabricated scenes, statistics or provider support.</li>
          <li>Every result keeps a traceable link back to the origin catalogue.</li>
          <li>Partial provider failures are isolated and reported, not hidden.</li>
          <li>User data stays private: AOIs and jobs are scoped to the owning account.</li>
        </ul>
      </div>
    </PublicShell>
  );
}
