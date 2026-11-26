"use client";

import { Pencil, Trash2 } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { Alert, Button, Field, PageHeader, TableShell } from "@/components/ui";
import { EmptyState, ErrorState, LoadingState } from "@/components/orbita/primitives";
import { MetadataPanel } from "@/components/workspace/metadata-panel";
import { errorMessage } from "@/lib/api";
import { useAois, useCreateAoi, useDeleteAoi, useRenameAoi } from "@/lib/hooks";
import { formatArea, formatDate } from "@/lib/utils";

export default function WorkspacePage() {
  const aois = useAois();
  const remove = useDeleteAoi();
  const rename = useRenameAoi();
  const [editing, setEditing] = useState<{ id: string; name: string } | null>(null);

  function saveRename() {
    if (!editing || !editing.name.trim()) return;
    rename.mutate({ id: editing.id, name: editing.name.trim() }, { onSuccess: () => setEditing(null) });
  }

  const items = aois.data ?? [];

  return (
    <>
      <PageHeader
        eyebrow="Workspace"
        title="Saved areas of interest"
        description="AOIs are validated server-side (geometry validity, vertex count, area limit) and reused as explorer search areas."
        actions={
          <Link href="/app/explorer" className="btn btn-secondary btn-sm">
            Draw in explorer
          </Link>
        }
      />

      <div className="grid gap-3 xl:grid-cols-[minmax(0,1fr)_320px]">
        <section className="min-w-0" aria-labelledby="aoi-list-title">
          <div className="mb-2 flex items-end justify-between gap-3">
            <h2 id="aoi-list-title" className="micro text-fg-2">
              Stored AOIs
            </h2>
            <span className="micro text-fg-2">{items.length} total</span>
          </div>

          {remove.isError ? <Alert tone="danger">{errorMessage(remove.error)}</Alert> : null}
          {rename.isError ? <Alert tone="danger">{errorMessage(rename.error)}</Alert> : null}

          {aois.isPending ? (
            <LoadingState label="Loading areas of interest" rows={4} />
          ) : aois.isError ? (
            <ErrorState title="AOIs unavailable" message={errorMessage(aois.error)} />
          ) : items.length === 0 ? (
            <EmptyState
              title="No saved AOIs"
              description="Draw an area in the explorer to create one. This page lists exactly what your account has stored."
            />
          ) : (
            <TableShell>
              <table className="table">
                <caption className="sr-only">Areas of interest stored on your account</caption>
                <thead>
                  <tr>
                    <th scope="col">Name</th>
                    <th scope="col">Area</th>
                    <th scope="col">BBox</th>
                    <th scope="col">Updated</th>
                    <th scope="col" className="text-right">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((aoi) => (
                    <tr key={aoi.id}>
                      <td className="text-fg">
                        {editing?.id === aoi.id ? (
                          <div className="flex items-center gap-1.5">
                            <input
                              autoFocus
                              value={editing.name}
                              onChange={(event) => setEditing({ id: aoi.id, name: event.target.value })}
                              onKeyDown={(event) => {
                                if (event.key === "Enter") saveRename();
                                if (event.key === "Escape") setEditing(null);
                              }}
                              aria-label="AOI name"
                              className="input"
                            />
                            <Button size="sm" onClick={saveRename} disabled={rename.isPending}>
                              Save
                            </Button>
                          </div>
                        ) : (
                          aoi.name
                        )}
                      </td>
                      <td className="tabular text-xs text-fg-2">{formatArea(aoi.area_km2)}</td>
                      <td className="font-mono text-[0.65rem] text-fg-2">
                        {aoi.bbox.map((v) => v.toFixed(3)).join(", ")}
                      </td>
                      <td className="tabular text-xs text-fg-2">{formatDate(aoi.updated_at)}</td>
                      <td>
                        <div className="flex justify-end gap-1">
                          <button
                            type="button"
                            className="btn btn-ghost btn-sm"
                            onClick={() => setEditing({ id: aoi.id, name: aoi.name })}
                            aria-label={`Rename ${aoi.name}`}
                          >
                            <Pencil size={13} aria-hidden="true" />
                          </button>
                          <button
                            type="button"
                            className="btn btn-ghost btn-sm"
                            onClick={() => remove.mutate(aoi.id)}
                            disabled={remove.isPending}
                            aria-label={`Delete ${aoi.name}`}
                          >
                            <Trash2 size={13} aria-hidden="true" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </TableShell>
          )}
        </section>

        <aside className="space-y-3">
          <MetadataPanel
            title="How AOIs are used"
            rows={[
              { label: "Search", value: "intersects filter" },
              { label: "CRS", value: "EPSG:4326" },
              { label: "Validation", value: "server-side" },
              { label: "Geometry", value: "Polygon / MultiPolygon" },
            ]}
          />
          <section className="panel p-3" aria-labelledby="import-title">
            <h2 id="import-title" className="micro mb-2 text-fg-2">
              Import GeoJSON
            </h2>
            <p className="mb-2 text-xs text-fg-2">
              Paste a Polygon or MultiPolygon in EPSG:4326. Server validation applies.
            </p>
            <GeoJsonImport onDone={() => aois.refetch()} />
          </section>
        </aside>
      </div>
    </>
  );
}

function GeoJsonImport({ onDone }: { onDone: () => void }) {
  const create = useCreateAoi();
  const [text, setText] = useState("");
  const [error, setError] = useState<string | null>(null);

  function submit() {
    setError(null);
    let parsed: unknown;
    try {
      parsed = JSON.parse(text);
    } catch {
      setError("That is not valid JSON.");
      return;
    }
    const candidate = parsed as { type?: string; geometry?: unknown };
    const geometry =
      candidate.type === "Feature" && candidate.geometry && typeof candidate.geometry === "object"
        ? (candidate.geometry as { type: string; coordinates: unknown })
        : (parsed as { type: string; coordinates: unknown });
    if (!geometry?.type || !("coordinates" in geometry)) {
      setError("Expected a GeoJSON geometry or Feature with a geometry.");
      return;
    }
    create.mutate(
      { name: `Imported ${new Date().toISOString().slice(0, 10)}`, geometry },
      {
        onSuccess: () => {
          setText("");
          onDone();
        },
      },
    );
  }

  return (
    <div className="space-y-2">
      <Field label="GeoJSON" htmlFor="geojson">
        <textarea
          id="geojson"
          className="textarea font-mono text-xs"
          rows={5}
          value={text}
          onChange={(event) => setText(event.target.value)}
          placeholder='{"type":"Polygon","coordinates":[[[lon,lat],...]]}'
        />
      </Field>
      {error ? <Alert tone="danger">{error}</Alert> : null}
      {create.isError ? <Alert tone="danger">{errorMessage(create.error)}</Alert> : null}
      <Button onClick={submit} disabled={!text.trim() || create.isPending} className="w-full">
        {create.isPending ? "Saving…" : "Save AOI"}
      </Button>
    </div>
  );
}
