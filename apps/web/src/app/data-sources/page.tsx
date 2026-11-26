import type { Metadata } from "next";
import { PublicShell } from "@/components/public-shell";
import { Alert, Badge } from "@/components/ui";
import type { PublicCatalog } from "@/lib/types";
import { API_URL } from "@/lib/utils";

// On the server, prefer the in-cluster URL so the page works behind a container network.
const CATALOG_URL = (typeof window === "undefined" ? process.env.API_URL : undefined) ?? API_URL;

export const metadata: Metadata = { title: "Data Sources" };

// Rendered per request: the catalog URL differs between build (browser) and runtime (in-cluster API).
export const dynamic = "force-dynamic";

async function loadCatalog(): Promise<PublicCatalog | null> {
  try {
    const response = await fetch(`${CATALOG_URL}/api/v1/public/catalog`, { cache: "no-store" });
    if (!response.ok) return null;
    return (await response.json()) as PublicCatalog;
  } catch {
    return null;
  }
}

export default async function DataSourcesPage() {
  const catalog = await loadCatalog();

  return (
    <PublicShell>
      <p className="eyebrow mb-3">Data Sources</p>
      <h1 className="text-3xl font-semibold tracking-tight">Providers, missions and access</h1>
      <p className="mt-3 max-w-2xl text-sm text-fg-2">
        This page reads the live provider registry. Capability flags are exactly what each adapter
        implements, and missions appear only when a registered collection references them.
      </p>

      {!catalog ? (
        <div className="mt-8">
          <Alert tone="warning" title="Catalog unavailable">
            The API did not respond. Start the backend, or check the configured NEXT_PUBLIC_API_URL.
          </Alert>
        </div>
      ) : (
        <>
          <div className="mt-8 space-y-4">
            {catalog.providers.map((provider) => (
              <article key={provider.id} className="panel">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h2 className="text-base font-semibold">{provider.name}</h2>
                  <div className="flex flex-wrap gap-1.5">
                    <Badge tone={provider.enabled ? "success" : "default"}>
                      {provider.enabled ? "enabled" : "disabled"}
                    </Badge>
                    {(["search", "item_detail", "preview", "download", "tiles"] as const)
                      .filter((capability) => provider.capabilities[capability])
                      .map((capability) => (
                        <Badge key={capability} tone="accent">
                          {capability.replace("_", " ")}
                        </Badge>
                      ))}
                    {provider.capabilities.requires_auth_for_download ? (
                      <Badge tone="warning">download needs credentials</Badge>
                    ) : null}
                  </div>
                </div>
                <p className="mt-2 text-sm text-fg-2">{provider.description}</p>
                {provider.capabilities.notes ? (
                  <p className="mt-1.5 text-xs text-fg-2">{provider.capabilities.notes}</p>
                ) : null}
                {provider.collections.length > 0 ? (
                  <ul className="mt-3 flex flex-wrap gap-1.5">
                    {provider.collections.map((collection) => (
                      <li key={collection.id}>
                        <Badge title={collection.external_id}>
                          {collection.title}
                          {collection.gsd !== null ? ` · ${collection.gsd} m` : ""}
                        </Badge>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="mt-2 text-xs text-fg-2">No collections registered for this provider.</p>
                )}
                <p className="mt-3 flex gap-4 text-xs">
                  <a className="link" href={provider.homepage_url} target="_blank" rel="noreferrer">
                    Provider site
                  </a>
                  <a className="link" href={provider.docs_url} target="_blank" rel="noreferrer">
                    Documentation
                  </a>
                </p>
              </article>
            ))}
          </div>

          <section className="mt-10">
            <h2 className="text-sm font-semibold">Missions</h2>
            <ul className="mt-3 grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
              {catalog.missions.map((mission) => (
                <li key={mission.id} className="panel text-sm">
                  <p className="font-medium">{mission.name}</p>
                  <p className="text-xs text-fg-2">
                    {mission.agency ?? "Agency not recorded"} · {mission.data_family}
                  </p>
                </li>
              ))}
            </ul>
          </section>
        </>
      )}
    </PublicShell>
  );
}
