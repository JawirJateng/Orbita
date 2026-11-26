import Link from "next/link";
import {
  ArrowRight,
  Database,
  Download,
  Layers,
  Map,
  ScanSearch,
  ShieldCheck,
} from "lucide-react";
import { HeroSection } from "@/components/orbita/hero-section";
import { PublicShell } from "@/components/orbita/site-footer";
import { SectionHeading } from "@/components/orbita/primitives";
import { ProviderStatus } from "@/components/workspace/provider-status";
import { enabledProviders, getPublicCatalog } from "@/lib/catalog-server";

const CAPABILITIES = [
  {
    icon: Map,
    title: "Map-first exploration",
    body: "Draw an area or enter a bounding box. Footprints from every enabled provider land on one MapLibre map.",
    href: "/app/explorer",
  },
  {
    icon: Layers,
    title: "Multi-provider catalog",
    body: "Sentinel, Landsat and community aerial collections, normalised into one searchable catalogue.",
    href: "/data-sources",
  },
  {
    icon: ScanSearch,
    title: "Raster analysis",
    body: "Spectral indices computed on cloud-optimised GeoTIFFs by HTTP range reads, with provenance kept.",
    href: "/documentation#analysis",
  },
  {
    icon: Download,
    title: "Queued downloads",
    body: "Clipped GeoTIFF or rendered PNG per job, with progress, cancel, retry and expiring links.",
    href: "/app/downloads",
  },
];

export default async function HomePage() {
  const catalog = await getPublicCatalog();
  const providers = enabledProviders(catalog);
  const collections = providers.reduce((sum, provider) => sum + provider.collections.length, 0);

  return (
    <PublicShell>
      <main className="flex-1">
        <HeroSection
          telemetry={{
            providerSummary: providers.length ? String(providers.length) : null,
            collectionCount: providers.length ? collections : null,
          }}
        />

        <section className="border-t border-line">
          <div className="mx-auto max-w-[1440px] px-5 py-20 sm:px-8">
            <SectionHeading
              eyebrow="Capabilities"
              title="Built for people who read the ground."
              description="Every panel reflects something the backend can actually do. Where a provider cannot serve a preview or a download, the interface says so instead of hiding it."
            />
            <ul className="mt-12 grid gap-px border border-line bg-line sm:grid-cols-2">
              {CAPABILITIES.map(({ icon: Icon, title, body, href }) => (
                <li key={title} className="bg-black">
                  <Link href={href} className="group flex h-full flex-col gap-3 p-6 transition-colors hover:bg-surface">
                    <Icon size={18} className="text-fg-2" aria-hidden="true" />
                    <p className="text-base font-medium text-fg">{title}</p>
                    <p className="prose-body text-sm">{body}</p>
                    <span className="mt-auto inline-flex items-center gap-1.5 pt-3 font-mono text-[0.6875rem] tracking-[0.14em] text-fg-2 uppercase group-hover:text-fg">
                      Open <ArrowRight size={12} aria-hidden="true" />
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </section>

        <section className="border-t border-line">
          <div className="mx-auto grid max-w-[1440px] gap-12 px-5 py-20 sm:px-8 lg:grid-cols-[38fr_62fr]">
            <div>
              <p className="eyebrow">Data providers</p>
              <h2 className="h2 mt-3">One catalogue, honest about each source.</h2>
              <p className="prose-body mt-4 text-sm">
                Search, item detail, preview, download and tiles are advertised per provider. Status
                values below come from the last catalogue health check stored by the API.
              </p>
              <Link href="/data-sources" className="link mt-5 inline-flex items-center gap-1.5 font-mono text-xs tracking-[0.1em] uppercase">
                All sources <ArrowRight size={12} aria-hidden="true" />
              </Link>
            </div>
            <div className="border border-line">
              {providers.length ? (
                <ul className="divide-y divide-line">
                  {providers.slice(0, 6).map((provider) => (
                    <li key={provider.id} className="flex flex-wrap items-center justify-between gap-3 px-5 py-4">
                      <div className="min-w-0">
                        <p className="text-sm text-fg">{provider.name}</p>
                        <p className="micro mt-1 text-fg-2">{provider.kind}</p>
                      </div>
                      <div className="flex items-center gap-4">
                        <span className="micro text-fg-2">{provider.collections.length} collections</span>
                        <ProviderStatus enabled={provider.enabled} lastStatus={provider.last_status} />
                      </div>
                    </li>
                  ))}
                </ul>
              ) : (
                <div className="flex items-center gap-3 px-5 py-8 text-sm text-fg-2">
                  <Database size={16} aria-hidden="true" />
                  Catalogue not reachable. Start the API to see provider status.
                </div>
              )}
            </div>
          </div>
        </section>

        <section className="border-t border-line">
          <div className="mx-auto flex max-w-[1440px] flex-wrap items-center justify-between gap-6 px-5 py-16 sm:px-8">
            <div className="max-w-xl">
              <ShieldCheck size={18} className="text-fg-2" aria-hidden="true" />
              <h2 className="h2 mt-4">Accounts are free. Downloads are metered.</h2>
              <p className="prose-body mt-3 text-sm">
                Sign up to draw areas of interest, run indices and queue downloads. Quotas and
                retention are enforced by the API.
              </p>
            </div>
            <Link href="/register" className="btn btn-primary px-5 py-3 font-mono text-[0.8125rem] tracking-[0.14em] uppercase">
              Create account
            </Link>
          </div>
        </section>
      </main>
    </PublicShell>
  );
}
