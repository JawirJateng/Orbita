import { cx } from "@/lib/utils";

/** Provider `last_status` is `unknown` until a health check runs; never render that as a failure. */
export function providerStatusLabel(enabled: boolean, lastStatus: string | null | undefined): string {
  if (!enabled) return "DISABLED";
  return lastStatus && lastStatus !== "unknown" ? lastStatus : "NOT YET CHECKED";
}

export function providerStatusState(
  enabled: boolean,
  lastStatus: string | null | undefined,
): "live" | "busy" | "down" | "idle" {
  if (!enabled) return "idle";
  if (lastStatus === "ok") return "live";
  if (lastStatus === "unavailable") return "down";
  return "idle";
}

/** Status dot + label used by workspace, admin and catalogue views. */
export function ProviderStatus({
  enabled,
  lastStatus,
  className,
}: {
  enabled: boolean;
  lastStatus: string | null | undefined;
  className?: string;
}) {
  return (
    <span className={cx("inline-flex items-center gap-2", className)}>
      <span
        aria-hidden="true"
        className={cx(
          "h-1.5 w-1.5 shrink-0 rounded-full",
          providerStatusState(enabled, lastStatus) === "live"
            ? "bg-live"
            : providerStatusState(enabled, lastStatus) === "down"
              ? "bg-danger"
              : "bg-muted",
        )}
      />
      <span
        className={cx(
          "micro",
          providerStatusState(enabled, lastStatus) === "live"
            ? "text-live"
            : providerStatusState(enabled, lastStatus) === "down"
              ? "text-danger"
              : "text-fg-2",
        )}
      >
        {providerStatusLabel(enabled, lastStatus)}
      </span>
    </span>
  );
}

