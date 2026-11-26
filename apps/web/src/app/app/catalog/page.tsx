"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { Badge, PageHeader, Select, Skeleton, TableShell } from "@/components/ui";
import { ErrorState, LoadingState } from "@/components/orbita/primitives";
import { SceneTable } from "@/components/workspace/scene-table";
import { errorMessage } from "@/lib/api";
import { usePublicCatalog, useSearch } from "@/lib/hooks";
import { formatNumber } from "@/lib/utils";

const CAPABILITIES = ["search", "preview", "download", "tiles"] as const;

export default function CatalogPage() {
  const catalog = usePublicCatalog();
  const search = useSearch();
  const [provider, setProvider] = useState("");
  const [family, setFamily] = useState("");

  const collections = useMemo(() => {
    const all = (catalog.data?.providers ?? []).flatMap((p) =>
      p.collections.map((collection) => ({
        ...collection,
        providerName: p.name,
        capabilityDownload: p.capabilities.download,
      })),
    );
    return all.filter(
      (collection) =>
        (!provider || collection.provider_id === provider) &&
        (!family || collection.data_family === family),
    );
  }, [catalog.data, provider, family]);

  const families = useMemo(
    () =>
      Array.from(
        new Set((catalog.data?.providers ?? []).flatMap((p) => p.collections.map((c) => c.data_family))),
      ).sort(),
    [catalog.data],
  );

  return (
    <>
      <PageHeader
        eyebrow="Catalog"
        title="Missions, sensors and collections"
        description="What the provider adapters actually register. A collection appearing here does not imply download access."
        actions={
          <div className="flex flex-wrap gap-2">
            <Select
              aria-label="Provider"
              value={provider}
              onChange={(event) => setProvider(event.target.value)}
              className="w-44"
            >
              <option value="">All providers</option>
              {catalog.data?.providers.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name}
                </option>
              ))}
            </Select>
            <Select
              aria-label="Data family"
              value={family}
              onChange={(event) => setFamily(event.target.value)}
              className="w-40"
            >
              <option value="">All families</option>
              {families.map((value) => (
                <option key={value} value={value}>
                  {value}
                </option>
              ))}
            </Select>
          </div>
        }
      />

      {catalog.isPending ? (
        <LoadingState label="Loading catalogue" rows={6} />
      ) : catalog.isError ? (
        <ErrorState title="Catalogue unavailable" message={errorMessage(catalog.error)} />
      ) : (
        <div className="space-y-6">
          <div className="grid gap-3 xl:grid-cols-[minmax(0,1fr)_320px]">
            <section aria-labelledby="collections-title">
              <div className="mb-2 flex items-end justify-between gap-3">
                <h2 id="collections-title" className="micro text-fg-2">
                  Collections
                </h2>
                <span className="micro text-fg-2">{formatNumber(collections.length)} shown</span>
              </div>
              <TableShell>
                <table className="table">
                  <caption className="sr-only">Registered collections per provider</caption>
                  <thead>
                    <tr>
                      <th scope="col">Collection</th>
                      <th scope="col">Provider</th>
                      <th scope="col">Mission</th>
                      <th scope="col">Sensor</th>
                      <th scope="col">GSD</th>
                      <th scope="col">Level</th>
                      <th scope="col">Access</th>
                    </tr>
                  </thead>
                  <tbody>
                    {collections.map((collection) => (
                      <tr key={`${collection.provider_id}-${collection.id}`}>
                        <td className="max-w-[260px]">
                          <span className="block truncate text-fg">{collection.title}</span>
                          <span className="block font-mono text-[0.65rem] text-fg-2">
                            {collection.external_id}
                          </span>
                        </td>
                        <td className="text-xs text-fg-2">{collection.providerName}</td>
                        <td className="text-xs text-fg-2">{collection.mission_name ?? "—"}</td>
                        <td className="text-xs text-fg-2">{collection.sensor_name ?? "—"}</td>
                        <td className="tabular text-xs text-fg-2">
                          {collection.gsd !== null ? `${collection.gsd} m` : "—"}
                        </td>
                        <td className="text-xs text-fg-2">{collection.processing_level ?? "—"}</td>
                        <td>
                          <Badge tone={collection.capabilityDownload ? "success" : "warning"}>
                            {collection.capabilityDownload ? "public download" : "provider portal"}
                          </Badge>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </TableShell>
            </section>

            <aside className="space-y-3" aria-label="Missions and providers">
              <section>
                <h2 className="micro mb-2 text-fg-2">Missions · {catalog.data?.missions.length ?? 0}</h2>
                <ul className="panel divide-y divide-line/60">
                  {catalog.data?.missions.map((mission) => (
                    <li key={mission.id} className="px-3 py-2 text-sm">
                      <p className="text-fg">{mission.name}</p>
                      <p className="micro mt-0.5 text-fg-2">
                        {mission.agency ?? "Agency not recorded"} · {mission.data_family}
                      </p>
                    </li>
                  ))}
                </ul>
              </section>

              <section>
                <h2 className="micro mb-2 text-fg-2">Providers</h2>
                <ul className="space-y-2">
                  {catalog.data?.providers.map((p) => (
                    <li key={p.id} className="panel px-3 py-2.5 text-sm">
                      <div className="flex items-center justify-between gap-2">
                        <span className="min-w-0 truncate text-fg">{p.name}</span>
                        <Badge tone={p.enabled ? "success" : "default"}>
                          {p.enabled ? "enabled" : "disabled"}
                        </Badge>
                      </div>
                      <p className="mt-1 text-xs leading-relaxed text-fg-2">{p.description}</p>
                      <p className="mt-1.5 flex flex-wrap gap-1">
                        {CAPABILITIES.filter((cap) => p.capabilities[cap]).map((cap) => (
                          <Badge key={cap}>{cap}</Badge>
                        ))}
                      </p>
                      <Link href="/app/explorer" className="link mt-2 inline-block text-xs">
                        Search this provider
                      </Link>
                    </li>
                  ))}
                </ul>
              </section>
            </aside>
          </div>

          <section aria-labelledby="scenes-title">
            <div className="mb-2 flex items-end justify-between gap-3">
              <h2 id="scenes-title" className="micro text-fg-2">
                Scenes from your last search
              </h2>
              {search.data ? (
                <span className="micro text-fg-2">{formatNumber(search.data.total)} total</span>
              ) : null}
            </div>
            {search.isPending ? (
              <Skeleton className="h-24 w-full" />
            ) : search.data ? (
              <SceneTable scenes={search.data.scenes} />
            ) : (
              <p className="panel px-3 py-6 text-center text-sm text-fg-2">
                No search results in this session.{" "}
                <Link href="/app/explorer" className="link">
                  Run a search
                </Link>{" "}
                to list scenes here.
              </p>
            )}
          </section>

          <p className="micro text-fg-2">
            Licences are listed per collection in the scene metadata.
          </p>
        </div>
      )}
    </>
  );
}
