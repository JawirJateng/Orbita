"use client";

import { useState } from "react";
import { Badge, PageHeader, TableShell } from "@/components/ui";
import { EmptyState, ErrorState, LoadingState } from "@/components/orbita/primitives";
import { ProviderStatus } from "@/components/workspace/provider-status";
import { errorMessage } from "@/lib/api";
import { useAdminProviderUpdate, useAdminProviders, useProviderHealth } from "@/lib/hooks";
import { formatDateTime } from "@/lib/utils";
import { API_URL } from "@/lib/utils";

const CAPABILITIES = ["search", "detail", "preview", "download", "tiles"] as const;

export default function AdminProvidersPage() {
  const providers = useAdminProviders();
  const update = useAdminProviderUpdate();
  const health = useProviderHealth();
  const [healthDetail, setHealthDetail] = useState(false);

  return (
    <>
      <PageHeader
        eyebrow="Providers"
        title="Provider configuration"
        description="Toggling a provider disables it for search immediately. Capabilities are defined by adapter code and are not editable."
      />

      {update.isError ? <ErrorState title="Update failed" message={errorMessage(update.error)} /> : null}
      {health.isError ? <ErrorState title="Health check failed" message={errorMessage(health.error)} /> : null}

      {providers.isPending ? (
        <LoadingState label="Loading providers" rows={6} />
      ) : providers.isError ? (
        <ErrorState title="Providers unavailable" message={errorMessage(providers.error)} />
      ) : (
        <TableShell>
          <table className="table">
            <caption className="sr-only">Registered providers, capabilities and controls</caption>
            <thead>
              <tr>
                <th scope="col">Provider</th>
                <th scope="col">Capabilities</th>
                <th scope="col">Collections</th>
                <th scope="col">Status</th>
                <th scope="col">Last check</th>
                <th scope="col" className="text-right">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody>
              {providers.data?.map((provider) => {
                const flags = {
                  search: provider.capabilities.search,
                  detail: provider.capabilities.item_detail,
                  preview: provider.capabilities.preview,
                  download: provider.capabilities.download,
                  tiles: provider.capabilities.tiles,
                };
                return (
                  <tr key={provider.id}>
                    <td>
                      <span className="block text-fg">{provider.name}</span>
                      <span className="block font-mono text-[0.65rem] text-fg-2">{provider.id}</span>
                    </td>
                    <td>
                      <div className="flex flex-wrap gap-1">
                        {CAPABILITIES.map((name) => (
                          <Badge key={name} tone={flags[name] ? "success" : "default"}>
                            <span className={flags[name] ? undefined : "line-through opacity-60"}>{name}</span>
                          </Badge>
                        ))}
                      </div>
                    </td>
                    {/* Admin list endpoint does not hydrate collections; count lives in the catalogue. */}
                    <td className="tabular text-xs text-fg-2" title="See catalog for collection counts">
                      —
                    </td>
                    <td>
                      <ProviderStatus enabled={provider.enabled} lastStatus={provider.last_status} />
                    </td>
                    <td className="tabular text-xs text-fg-2">{formatDateTime(provider.last_checked_at)}</td>
                    <td>
                      <div className="flex flex-wrap justify-end gap-1">
                        <button
                          type="button"
                          className="btn btn-ghost btn-sm"
                          onClick={() => health.mutate(provider.id)}
                          disabled={health.isPending}
                        >
                          Check health
                        </button>
                        <button
                          type="button"
                          className={`btn btn-sm ${provider.enabled ? "btn-danger" : "btn-secondary"}`}
                          onClick={() => update.mutate({ id: provider.id, enabled: !provider.enabled })}
                          disabled={update.isPending}
                        >
                          {provider.enabled ? "Disable" : "Enable"}
                        </button>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </TableShell>
      )}

      {health.data ? (
        <section className="panel mt-3 px-3 py-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <p className="micro text-fg-2">
              <span className="text-fg">{health.data.provider_id}</span> · {health.data.status} ·{" "}
              {health.data.latency_ms} ms
            </p>
            <button type="button" className="btn btn-ghost btn-sm" onClick={() => setHealthDetail((v) => !v)}>
              {healthDetail ? "Hide detail" : "Show detail"}
            </button>
          </div>
          {healthDetail ? (
            <pre className="scroll-thin mt-2 max-h-48 overflow-auto font-mono text-[0.65rem] text-fg-2">
              {JSON.stringify(health.data.detail, null, 2)}
            </pre>
          ) : null}
        </section>
      ) : null}

      <p className="micro mt-3 text-fg-2">
        OpenAPI:{" "}
        <a className="link" href={`${API_URL}/docs`} target="_blank" rel="noreferrer">
          {API_URL}/docs
        </a>
      </p>
    </>
  );
}
