import Link from "next/link";
import type { Metadata } from "next";
import { RegisterForm } from "@/components/register-form";

export const metadata: Metadata = { title: "Create account" };

export default function RegisterPage() {
  return (
    <div className="grid min-h-screen lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)]">
      <main className="order-2 flex items-center justify-center px-5 py-14 sm:px-10 lg:order-1">
        <div className="w-full max-w-sm">
          <Link href="/" className="mb-10 inline-block font-mono text-[0.8125rem] font-semibold tracking-[0.28em] lg:hidden">
            ORBITA
          </Link>
          <RegisterForm />
        </div>
      </main>
      <aside className="relative order-1 hidden overflow-hidden border-l border-line bg-void lg:order-2 lg:block">
        <div aria-hidden="true" className="grid-lines grid-fade absolute inset-0 opacity-60" />
        <div className="relative flex h-full flex-col justify-between p-12">
          <p className="micro text-fg-2">Access tiers</p>
          <dl className="space-y-6">
            {[
              ["Explorer", "Search footprints, inspect scene metadata, preview imagery."],
              ["Analysis", "Run spectral indices on cloud-optimised GeoTIFFs."],
              ["Downloads", "Queue clipped GeoTIFF or rendered PNG with daily quotas."],
            ].map(([term, description]) => (
              <div key={term} className="border-l border-line pl-4">
                <dt className="font-mono text-xs tracking-[0.14em] text-fg uppercase">{term}</dt>
                <dd className="prose-body mt-1 text-sm">{description}</dd>
              </div>
            ))}
          </dl>
          <p className="micro text-fg-2">Providers keep their own licences and access rules.</p>
        </div>
      </aside>
    </div>
  );
}
