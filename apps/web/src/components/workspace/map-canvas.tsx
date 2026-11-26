"use client";

import { RotateCw } from "lucide-react";
import { ExplorerMap, type ExplorerMapProps } from "@/components/explorer-map";

/**
 * Workspace map surface (§10.2): the MapLibre map keeps the whole panel and the
 * controls float over it. `ExplorerMap` owns the drawing/TMS logic; this wrapper
 * only adds the frame and a keyboard-reachable reset.
 */
export function MapCanvas({ onReset, ...props }: ExplorerMapProps & { onReset?: () => void }) {
  return (
    <div className="relative h-full min-h-[320px] w-full overflow-hidden border border-line bg-surface">
      <ExplorerMap {...props} />
      {onReset ? (
        <button
          type="button"
          onClick={onReset}
          className="btn btn-ghost btn-sm absolute right-2 bottom-8 z-10 bg-black/80"
          aria-label="Reset map view"
          title="Reset map view"
        >
          <RotateCw size={14} aria-hidden="true" />
        </button>
      ) : null}
    </div>
  );
}
