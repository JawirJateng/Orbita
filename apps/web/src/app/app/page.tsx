"use client";

import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { Alert, Badge, PageHeader, Skeleton, Stat } from "@/components/ui";
import { EmptyState, ErrorState } from "@/components/ui";
import { PrimaryButton } from "@/components/orbita/primitives";
import { ProviderStatus } from "@/components/workspace/provider-status";
import { useAois, useDownloads, useProviders } from "@/lib/hooks";
import { errorMessage } from "@/lib/api";
import { formatDateTime, isActiveStatus, statusTone } from "@/lib/utils";

export default function DashboardPage() {
  const providers = useProviders();
  const downloads = useDownloads();
  const aois = useAois();

  const allProviders = providers.data ?? [];
  const enabled = allProviders.filter((provider) => provider.enabled);
  const activeDownloads =
    downloads.data?.items.filter((job) => isActiveStatus(job.status)).length ?? 0;
  const recent = downloads.data?.items.slice(0, 5) ?? [];

  return (
    <>
      <PageHeader
        eyebrow="Workspace"
        title="Mission overview"
        description="Account state, provider availability and queue depth for this session."
        actions={
          <Link href="/app/explorer">
            <PrimaryButton>
              Open explorer <ArrowRight size={14} aria-hidden="true" />
            </PrimaryButton>
          </Link>
        }
      />

      <div className="grid gap-3 sm:grid-cols-3">
        <Stat
          label="Providers enabled"
          value={
            providers.isPending ? (
              <Skeleton className="h-7 w-14" />
            ) : (
              <>
                {enabled.length}
                <span className="text-sm text-fg-2"> / {allProviders.length}</span>
              </>
            )
          }
          hint="Catalogue rows with enabled = true"
        />
        <Stat
          label="Saved AOIs"
          value={aois.isPending ? <Skeleton className="h-7 w-14" /> : (aois.data?.length ?? 0)}
          hint="Stored on your account"
        />
        <Stat
          label="Active downloads"
          value={downloads.isPending ? <Skeleton className="h-7 w-14" /> : activeDownloads}
          hint="Queued, running or uploading"
        />
      </div>

      <div className="mt-4 grid gap-3 lg:grid-cols-2">
        <section aria-labelledby="recent-downloads">
          <h2 id="recent-downloads" className="micro mb-2 text-fg-2">
            Recent downloads
          </h2>
          {downloads.isError ? (
            <ErrorState title="Downloads unavailable" message={errorMessage(downloads.error)} />
          ) : downloads.isPending ? (
            <Skeleton className="h-40 w-full" />
          ) : recent.length === 0 ? (
            <EmptyState
              title="No downloads yet"
              description="Jobs appear here after you request an asset from the explorer or a scene page."
              action={
                <Link href="/app/explorer" className="link font-mono text-xs uppercase tracking-[0.12em]">
                  Open explorer
                </Link>
              }
            />
          ) : (
            <ul className="panel divide-y divide-line/60">
              {recent.map((job) => (
                <li key={job.id} className="flex items-center justify-between gap-3 px-3 py-2.5 text-sm">
                  <span className="min-w-0">
                    <span className="block truncate text-fg">{job.file_name ?? job.asset_key}</span>
                    <span className="micro text-fg-2">
                      {job.provider_id} · {formatDateTime(job.created_at)}
                    </span>
                  </span>
                  <Badge tone={statusTone(job.status)}>{job.status}</Badge>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section aria-labelledby="provider-state">
          <h2 id="provider-state" className="micro mb-2 text-fg-2">
            Provider state
          </h2>
          {providers.isError ? (
            <ErrorState title="Providers unavailable" message={errorMessage(providers.error)} />
          ) : providers.isPending ? (
            <Skeleton className="h-40 w-full" />
          ) : (
            <ul className="panel divide-y divide-line/60">
              {allProviders.map((provider) => (
                <li key={provider.id} className="flex items-center justify-between gap-3 px-3 py-2.5 text-sm">
                  <span className="min-w-0">
                    <span className="block truncate text-fg">{provider.name}</span>
                    <span className="micro text-fg-2">
                      {[
                        provider.capabilities.search && "search",
                        provider.capabilities.preview && "preview",
                        provider.capabilities.download && "download",
                        provider.capabilities.tiles && "tiles",
                      ]
                        .filter(Boolean)
                        .join(" · ") || "no public capabilities"}
                    </span>
                  </span>
                  <ProviderStatus enabled={provider.enabled} lastStatus={provider.last_status} />
                </li>
              ))}
            </ul>
          )}
          <div className="mt-2">
            <Alert tone="default" title="Status source">
              Values come from the last stored catalogue health check, not a live probe.
            </Alert>
          </div>
        </section>
      </div>
    </>
  );
}
