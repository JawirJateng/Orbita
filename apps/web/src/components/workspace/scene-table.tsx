"use client";

import Link from "next/link";
import { ArrowUpDown } from "lucide-react";
import { useMemo, useState } from "react";
import type { Scene } from "@/lib/types";
import { formatDate, formatNumber } from "@/lib/utils";
import { EmptyState } from "@/components/orbita/primitives";
import { TableShell } from "@/components/ui";

type SortKey = "datetime" | "cloud_cover" | "gsd";

/** Scan-friendly scene list for the catalog page (§10.2). */
export function SceneTable({ scenes }: { scenes: Scene[] }) {
  const [sort, setSort] = useState<SortKey>("datetime");
  const [asc, setAsc] = useState(false);

  const rows = useMemo(() => {
    const copy = [...scenes];
    copy.sort((a, b) => {
      const left = a[sort];
      const right = b[sort];
      if (left === null || left === undefined) return 1;
      if (right === null || right === undefined) return -1;
      const result = sort === "datetime" ? String(left).localeCompare(String(right)) : Number(left) - Number(right);
      return asc ? result : -result;
    });
    return copy;
  }, [scenes, sort, asc]);

  if (scenes.length === 0) {
    return <EmptyState title="No scenes in this result" description="Run a search from the explorer to populate the catalog." />;
  }

  const header = (key: SortKey, label: string) => (
    <th scope="col" aria-sort={sort === key ? (asc ? "ascending" : "descending") : "none"}>
      <button
        type="button"
        onClick={() => {
          if (sort === key) setAsc((value) => !value);
          else {
            setSort(key);
            setAsc(key === "datetime" ? false : true);
          }
        }}
        className="inline-flex items-center gap-1 uppercase hover:text-fg"
      >
        {label}
        <ArrowUpDown size={10} aria-hidden="true" />
      </button>
    </th>
  );

  return (
    <TableShell>
      <table className="table">
        <caption className="sr-only">Scenes from the current search, sortable by column</caption>
        <thead>
          <tr>
            <th scope="col">Scene</th>
            <th scope="col">Provider</th>
            {header("datetime", "Acquired")}
            {header("cloud_cover", "Cloud")}
            {header("gsd", "GSD")}
            <th scope="col">Actions</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((scene) => (
            <tr key={scene.id}>
              <td className="max-w-[280px] truncate font-medium text-fg">
                <Link href={`/app/scenes/${encodeURIComponent(scene.id)}`} className="hover:underline">
                  {scene.mission_name ?? scene.collection_title ?? scene.collection_id}
                </Link>
              </td>
              <td className="text-fg-2">{scene.provider_name}</td>
              <td className="tabular whitespace-nowrap text-fg-2">{formatDate(scene.datetime)}</td>
              <td className="tabular text-fg-2">
                {scene.cloud_cover !== null ? `${formatNumber(Math.round(scene.cloud_cover))}%` : "—"}
              </td>
              <td className="tabular text-fg-2">{scene.gsd !== null ? `${scene.gsd} m` : "—"}</td>
              <td className="whitespace-nowrap font-mono text-[0.6875rem] uppercase">
                {scene.item_capabilities.preview ? <span className="mr-2 text-fg-2">preview</span> : null}
                {scene.item_capabilities.download ? <span className="text-live">download</span> : null}
                {scene.available_indices.length ? <span className="ml-2 text-info">analysis</span> : null}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </TableShell>
  );
}
