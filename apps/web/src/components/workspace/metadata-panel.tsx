import type { ReactNode } from "react";
import { cx } from "@/lib/utils";

/** Key/value block for scene and job metadata. Values are rendered verbatim. */
export function MetadataPanel({
  title,
  rows,
  actions,
  className,
}: {
  title: string;
  rows: Array<{ label: string; value: ReactNode }>;
  actions?: ReactNode;
  className?: string;
}) {
  return (
    <section className={cx("panel", className)} aria-label={title}>
      <header className="flex items-center justify-between border-b border-line px-3 py-2">
        <h2 className="micro text-fg-2">{title}</h2>
        {actions}
      </header>
      <dl className="grid grid-cols-2 gap-x-4 gap-y-3 px-3 py-3">
        {rows.map((row) => (
          <div key={row.label} className="min-w-0">
            <dt className="micro text-fg-2">{row.label}</dt>
            <dd
              className="mt-0.5 truncate font-mono text-xs text-fg"
              title={typeof row.value === "string" ? row.value : undefined}
            >
              {row.value}
            </dd>
          </div>
        ))}
      </dl>
    </section>
  );
}
