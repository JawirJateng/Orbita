import type { ButtonHTMLAttributes, ReactNode } from "react";
import { cx } from "@/lib/utils";

type ButtonBase = ButtonHTMLAttributes<HTMLButtonElement> & { size?: "sm" };

/** ORBITA_DESIGN.md §8.2 — white surface, dark text, 2–4px radius. */
export function PrimaryButton({ className, size, type = "button", ...props }: ButtonBase) {
  return (
    <button
      type={type}
      className={cx("btn btn-primary", size === "sm" && "btn-sm", className)}
      {...props}
    />
  );
}

/** Transparent, thin border, white text. */
export function SecondaryButton({ className, size, type = "button", ...props }: ButtonBase) {
  return (
    <button
      type={type}
      className={cx("btn btn-secondary", size === "sm" && "btn-sm", className)}
      {...props}
    />
  );
}

const STATUS_TONE = {
  live: "text-live bg-live",
  busy: "text-warning bg-warning",
  down: "text-danger bg-danger",
  idle: "text-fg-2 bg-muted",
  info: "text-info bg-info",
} as const;

/**
 * Status dot + label. Colour is never the only signal: the label text and the
 * dot shape (`aria-hidden`) differ, and the dot is paired with words.
 */
export function StatusIndicator({
  state = "idle",
  label,
  detail,
  className,
}: {
  state?: keyof typeof STATUS_TONE;
  label: string;
  detail?: string;
  className?: string;
}) {
  const [textClass, dotClass] = STATUS_TONE[state].split(" ");
  return (
    <span className={cx("inline-flex items-center gap-2", className)}>
      <span
        aria-hidden="true"
        className={cx("h-1.5 w-1.5 shrink-0 rounded-full", dotClass, state === "busy" && "animate-pulse")}
      />
      <span className={cx("micro", textClass)}>{label}</span>
      {detail ? <span className="micro text-fg-2">{detail}</span> : null}
    </span>
  );
}

/** Mono micro-label with a key and a value; used for hero and panel telemetry. */
export function TelemetryLabel({
  label,
  value,
  className,
}: {
  label: string;
  value: ReactNode;
  className?: string;
}) {
  return (
    <div className={cx("flex flex-col gap-1", className)}>
      <span className="micro text-fg-2">{label}</span>
      <span className="tabular text-xs text-fg">{value}</span>
    </div>
  );
}

export function SectionHeading({
  eyebrow,
  title,
  description,
  actions,
  className,
}: {
  eyebrow?: string;
  title: string;
  description?: string;
  actions?: ReactNode;
  className?: string;
}) {
  return (
    <div className={cx("flex flex-wrap items-end justify-between gap-4", className)}>
      <div className="max-w-2xl">
        {eyebrow ? <p className="eyebrow mb-3">{eyebrow}</p> : null}
        <h2 className="h2">{title}</h2>
        {description ? <p className="prose-body mt-3 text-sm">{description}</p> : null}
      </div>
      {actions ? <div className="flex flex-wrap items-center gap-2">{actions}</div> : null}
    </div>
  );
}

export function EmptyState({
  title,
  description,
  action,
  className,
}: {
  title: string;
  description?: string;
  action?: ReactNode;
  className?: string;
}) {
  return (
    <div
      className={cx(
        "flex flex-col items-center justify-center gap-3 border border-dashed border-line px-6 py-12 text-center",
        className,
      )}
    >
      <p className="font-mono text-xs tracking-[0.18em] text-fg-2 uppercase">No data</p>
      <p className="subhead text-sm text-fg">{title}</p>
      {description ? <p className="max-w-md text-sm text-fg-2">{description}</p> : null}
      {action}
    </div>
  );
}

export function ErrorState({
  title = "Request failed",
  message,
  action,
  className,
}: {
  title?: string;
  message: string;
  action?: ReactNode;
  className?: string;
}) {
  return (
    <div role="alert" className={cx("border border-danger/40 bg-danger/5 px-4 py-3", className)}>
      <p className="font-mono text-[0.6875rem] tracking-[0.14em] text-danger uppercase">{title}</p>
      <p className="mt-1 text-sm text-fg-2">{message}</p>
      {action ? <div className="mt-3">{action}</div> : null}
    </div>
  );
}

export function LoadingState({ label = "Loading", rows = 3 }: { label?: string; rows?: number }) {
  return (
    <div role="status" className="space-y-2">
      <span className="sr-only">{label}</span>
      {Array.from({ length: rows }).map((_, index) => (
        <div key={index} className="skeleton h-10 w-full" aria-hidden="true" />
      ))}
    </div>
  );
}
