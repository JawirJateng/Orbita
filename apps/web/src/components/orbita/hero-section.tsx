"use client";

import Link from "next/link";
import { PrimaryButton, TelemetryLabel } from "./primitives";
import { OrbitalGrid } from "./orbital-grid";
import { SatelliteHeroVisual } from "./satellite-hero-visual";

export type HeroTelemetry = {
  providerSummary: string | null;
  collectionCount: number | null;
};

export function HeroSection({ telemetry }: { telemetry: HeroTelemetry }) {
  return (
    <section className="relative isolate min-h-[clamp(24rem,52svh,32rem)] overflow-hidden">
      <OrbitalGrid lines={false} />

      {/* Hero photograph fills the whole hero. Its background is transparent, so the page
          HUD grid and the SENTINEL-2C callout baked into the file sit over it. */}
      <div className="absolute inset-0 lg:top-[-22%] lg:bottom-0 lg:left-[36%] lg:right-[-2%]">
        <SatelliteHeroVisual />
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 bg-gradient-to-t from-void/75 via-transparent to-transparent"
        />
      </div>

      <div className="relative mx-auto grid min-h-[clamp(24rem,52svh,32rem)] w-full max-w-[1440px] grid-cols-1 items-center px-5 pt-16 pb-[13rem] sm:px-8 sm:pb-20">
        <div className="relative z-10 max-w-[46rem] lg:translate-y-10">
          <p className="eyebrow">ORBITA / Earth Observation Platform</p>
          <h1 className="display mt-5 text-balance">God&apos;s Eye for Satellite Intelligence.</h1>
          <p className="subhead mt-6 max-w-[38rem] text-base text-fg-2">
            Multi-source Earth observation data for monitoring, analysis, and understanding changes
            on our planet. Search, visualize, process, and download satellite data from global
            providers.
          </p>

          <div className="mt-9 flex flex-wrap items-center gap-3">
            <Link href="/app/explorer">
              <PrimaryButton className="px-6 py-3 font-mono text-[0.8125rem] tracking-[0.14em] uppercase">
                [ Launch Explorer → ]
              </PrimaryButton>
            </Link>
          </div>

          <dl className="mt-10 flex flex-wrap items-start gap-x-8 gap-y-4 sm:gap-x-10">
            {telemetry.providerSummary ? (
              <TelemetryLabel label="Providers" value={telemetry.providerSummary} />
            ) : null}
            {telemetry.collectionCount !== null ? (
              <TelemetryLabel label="Collections" value={telemetry.collectionCount} />
            ) : null}
          </dl>
        </div>
      </div>
    </section>
  );
}
