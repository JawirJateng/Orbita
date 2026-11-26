"use client";

import Link from "next/link";
import { PageHeader } from "@/components/ui";
import { EmptyState, ErrorState, LoadingState } from "@/components/orbita/primitives";
import { ProviderStatus } from "@/components/workspace/provider-status";
import { MetadataPanel } from "@/components/workspace/metadata-panel";
import { errorMessage } from "@/lib/api";
import { useAdminOverview } from "@/lib/hooks";
import { formatBytes, formatDateTime } from "@/lib/utils";

export default function AdminOverviewPage() {
  const overview = useAdminOverview();

  return (
    <>
      <PageHeader
        eyebrow="Administration"
        title="Platform overview"
        description="Counts come from the database, not from cached marketing figures."
      />

      {overview.isPending ? (
        <LoadingState label="Loading overview" rows={4} />
      ) : overview.isError ? (
        <ErrorState title="Overview unavailable" message={errorMessage(overview.error)} />
      ) : (
        <>
          <dl className="grid grid-cols-2 gap-px border border-line bg-line lg:grid-cols-4">
            {[
              { label: "Users", value: overview.data.counts.users, hint: `${overview.data.counts.active_users} active` },
              {
                label: "Downloads",
                value: overview.data.counts.downloads,
                hint: `${overview.data.counts.downloads_today} last 24h`,
              },
              {
                label: "Analysis jobs",
                value: overview.data.counts.analysis_jobs,
                hint: `${overview.data.counts.analysis_today} last 24h`,
              },
              {
                label: "Providers",
                value: `${overview.data.counts.providers_enabled}/${overview.data.counts.providers_configured}`,
                hint: "enabled / registered",
              },
            ].map((stat) => (
              <div key={stat.label} className="bg-surface px-4 py-3">
                <dt className="micro text-fg-2">{stat.label}</dt>
                <dd className="tabular mt-1 text-2xl text-fg">{stat.value}</dd>
                <dd className="micro mt-0.5 text-fg-2">{stat.hint}</dd>
              </div>
            ))}
          </dl>

          <div className="mt-3 grid gap-3 lg:grid-cols-[minmax(0,1fr)_320px]">
            <section className="panel" aria-labelledby="admin-providers-title">
              <header className="flex items-center justify-between border-b border-line px-3 py-2">
                <h2 id="admin-providers-title" className="micro text-fg-2">
                  Provider status
                </h2>
                <Link href="/admin/providers" className="micro text-fg-2 hover:text-fg">
                  Manage
                </Link>
              </header>
              <ul className="divide-y divide-line/60">
                {overview.data.providers.map((provider) => (
                  <li key={provider.id} className="flex items-center justify-between gap-3 px-3 py-2 text-sm">
                    <span className="min-w-0">
                      <span className="block truncate text-fg">{provider.name}</span>
                      <span className="micro text-fg-2">
                        {provider.last_checked_at ? `checked ${formatDateTime(provider.last_checked_at)}` : "never checked"}
                      </span>
                    </span>
                    <ProviderStatus enabled={provider.enabled} lastStatus={provider.last_status} />
                  </li>
                ))}
              </ul>
            </section>

            <aside className="space-y-3">
              <MetadataPanel
                title="Storage"
                rows={[
                  { label: "Backend", value: overview.data.storage.backend },
                  {
                    label: "Downloads",
                    value: `${overview.data.storage.stored_downloads} · ${formatBytes(overview.data.storage.stored_download_bytes)}`,
                  },
                  {
                    label: "Analysis",
                    value: `${overview.data.storage.stored_analysis} · ${formatBytes(overview.data.storage.stored_analysis_bytes)}`,
                  },
                  { label: "Total", value: formatBytes(overview.data.storage.total_bytes) },
                ]}
              />
              <Link href="/admin/storage" className="btn btn-secondary btn-sm w-full">
                Storage detail
              </Link>
            </aside>
          </div>

          {overview.data.counts.downloads === 0 && overview.data.counts.analysis_jobs === 0 ? (
            <div className="mt-3">
              <EmptyState
                title="No jobs recorded yet"
                description="Usage charts stay empty until real download or analysis jobs exist."
              />
            </div>
          ) : null}
        </>
      )}
    </>
  );
}
