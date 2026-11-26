"use client";

import { Download, RotateCcw, Trash2, X } from "lucide-react";
import { Badge, ProgressBar } from "@/components/ui";
import { SecondaryButton } from "@/components/orbita/primitives";
import { formatBytes, formatDateTime, isActiveStatus, statusTone } from "@/lib/utils";
import type { DownloadJob } from "@/lib/types";

/** One job in the download queue: status first, actions only where they apply. */
export function DownloadJobRow({
  job,
  onFile,
  onCancel,
  onRetry,
  onDelete,
  busy,
}: {
  job: DownloadJob;
  onFile: (id: string) => void;
  onCancel: (id: string) => void;
  onRetry: (id: string) => void;
  onDelete: (id: string) => void;
  busy?: boolean;
}) {
  const active = isActiveStatus(job.status);
  return (
    <li className="px-4 py-3" aria-label={`${job.file_name ?? job.asset_key}, ${job.status}`}>
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="truncate text-sm font-medium text-fg">{job.file_name ?? job.asset_key}</p>
          <p className="truncate font-mono text-[0.6875rem] text-fg-2">
            {job.provider_id} · {job.collection_id} · {job.output_type}
          </p>
          <p className="truncate font-mono text-[0.6875rem] text-fg-2">{job.scene_id}</p>
        </div>
        <div className="flex items-center gap-2">
          <Badge tone={statusTone(job.status)}>{job.status}</Badge>
          <span className="font-mono text-[0.6875rem] text-fg-2">
            {job.status === "completed" ? formatBytes(job.file_size) : `${job.progress}%`}
          </span>
        </div>
      </div>

      {active ? (
        <div className="mt-2 max-w-md">
          <ProgressBar value={job.progress} />
        </div>
      ) : null}

      {job.error_message ? (
        <p role="alert" className="mt-2 text-xs text-danger">
          {job.error_code ? `${job.error_code}: ` : ""}
          {job.error_message}
        </p>
      ) : null}

      <div className="mt-2 flex flex-wrap items-center gap-2">
        <span className="micro text-fg-2">Created {formatDateTime(job.created_at)}</span>
        {job.expires_at ? <span className="micro text-fg-2">Expires {formatDateTime(job.expires_at)}</span> : null}
        <div className="ml-auto flex items-center gap-1">
          {job.status === "completed" ? (
            <SecondaryButton size="sm" onClick={() => onFile(job.id)} disabled={busy}>
              <Download size={13} aria-hidden="true" /> Get file
            </SecondaryButton>
          ) : null}
          {active ? (
            <button
              type="button"
              className="btn btn-ghost btn-sm"
              onClick={() => onCancel(job.id)}
              disabled={busy}
              aria-label="Cancel download"
            >
              <X size={13} aria-hidden="true" />
            </button>
          ) : null}
          {["failed", "cancelled", "expired"].includes(job.status) ? (
            <button
              type="button"
              className="btn btn-ghost btn-sm"
              onClick={() => onRetry(job.id)}
              disabled={busy}
              aria-label="Retry download"
            >
              <RotateCcw size={13} aria-hidden="true" />
            </button>
          ) : null}
          {!active && job.status !== "completed" ? (
            <button
              type="button"
              className="btn btn-ghost btn-sm"
              onClick={() => onDelete(job.id)}
              disabled={busy}
              aria-label="Delete download job"
            >
              <Trash2 size={13} aria-hidden="true" />
            </button>
          ) : null}
        </div>
      </div>
    </li>
  );
}
