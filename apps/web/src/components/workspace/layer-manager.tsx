"use client";

import { cx } from "@/lib/utils";

export type MapLayer = { id: string; name: string; template: string };

/**
 * Explicit layer switcher for the workspace. It reads the same GIS layer list the
 * map receives, so toggling here never invents a layer the API did not return.
 */
export function LayerManager({
  layers,
  active,
  onToggle,
  className,
}: {
  layers: MapLayer[];
  active: string[];
  onToggle: (id: string) => void;
  className?: string;
}) {
  return (
    <section className={cx("panel", className)} aria-labelledby="layer-manager-title">
      <header className="flex items-center justify-between border-b border-line px-3 py-2">
        <h2 id="layer-manager-title" className="micro text-fg-2">
          Layers
        </h2>
        <span className="micro text-fg-2">{active.length} on</span>
      </header>
      {layers.length === 0 ? (
        <p className="px-3 py-3 text-xs text-fg-2">No visualization layers returned by the API.</p>
      ) : (
        <ul className="divide-y divide-line/60">
          {layers.map((layer) => {
            const on = active.includes(layer.id);
            return (
              <li key={layer.id}>
                <label className="flex cursor-pointer items-center gap-2.5 px-3 py-2 text-xs hover:bg-raised/40">
                  <input
                    type="checkbox"
                    checked={on}
                    onChange={() => onToggle(layer.id)}
                    className="accent-[var(--orbita-text)]"
                  />
                  <span className={on ? "text-fg" : "text-fg-2"}>{layer.name}</span>
                </label>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
