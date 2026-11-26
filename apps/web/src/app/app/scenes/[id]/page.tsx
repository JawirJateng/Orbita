"use client";

import { ArrowLeft, Download, ExternalLink, ScanSearch } from "lucide-react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useState } from "react";
import { Alert, Badge, PageHeader, Select, TableShell } from "@/components/ui";
import { EmptyState, LoadingState, SecondaryButton } from "@/components/orbita/primitives";
import { MetadataPanel as SceneMetadata } from "@/components/workspace/metadata-panel";
import { MapCanvas } from "@/components/workspace/map-canvas";
import { API_URL } from "@/lib/utils";
import { errorMessage } from "@/lib/api";
import { useCreateDownload, useScene } from "@/lib/hooks";
import { formatDate, formatDateTime, formatNumber, shortId } from "@/lib/utils";

export default function SceneDetailPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const sceneId = typeof params.id === "string" ? params.id : "";
  const scene = useScene(sceneId);
  const createDownload = useCreateDownload();
  const [assetKey, setAssetKey] = useState("");
  const [outputType, setOutputType] = useState<"original" | "rendered_png">("original");

  if (scene.isPending) {
    return (
      <div className="space-y-3">
        <h1 className="sr-only">Scene detail</h1>
        <LoadingState label="Loading scene" rows={5} />
      </div>
    );
  }

  if (scene.isError) {
    return (
      <>
        <PageHeader
          eyebrow="Scene"
          title="Scene unavailable"
          description={errorMessage(scene.error)}
          actions={
            <SecondaryButton onClick={() => router.back()}>
              <ArrowLeft size={14} aria-hidden="true" /> Back
            </SecondaryButton>
          }
        />
        <EmptyState
          title="Could not load this scene"
          description="The provider may be disabled, rate limiting, or the identifier is stale. Re-run the search to refresh scene ids."
        />
      </>
    );
  }

  const data = scene.data;
  const downloadAssets = data.assets.filter((asset) => asset.download_supported);
  const selectedAsset = downloadAssets.find((asset) => asset.key === assetKey) ?? downloadAssets[0];
  const selectedIsRaster = selectedAsset
    ? ["image/tiff", "image/jp2"].includes(selectedAsset.media_type)
    : false;

  function requestDownload() {
    if (!selectedAsset) return;
    createDownload.mutate({
      scene_id: data.id,
      asset_key: selectedAsset.key,
      output_type: selectedIsRaster ? outputType : "original",
    });
  }

  return (
    <>
      <PageHeader
        eyebrow={`${data.provider_name} · Scene`}
        title={data.mission_name ?? data.collection_title ?? data.collection_id}
        description={`${data.collection_id} — scene ${shortId(data.provider_item_id, 24)}`}
        actions={
          <>
            <SecondaryButton onClick={() => router.back()} size="sm">
              <ArrowLeft size={14} aria-hidden="true" /> Back
            </SecondaryButton>
            <a
              className="btn btn-ghost btn-sm"
              href={`${API_URL}/api/v1/scenes/${encodeURIComponent(data.id)}/assets`}
              target="_blank"
              rel="noreferrer"
            >
              <ExternalLink size={13} aria-hidden="true" /> Raw assets
            </a>
          </>
        }
      />

      <div className="grid gap-3 xl:grid-cols-[minmax(0,1fr)_340px]">
        <div className="min-w-0 space-y-3">
          <div className="h-[380px]">
            <MapCanvas
              scenes={[data]}
              selectedId={data.id}
              onSelect={() => undefined}
              aoi={null}
              onDrawAoi={() => undefined}
              focusBounds={
                data.bbox && data.bbox.length >= 4
                  ? [data.bbox[0]!, data.bbox[1]!, data.bbox[2]!, data.bbox[3]!]
                  : null
              }
            />
          </div>

          <SceneMetadata
            title="Scene metadata"
            rows={[
              { label: "Acquired", value: formatDateTime(data.datetime) },
              { label: "Platform", value: data.platform ?? data.platform_type },
              { label: "Sensor", value: data.sensor_name ?? "—" },
              { label: "GSD", value: data.gsd !== null ? `${data.gsd} m` : "—" },
              { label: "Cloud cover", value: data.cloud_cover !== null ? `${formatNumber(data.cloud_cover)}%` : "—" },
              { label: "Processing level", value: data.processing_level ?? "—" },
              { label: "Licence", value: data.license ?? "—" },
              { label: "Data family", value: data.data_family },
              { label: "Collection", value: data.collection_id },
              { label: "Provider", value: data.provider_id },
              { label: "Scene id", value: shortId(data.id, 18) },
              { label: "Acquired date", value: formatDate(data.datetime) },
            ]}
          />
          {data.bbox ? (
            <p className="micro text-fg-2">bbox {data.bbox.map((v) => v.toFixed(3)).join(", ")}</p>
          ) : null}

          <section className="panel" aria-labelledby="assets-title">
            <header className="flex items-center justify-between border-b border-line px-3 py-2">
              <h2 id="assets-title" className="micro text-fg-2">
                Assets
              </h2>
              <span className="micro text-fg-2">{data.assets.length} listed</span>
            </header>
            {data.assets.length === 0 ? (
              <p className="px-3 py-4 text-sm text-fg-2">
                This provider returned no asset metadata for the scene.
              </p>
            ) : (
              <TableShell>
                <table className="table">
                  <caption className="sr-only">Assets published for this scene</caption>
                  <thead>
                    <tr>
                      <th scope="col">Key</th>
                      <th scope="col">Type</th>
                      <th scope="col">Bands</th>
                      <th scope="col">Roles</th>
                      <th scope="col">Access</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.assets.map((asset) => (
                      <tr key={asset.key}>
                        <td className="font-mono text-xs text-fg">{asset.key}</td>
                        <td className="text-xs text-fg-2">{asset.media_type}</td>
                        <td className="font-mono text-xs text-fg-2">
                          {asset.bands.length ? asset.bands.join(", ") : "—"}
                        </td>
                        <td className="text-xs text-fg-2">{asset.roles.join(", ") || "—"}</td>
                        <td>
                          <Badge
                            tone={
                              asset.access === "public"
                                ? "success"
                                : asset.access === "requires_auth"
                                  ? "warning"
                                  : "default"
                            }
                          >
                            {asset.access}
                          </Badge>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </TableShell>
            )}
          </section>
        </div>

        <aside className="space-y-3">
          <section className="panel" aria-labelledby="preview-title">
            <header className="border-b border-line px-3 py-2">
              <h2 id="preview-title" className="micro text-fg-2">
                Preview
              </h2>
            </header>
            {data.preview_url ? (
              // Provider-hosted thumbnail: remote URL outside the Next image loader.
              // eslint-disable-next-line @next/next/no-img-element
              <img
                src={data.preview_url}
                alt={`Preview of ${data.collection_title ?? data.collection_id}`}
                className="aspect-square w-full object-cover"
              />
            ) : (
              <p className="px-3 py-6 text-sm text-fg-2">
                This provider does not publish a preview for the scene.
              </p>
            )}
          </section>

          <section className="panel p-3" aria-labelledby="download-title">
            <h2 id="download-title" className="micro mb-2 text-fg-2">
              Download
            </h2>
            {selectedAsset ? (
              <div className="space-y-2">
                <Select
                  aria-label="Asset"
                  value={selectedAsset.key}
                  onChange={(event) => setAssetKey(event.target.value)}
                >
                  {downloadAssets.map((asset) => (
                    <option key={asset.key} value={asset.key}>
                      {asset.key} · {asset.media_type}
                    </option>
                  ))}
                </Select>
                {selectedIsRaster ? (
                  <Select
                    aria-label="Output type"
                    value={outputType}
                    onChange={(event) => setOutputType(event.target.value as "original" | "rendered_png")}
                  >
                    <option value="original">Original raster</option>
                    <option value="rendered_png">Rendered PNG</option>
                  </Select>
                ) : null}
                <p className="text-xs text-fg-2">
                  {selectedAsset.bands.length
                    ? `Bands: ${selectedAsset.bands.join(", ")}`
                    : "No band list published for this asset."}
                </p>
                <button
                  type="button"
                  className="btn btn-primary w-full"
                  onClick={requestDownload}
                  disabled={createDownload.isPending}
                >
                  <Download size={14} aria-hidden="true" />
                  {createDownload.isPending ? "Queuing…" : "Queue download"}
                </button>
                {createDownload.isError ? <Alert tone="danger">{errorMessage(createDownload.error)}</Alert> : null}
                {createDownload.isSuccess ? (
                  <Alert tone="success" title="Queued">
                    Track progress in{" "}
                    <Link href="/app/downloads" className="link">
                      Downloads
                    </Link>
                    .
                  </Alert>
                ) : null}
              </div>
            ) : (
              <p className="text-sm text-fg-2">
                No asset on this scene is publicly downloadable. Open the provider portal from the assets list.
              </p>
            )}
          </section>

          <section className="panel p-3" aria-labelledby="analysis-title">
            <h2 id="analysis-title" className="micro mb-2 text-fg-2">
              Analysis
            </h2>
            {data.available_indices.length === 0 ? (
              <p className="text-sm text-fg-2">
                No index is available: no downloadable raster exposes the required bands.
              </p>
            ) : (
              <>
                <p className="mb-2 text-xs text-fg-2">Supported: {data.available_indices.join(", ")}</p>
                <Link href={`/app/analysis?scene=${encodeURIComponent(data.id)}`} className="btn btn-secondary w-full">
                  <ScanSearch size={14} aria-hidden="true" /> Open analysis
                </Link>
              </>
            )}
          </section>
        </aside>
      </div>
    </>
  );
}
