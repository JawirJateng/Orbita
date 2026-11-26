import { cx } from "@/lib/utils";

/**
 * Colour ramp legend for an index result.
 *
 * The preview PNG is server-rendered; the API does not return the ramp stops or
 * the stretch bounds, so this shows the statistic range it does return and says
 * plainly that the mapping is not part of the payload.
 */
export function Legend({
  indexName,
  statistics,
  className,
}: {
  indexName: string;
  statistics: Record<string, unknown> | null;
  className?: string;
}) {
  const min = typeof statistics?.min === "number" ? (statistics.min as number) : null;
  const max = typeof statistics?.max === "number" ? (statistics.max as number) : null;

  return (
    <section className={cx("panel p-3", className)} aria-labelledby="legend-title">
      <h2 id="legend-title" className="micro mb-2 text-fg-2">
        Legend · {indexName.toUpperCase()}
      </h2>
      {min !== null && max !== null ? (
        <>
          <div
            aria-hidden="true"
            className="h-2 w-full border border-line"
            style={{
              background:
                "linear-gradient(90deg, #1f3b8f 0%, #3d8fc4 25%, #cfd6cf 50%, #c9a24a 75%, #a33b2c 100%)",
            }}
          />
          <div className="mt-1 flex justify-between font-mono text-[0.625rem] text-fg-2">
            <span>{min.toFixed(3)}</span>
            <span>{max.toFixed(3)}</span>
          </div>
          <p className="mt-2 text-[0.6875rem] leading-relaxed text-fg-2">
            Bar is illustrative. The preview image is rendered server-side and the API does not
            publish its colour stops or stretch.
          </p>
        </>
      ) : (
        <p className="text-xs text-fg-2">No statistics returned for this result.</p>
      )}
    </section>
  );
}

/** Alias kept for pages that render the legend next to the raster. */
export { Legend as LayerLegend };
