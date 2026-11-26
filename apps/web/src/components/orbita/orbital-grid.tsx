import { cx } from "@/lib/utils";

/**
 * Decorative coordinate grid for the hero frame (§6.1, §9).
 * Lines are CSS-only, hard-capped at 120 columns/rows so no runtime cost,
 * and fade out with a radial mask so text stays legible.
 */
export function OrbitalGrid({
  className,
  brackets = true,
  lines = true,
}: {
  className?: string;
  brackets?: boolean;
  /** Off when the page backdrop already draws the grid. */
  lines?: boolean;
}) {
  return (
    <div aria-hidden="true" className={cx("pointer-events-none absolute inset-0", className)}>
      {lines ? <div className="grid-lines grid-fade absolute inset-0 opacity-60" /> : null}
      {brackets ? (
        <>
          <span className="absolute top-5 left-0 h-3 w-3 border-t border-l border-grid sm:left-8" />
          <span className="absolute top-5 right-0 h-3 w-3 border-t border-r border-grid sm:right-8" />
          <span className="absolute bottom-5 left-0 h-3 w-3 border-b border-l border-grid sm:left-8" />
          <span className="absolute right-0 bottom-5 h-3 w-3 border-r border-b border-grid sm:right-8" />
        </>
      ) : null}
    </div>
  );
}
