"use client";

import { useState } from "react";
import { Badge, Input, PageHeader, TableShell } from "@/components/ui";
import { EmptyState, ErrorState, LoadingState } from "@/components/orbita/primitives";
import { errorMessage } from "@/lib/api";
import { useAdminLogs } from "@/lib/hooks";
import { formatDateTime } from "@/lib/utils";

export default function AdminLogsPage() {
  const [search, setSearch] = useState("");
  const [action, setAction] = useState("");
  const logs = useAdminLogs(action);
  const items = logs.data?.items ?? [];

  return (
    <>
      <PageHeader
        eyebrow="Logs"
        title="Audit log"
        description="Written by the API for authentication, admin changes, AOI, download and analysis events."
        actions={
          <form
            className="flex gap-2"
            onSubmit={(event) => {
              event.preventDefault();
              setAction(search.trim());
            }}
          >
            <label htmlFor="action-filter" className="sr-only">
              Filter by action
            </label>
            <Input
              id="action-filter"
              placeholder="e.g. auth.login"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              className="w-48 font-mono text-xs"
            />
            <button type="submit" className="btn btn-secondary btn-sm">
              Filter
            </button>
          </form>
        }
      />

      {logs.isPending ? (
        <LoadingState label="Loading audit entries" rows={8} />
      ) : logs.isError ? (
        <ErrorState title="Audit log unavailable" message={errorMessage(logs.error)} />
      ) : items.length === 0 ? (
        <EmptyState
          title="No audit entries"
          description={action ? `No entries match “${action}”.` : "Audit entries appear as soon as users act."}
        />
      ) : (
        <>
          <TableShell>
            <table className="table">
              <caption className="sr-only">Audit log entries, newest first</caption>
              <thead>
                <tr>
                  <th scope="col">When</th>
                  <th scope="col">Action</th>
                  <th scope="col">Actor</th>
                  <th scope="col">Target</th>
                  <th scope="col">Detail</th>
                  <th scope="col">IP</th>
                </tr>
              </thead>
              <tbody>
                {items.map((log) => (
                  <tr key={log.id}>
                    <td className="tabular whitespace-nowrap text-xs text-fg-2">{formatDateTime(log.created_at)}</td>
                    <td className="font-mono text-xs text-fg">{log.action}</td>
                    <td className="font-mono text-[0.65rem] text-fg-2">{log.actor_id?.slice(0, 8) ?? "system"}</td>
                    <td className="font-mono text-[0.65rem] text-fg-2">
                      {log.target_type ? `${log.target_type}:${log.target_id?.slice(0, 8) ?? "—"}` : "—"}
                    </td>
                    <td className="max-w-[240px] truncate font-mono text-[0.65rem] text-fg-2">
                      {log.detail ? JSON.stringify(log.detail) : "—"}
                    </td>
                    <td className="font-mono text-[0.65rem] text-fg-2">{log.ip_address ?? "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </TableShell>
          <p className="micro mt-3 text-fg-2">
            {items.length} of {logs.data?.total} entries
          </p>
        </>
      )}
    </>
  );
}
