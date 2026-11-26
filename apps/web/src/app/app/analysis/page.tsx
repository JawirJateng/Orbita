"use client";

import { Download } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";
import { Alert, Badge, PageHeader, ProgressBar, Skeleton } from "@/components/ui";
import { EmptyState, ErrorState, LoadingState } from "@/components/orbita/primitives";
import { AnalysisControlPanel } from "@/components/workspace/analysis-control-panel";
import { ProtectedImg } from "@/components/protected-image";
import { Legend } from "@/components/workspace/legend";import { MetadataPanel } from "@/components/workspace/metadata-panel";
import { errorMessage } from "@/lib/api";
import {
  useAnalysisJobs,
  useAnalysisResult,
  useCancelAnalysis,
  useCreateAnalysis,
  useIndices,
  useScene,
} from "@/lib/hooks";
import { formatDateTime, formatNumber, statusTone } from "@/lib/utils";
import type { AnalysisJob } from "@/lib/types";

export default function AnalysisPage() {
  return (
    <Suspense>
      <AnalysisWorkspace />
    </Suspense>
  );
}

function AnalysisWorkspace() {
  const params = useSearchParams();
  const initialScene = params.get("scene") ?? "";
  const [sceneId, setSceneId] = useState(initialScene);
  const [indexName, setIndexName] = useState("");
  const [selectedJob, setSelectedJob] = useState<AnalysisJob | null>(null);

  const scene = useScene(sceneId.trim());
  const indices = useIndices();
  const jobs = useAnalysisJobs();
  const create = useCreateAnalysis();
  const cancel = useCancelAnalysis();

  const available = scene.data?.available_indices ?? [];
  const matchingIndex = available.includes(indexName) ? indexName : (available[0] ?? "");
  const result = useAnalysisResult(selectedJob?.status === "completed" ? selectedJob.id : null);
  const stats = result.data?.statistics ?? selectedJob?.statistics ?? null;

  function submit(event: React.FormEvent) {
    event.preventDefault();
    if (!scene.data || !matchingIndex) return;
    create.mutate(
      { scene_id: scene.data.id, index_name: matchingIndex },
      { onSuccess: (job) => setSelectedJob(job) },
    );
  }

  return (
    <>
      <PageHeader
        eyebrow="Analysis"
        title="Raster index analysis"
        description="Normalized-difference indices on publicly downloadable Sentinel and Landsat rasters. Only indices the scene's bands actually support are offered."
      />

      <div className="grid gap-3 xl:grid-cols-[300px_minmax(0,1fr)_300px]">
        <AnalysisControlPanel
          sceneId={sceneId}
          onSceneIdChange={setSceneId}
          scene={scene.data}
          sceneError={scene.isError ? scene.error : null}
          scenePending={Boolean(sceneId.trim()) && scene.isPending}
          indexName={matchingIndex}
          onIndexChange={setIndexName}
          indices={indices.data}
          onCreate={submit}
          creating={create.isPending}
          createError={create.isError ? create.error : null}
          activeJob={selectedJob}
          onCancel={() => selectedJob && cancel.mutate(selectedJob.id)}
          cancelling={cancel.isPending}
        />

        <section className="min-w-0" aria-label="Raster output">
          <JobResult job={selectedJob} result={result} />
        </section>

        <aside className="space-y-3">
          {selectedJob ? <Legend indexName={selectedJob.index_name} statistics={stats} /> : null}
          {selectedJob ? (
            <MetadataPanel
              title="Provenance"
              rows={[
                { label: "Job", value: selectedJob.id.slice(0, 12) },
                { label: "Scene", value: selectedJob.scene_id.slice(0, 12) },
                { label: "Collection", value: selectedJob.collection_id },
                { label: "Index", value: selectedJob.index_name.toUpperCase() },
                { label: "Status", value: selectedJob.status },
                { label: "Created", value: formatDateTime(selectedJob.created_at) },
              ]}
            />
          ) : null}

          <section className="panel" aria-labelledby="jobs-title">
            <header className="border-b border-line px-3 py-2">
              <h2 id="jobs-title" className="micro text-fg-2">
                Recent jobs
              </h2>
            </header>
            {jobs.isPending ? (
              <div className="p-3">
                <LoadingState label="Loading analysis jobs" rows={2} />
              </div>
            ) : jobs.isError ? (
              <div className="p-3">
                <ErrorState title="Jobs unavailable" message={errorMessage(jobs.error)} />
              </div>
            ) : (jobs.data?.items.length ?? 0) === 0 ? (
              <p className="px-3 py-4 text-sm text-fg-2">No analysis jobs yet.</p>
            ) : (
              <ul className="divide-y divide-line/60">
                {jobs.data?.items.map((job) => (
                  <li key={job.id} className="flex items-center justify-between gap-2 px-3 py-2">
                    <button
                      type="button"
                      onClick={() => setSelectedJob(job)}
                      aria-current={selectedJob?.id === job.id ? "true" : undefined}
                      className="min-w-0 text-left hover:text-fg"
                    >
                      <span className="font-mono text-xs uppercase text-fg">{job.index_name}</span>
                      <span className="micro block truncate text-fg-2">{formatDateTime(job.created_at)}</span>
                    </button>
                    <Badge tone={statusTone(job.status)}>{job.status}</Badge>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </aside>
      </div>
    </>
  );
}

function JobResult({
  job,
  result,
}: {
  job: AnalysisJob | null;
  result: ReturnType<typeof useAnalysisResult>;
}) {
  if (!job) {
    return (
      <EmptyState
        className="h-full min-h-[320px]"
        title="No raster selected"
        description="Run an index on a compatible scene, or pick a recent job to see its output and statistics."
      />
    );
  }
  const stats = result.data?.statistics ?? job.statistics;

  return (
    <div className="panel">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-line px-3 py-2">
        <h2 className="micro text-fg-2">
          <span className="text-fg">{job.index_name.toUpperCase()}</span> result
        </h2>
        <Badge tone={statusTone(job.status)}>{job.status}</Badge>
      </div>
      <div className="p-3">
        {["queued", "processing"].includes(job.status) ? (
          <div className="space-y-2">
            <ProgressBar value={job.progress} label="Processing" />
            <p className="text-xs text-fg-2">Jobs poll automatically while they are active.</p>
          </div>
        ) : job.status === "failed" ? (
          <Alert tone="danger" title={job.error_code ?? "Analysis failed"}>
            {job.error_message ?? "The worker could not complete this job."}
          </Alert>
        ) : job.status === "completed" ? (
          <div className="space-y-3">
            {result.isPending ? <Skeleton className="h-48 w-full" /> : null}
            {result.isError ? <ErrorState title="Result unavailable" message={errorMessage(result.error)} /> : null}
            {result.data ? (
              <>
                <ProtectedImg
                  src={result.data.preview_url}
                  alt={`${job.index_name} render for scene ${job.scene_id}`}
                  className="w-full border border-line"
                />
                <div className="flex flex-wrap gap-2">
                  <a href={result.data.result_url} className="btn btn-secondary btn-sm" download>
                    <Download size={13} aria-hidden="true" /> GeoTIFF
                  </a>
                  <a href={result.data.preview_url} className="btn btn-ghost btn-sm" download>
                    <Download size={13} aria-hidden="true" /> PNG
                  </a>
                </div>
                <p className="micro text-fg-2">Links expire {formatDateTime(result.data.expires_at)}</p>
              </>
            ) : null}

            {stats ? (
              <dl className="grid grid-cols-2 gap-2 text-sm sm:grid-cols-3">
                {Object.entries(stats).map(([key, value]) => (
                  <div key={key} className="border border-line px-2.5 py-2">
                    <dt className="micro text-fg-2">{key.replace(/_/g, " ")}</dt>
                    <dd className="tabular mt-0.5 text-fg">
                      {typeof value === "number" ? formatNumber(Number(value.toFixed(3))) : String(value)}
                    </dd>
                  </div>
                ))}
              </dl>
            ) : null}
          </div>
        ) : (
          <p className="text-sm text-fg-2">Job {job.status}; no result available.</p>
        )}
      </div>
    </div>
  );
}
