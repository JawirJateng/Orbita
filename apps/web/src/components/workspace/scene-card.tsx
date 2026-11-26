import Link from "next/link";
import type { Scene } from "@/lib/types";
import { formatDate, formatNumber } from "@/lib/utils";
import { Badge } from "@/components/ui";
import { ProtectedImg } from "@/components/protected-image";
import { cx } from "@/lib/utils";

/** Compact scene result for the explorer column. */
export function SceneCard({ scene, selected }: { scene: Scene; selected?: boolean }) {
  return (
    <Link
      href={`/app/scenes/${encodeURIComponent(scene.id)}`}
      aria-current={selected ? "true" : undefined}
      className={cx(
        "block border p-2.5 transition-colors",
        selected ? "border-fg/70 bg-raised/70" : "border-line bg-surface hover:border-line/80 hover:bg-raised/40",
      )}
    >
      <div className="flex gap-2.5">
        <div className="h-14 w-16 shrink-0 overflow-hidden border border-line bg-black">
          {scene.preview_url ? (
            // Provider-hosted thumbnails are remote URLs outside the Next image loader.
            <ProtectedImg src={scene.preview_url} alt={`Preview of ${scene.collection_title ?? scene.collection_id}`} loading="lazy" className="h-full w-full object-cover" />
          ) : (
            <div className="flex h-full items-center justify-center px-1 text-center font-mono text-[0.55rem] uppercase tracking-wide text-fg-2">
              no preview
            </div>
          )}
        </div>
        <div className="min-w-0 flex-1">
          <p className="truncate text-[0.8125rem] font-medium text-fg">
            {scene.mission_name ?? scene.collection_title ?? scene.collection_id}
          </p>
          <p className="truncate font-mono text-[0.6875rem] text-fg-2">{scene.provider_name}</p>
          <div className="mt-1.5 flex flex-wrap items-center gap-1">
            <Badge>{formatDate(scene.datetime)}</Badge>
            {scene.cloud_cover !== null ? <Badge>{formatNumber(Math.round(scene.cloud_cover))}% cloud</Badge> : null}
            {scene.gsd !== null ? <Badge>{scene.gsd} m</Badge> : null}
            {scene.item_capabilities.download ? <Badge tone="success">dl</Badge> : null}
          </div>
        </div>
      </div>
    </Link>
  );
}
