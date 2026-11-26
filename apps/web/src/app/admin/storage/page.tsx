"use client";

import Link from "next/link";
import { PageHeader } from "@/components/ui";
import { ErrorState, LoadingState } from "@/components/orbita/primitives";
import { MetadataPanel } from "@/components/workspace/metadata-panel";
import { errorMessage } from "@/lib/api";
import { useAdminStorage } from "@/lib/hooks";
import { formatBytes, formatNumber } from "@/lib/utils";

export default function AdminStoragePage() {
  const storage = useAdminStorage();

  return (
    <>
      <PageHeader
        eyebrow="Storage"
        title="Object storage usage"
        description="Sums completed download and analysis outputs recorded in the database. Orphaned objects are not included."
      />

      {storage.isPending ? (
        <LoadingState label="Loading storage usage" rows={3} />
      ) : storage.isError ? (
        <ErrorState title="Storage unavailable" message={errorMessage(storage.error)} />
      ) : (
        <div className="grid items-start gap-3 lg:grid-cols-[minmax(0,1fr)_320px]">
          <dl className="grid grid-cols-1 gap-px border border-line bg-line sm:grid-cols-3">
            <div className="bg-surface px-4 py-3">
              <dt className="micro text-fg-2">Backend</dt>
              <dd className="tabular mt-1 text-lg text-fg">{storage.data.backend}</dd>
            </div>
            <div className="bg-surface px-4 py-3">
              <dt className="micro text-fg-2">Downloaded files</dt>
              <dd className="tabular mt-1 text-2xl text-fg">{formatNumber(storage.data.stored_downloads)}</dd>
              <dd className="micro mt-0.5 text-fg-2">{formatBytes(storage.data.stored_download_bytes)}</dd>
            </div>
            <div className="bg-surface px-4 py-3">
              <dt className="micro text-fg-2">Analysis outputs</dt>
              <dd className="tabular mt-1 text-2xl text-fg">{formatNumber(storage.data.stored_analysis)}</dd>
              <dd className="micro mt-0.5 text-fg-2">{formatBytes(storage.data.stored_analysis_bytes)}</dd>
            </div>
          </dl>

          <aside className="space-y-3">
            <MetadataPanel
              title="Totals"
              rows={[
                { label: "Total stored", value: formatBytes(storage.data.total_bytes) },
                { label: "Downloads", value: formatBytes(storage.data.stored_download_bytes) },
                { label: "Analysis", value: formatBytes(storage.data.stored_analysis_bytes) },
                { label: "Backend", value: storage.data.backend },
              ]}
            />
            <p className="panel p-3 text-xs leading-relaxed text-fg-2">
              Set <code className="font-mono text-fg">STORAGE_BACKEND=s3</code> with bucket credentials for
              production. Local disk is for development only; the API refuses local storage in production.
            </p>
            <Link href="/admin" className="btn btn-secondary btn-sm w-full">
              Back to overview
            </Link>
          </aside>
        </div>
      )}
    </>
  );
}
