"use client";

import { useState } from "react";
import { PageHeader, Select } from "@/components/ui";
import { EmptyState, ErrorState, LoadingState } from "@/components/orbita/primitives";
import { MetadataPanel } from "@/components/workspace/metadata-panel";
import { errorMessage } from "@/lib/api";
import { useAdminUsage } from "@/lib/hooks";
import { formatNumber } from "@/lib/utils";

const RANGES = [7, 14, 30, 60, 90];

export default function AdminUsagePage() {
  const [days, setDays] = useState(14);
  const usage = useAdminUsage(days);
  const points = usage.data ?? [];
  const max = Math.max(1, ...points.map((point) => Math.max(point.downloads, point.analysis)));
  const totals = points.reduce(
    (sum, point) => ({ downloads: sum.downloads + point.downloads, analysis: sum.analysis + point.analysis }),
    { downloads: 0, analysis: 0 },
  );
  const empty = points.every((point) => point.downloads === 0 && point.analysis === 0);

  return (
    <>
      <PageHeader
        eyebrow="Usage"
        title="Platform activity"
        description="Daily counts from the database. No extrapolation or synthetic series."
        actions={
          <Select
            aria-label="Range"
            value={days}
            onChange={(event) => setDays(Number(event.target.value))}
            className="w-32"
          >
            {RANGES.map((value) => (
              <option key={value} value={value}>
                {value} days
              </option>
            ))}
          </Select>
        }
      />

      {usage.isPending ? (
        <LoadingState label="Loading usage" rows={4} />
      ) : usage.isError ? (
        <ErrorState title="Usage unavailable" message={errorMessage(usage.error)} />
      ) : empty ? (
        <EmptyState
          title="No activity in this range"
          description="Bars appear once download or analysis jobs are created."
        />
      ) : (
        <div className="grid gap-3 lg:grid-cols-[minmax(0,1fr)_280px]">
          <section className="panel p-3" aria-labelledby="usage-chart-title">
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <h2 id="usage-chart-title" className="micro text-fg-2">
                Daily jobs · last {days} days
              </h2>
              <div className="flex gap-4 font-mono text-[0.625rem] uppercase tracking-[0.12em] text-fg-2">
                <span className="flex items-center gap-1.5">
                  <span className="inline-block h-2 w-3 bg-info" aria-hidden="true" /> Downloads
                </span>
                <span className="flex items-center gap-1.5">
                  <span className="inline-block h-2 w-3 bg-fg" aria-hidden="true" /> Analysis
                </span>
              </div>
            </div>
            <div className="scroll-thin flex h-56 items-end gap-1 overflow-x-auto">
              {points.map((point) => (
                <div key={point.day} className="flex min-w-5 flex-1 flex-col items-center gap-1">
                  <div className="flex h-44 w-full items-end justify-center gap-0.5">
                    <div
                      className="w-1/2 bg-info"
                      style={{ height: `${(point.downloads / max) * 100}%`, minHeight: point.downloads ? 2 : 0 }}
                      title={`${point.downloads} downloads`}
                    />
                    <div
                      className="w-1/2 bg-fg"
                      style={{ height: `${(point.analysis / max) * 100}%`, minHeight: point.analysis ? 2 : 0 }}
                      title={`${point.analysis} analysis jobs`}
                    />
                  </div>
                  <span className="w-full -rotate-45 whitespace-nowrap text-center font-mono text-[0.55rem] text-fg-2">
                    {point.day.slice(5)}
                  </span>
                </div>
              ))}
            </div>
            <p className="micro mt-2 text-fg-2">Peak value in range: {max}</p>
          </section>

          <aside>
            <MetadataPanel
              title="Range totals"
              rows={[
                { label: "Days", value: days },
                { label: "Downloads", value: formatNumber(totals.downloads) },
                { label: "Analysis", value: formatNumber(totals.analysis) },
                { label: "Peak / day", value: max },
              ]}
            />
          </aside>
        </div>
      )}
    </>
  );
}
