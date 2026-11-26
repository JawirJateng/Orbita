"use client";

import Link from "next/link";
import { useState } from "react";
import { Badge, PageHeader, ProgressBar, Select, TableShell } from "@/components/ui";
import { EmptyState, ErrorState, LoadingState } from "@/components/orbita/primitives";
import { errorMessage } from "@/lib/api";
import { useAdminDownloads } from "@/lib/hooks";
import { formatBytes, formatDateTime, isActiveStatus, statusTone } from "@/lib/utils";

const STATUSES = ["", "queued", "downloading", "processing", "uploading", "completed", "failed", "cancelled", "expired"];

export default function AdminDownloadsPage() {
  const [status, setStatus] = useState("");
  const downloads = useAdminDownloads(status || undefined);
  const items = downloads.data?.items ?? [];

  return (
    <>
      <PageHeader
        eyebrow="Downloads"
        title="All download jobs"
        description="Platform-wide job monitor. Users only see their own jobs; this view is admin-only."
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

      {downloads.isPending ? (
        <LoadingState label="Loading download jobs" rows={6} />
      ) : downloads.isError ? (
        <ErrorState title="Jobs unavailable" message={errorMessage(downloads.error)} />
      ) : items.length === 0 ? (
        <EmptyState title="No jobs" description="Nothing has been queued yet, or the filter excludes everything." />
      ) : (
        <>
          <div className="mb-2 flex items-end justify-between gap-3">
            <h2 className="micro text-fg-2">Jobs</h2>
            <span className="micro text-fg-2">{items.length} shown</span>
          </div>
          <TableShell>
            <table className="table">
              <caption className="sr-only">All download jobs across users</caption>
              <thead>
                <tr>
                  <th scope="col">Job</th>
                  <th scope="col">User</th>
                  <th scope="col">Provider</th>
                  <th scope="col">Output</th>
                  <th scope="col">Status</th>
                  <th scope="col">Size</th>
                  <th scope="col">Created</th>
                </tr>
              </thead>
              <tbody>
                {items.map((job) => (
                  <tr key={job.id}>
                    <td className="font-mono text-[0.65rem] text-fg">{job.id.slice(0, 8)}</td>
                    <td className="font-mono text-[0.65rem] text-fg-2">{job.user_id.slice(0, 8)}</td>
                    <td className="text-xs text-fg-2">{job.provider_id}</td>
                    <td className="text-xs text-fg-2">{job.output_type}</td>
                    <td>
                      <Badge tone={statusTone(job.status)}>{job.status}</Badge>
                      {isActiveStatus(job.status) ? (
                        <div className="mt-1.5 w-20">
                          <ProgressBar value={job.progress} />
                        </div>
                      ) : null}
                    </td>
                    <td className="tabular text-xs text-fg-2">{formatBytes(job.file_size)}</td>
                    <td className="tabular text-xs text-fg-2">{formatDateTime(job.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </TableShell>
        </>
      )}

      <p className="micro mt-3 text-fg-2">
        Per-user history:{" "}
        <Link href="/admin/logs" className="link">
          audit logs
        </Link>
      </p>
    </>
  );
}
