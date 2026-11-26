"use client";

import { useState } from "react";
import { Alert, EmptyState, LoadingState, PageHeader, Select } from "@/components/ui";
import { ErrorState } from "@/components/orbita/primitives";
import { DownloadJobRow } from "@/components/workspace/download-job-row";
import { errorMessage } from "@/lib/api";
import { useDownloadActions, useDownloads } from "@/lib/hooks";

const STATUSES = ["", "queued", "downloading", "processing", "uploading", "completed", "failed", "cancelled", "expired"];

export default function DownloadsPage() {
  const [status, setStatus] = useState("");
  const downloads = useDownloads(status || undefined);
  const actions = useDownloadActions();
  const [notice, setNotice] = useState<string | null>(null);

  async function openFile(id: string) {
    const file = await actions.file.mutateAsync(id);
    window.open(file.url, "_blank", "noopener");
  }

  const items = downloads.data?.items ?? [];
  const busy =
    actions.cancel.isPending || actions.retry.isPending || actions.remove.isPending || actions.file.isPending;

  return (
    <>
      <PageHeader
        eyebrow="Downloads"
        title="Download queue"
        description="Every job records which provider asset it fetched, its output format and where the file is stored. Links are signed and expire."
        actions={
          <Select
            aria-label="Filter by status"
            value={status}
            onChange={(event) => setStatus(event.target.value)}
            className="w-40"
          >
            {STATUSES.map((value) => (
              <option key={value || "all"} value={value}>
                {value || "All statuses"}
              </option>
            ))}
          </Select>
        }
      />

      <div className="space-y-3">
        {actions.file.isError ? <Alert tone="danger">{errorMessage(actions.file.error)}</Alert> : null}
        {notice ? <Alert tone="success">{notice}</Alert> : null}
        {downloads.isError ? <ErrorState title="Downloads unavailable" message={errorMessage(downloads.error)} /> : null}

        {downloads.isPending ? (
          <LoadingState label="Loading download jobs" rows={4} />
        ) : items.length === 0 ? (
          <EmptyState
            title="No download jobs"
            description="Request an asset from a scene page. Only assets marked publicly downloadable can be queued."
          />
        ) : (
          <ul className="divide-y divide-line border border-line bg-surface">
            {items.map((job) => (
              <DownloadJobRow
                key={job.id}
                job={job}
                busy={busy}
                onFile={openFile}
                onCancel={(id) => actions.cancel.mutate(id)}
                onRetry={(id) => actions.retry.mutate(id)}
                onDelete={(id) => actions.remove.mutate(id, { onSuccess: () => setNotice("Job deleted.") })}
              />
            ))}
          </ul>
        )}
        {downloads.data ? (
          <p className="micro text-fg-2">
            {items.length} of {downloads.data.total} jobs · page {downloads.data.page}
          </p>
        ) : null}
      </div>
    </>
  );
}
