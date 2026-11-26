"use client";

import { ScanSearch } from "lucide-react";
import { Alert, Field, Input, Select } from "@/components/ui";
import { PrimaryButton } from "@/components/orbita/primitives";
import { errorMessage } from "@/lib/api";
import { formatDateTime } from "@/lib/utils";
import type { AnalysisIndex, AnalysisJob, Scene } from "@/lib/types";

/**
 * Left column of the analysis workspace: which scene, which index, run it.
 * Only indices the scene's downloadable bands support are offered (§10.2).
 */
export function AnalysisControlPanel({
  sceneId,
  onSceneIdChange,
  scene,
  sceneError,
  scenePending,
  indexName,
  onIndexChange,
  indices,
  onCreate,
  creating,
  createError,
  activeJob,
  onCancel,
  cancelling,
}: {
  sceneId: string;
  onSceneIdChange: (value: string) => void;
  scene: Scene | undefined;
  sceneError: unknown;
  scenePending: boolean;
  indexName: string;
  onIndexChange: (value: string) => void;
  indices: AnalysisIndex[] | undefined;
  onCreate: (event: React.FormEvent) => void;
  creating: boolean;
  createError: unknown;
  activeJob: AnalysisJob | null;
  onCancel: () => void;
  cancelling: boolean;
}) {
  const available = scene?.available_indices ?? [];
  const selected = available.includes(indexName) ? indexName : (available[0] ?? "");

  return (
    <form onSubmit={onCreate} className="panel space-y-3 p-3" aria-labelledby="analysis-controls">
      <h2 id="analysis-controls" className="micro text-fg-2">
        Parameters
      </h2>
      <Field label="Scene id" htmlFor="scene" hint="Paste a scene id or open Analysis from a scene page.">
        <Input id="scene" value={sceneId} onChange={(event) => onSceneIdChange(event.target.value)} placeholder="scene id" required />
      </Field>

      {scenePending ? <div className="skeleton h-14 w-full" /> : null}
      {sceneError ? <Alert tone="danger">{errorMessage(sceneError)}</Alert> : null}
      {scene ? (
        <div className="border border-line px-3 py-2 text-sm">
          <p className="font-medium text-fg">{scene.mission_name ?? scene.collection_id}</p>
          <p className="font-mono text-[0.6875rem] text-fg-2">
            {scene.provider_name} · {formatDateTime(scene.datetime)}
          </p>
          <p className="mt-1 text-xs text-fg-2">
            {available.length > 0
              ? `Indices: ${available.join(", ")}`
              : "No supported index: required bands are not in a downloadable raster."}
          </p>
        </div>
      ) : null}

      <Field label="Index" htmlFor="index">
        <Select
          id="index"
          value={selected}
          onChange={(event) => onIndexChange(event.target.value)}
          disabled={available.length === 0}
        >
          {available.length === 0 ? <option value="">None available</option> : null}
          {available.map((name) => {
            const spec = indices?.find((item) => item.name === name);
            return (
              <option key={name} value={name}>
                {spec ? `${spec.label} — ${spec.formula}` : name}
              </option>
            );
          })}
        </Select>
      </Field>

      <PrimaryButton type="submit" disabled={!scene || !selected || creating} className="w-full">
        <ScanSearch size={14} aria-hidden="true" />
        {creating ? "Queuing…" : "Run analysis"}
      </PrimaryButton>
      {createError ? <Alert tone="danger">{errorMessage(createError)}</Alert> : null}

      {activeJob && ["queued", "processing"].includes(activeJob.status) ? (
        <button type="button" className="btn btn-secondary btn-sm w-full" onClick={onCancel} disabled={cancelling}>
          {cancelling ? "Cancelling…" : `Cancel ${activeJob.index_name}`}
        </button>
      ) : null}
    </form>
  );
}
