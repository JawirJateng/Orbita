import type {
  ButtonHTMLAttributes,
  InputHTMLAttributes,
  ReactNode,
  SelectHTMLAttributes,
  TextareaHTMLAttributes,
} from "react";
import { cx } from "@/lib/utils";

type ButtonVariant = "primary" | "secondary" | "ghost" | "danger";

export { EmptyState, ErrorState, LoadingState } from "./orbita/primitives";

export function Button({
  variant = "primary",
  size,
  className,
  type = "button",
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: ButtonVariant; size?: "sm" }) {
  return (
    <button
      type={type}
      className={cx("btn", `btn-${variant}`, size === "sm" && "btn-sm", className)}
      {...props}
    />
  );
}

export function Input({ className, ...props }: InputHTMLAttributes<HTMLInputElement>) {
  return <input className={cx("input", className)} {...props} />;
}

export function Select({ className, ...props }: SelectHTMLAttributes<HTMLSelectElement>) {
  return <select className={cx("select", className)} {...props} />;
}

export function Textarea({ className, ...props }: TextareaHTMLAttributes<HTMLTextAreaElement>) {
  return <textarea className={cx("textarea", className)} {...props} />;
}

export function Field({
  label,
  hint,
  htmlFor,
  children,
  className,
}: {
  label: string;
  hint?: string;
  htmlFor?: string;
  children: ReactNode;
  className?: string;
}) {
  return (
    <div className={className}>
      <label className="label" htmlFor={htmlFor}>
        {label}
      </label>
      {children}
      {hint ? <p className="mt-1 text-xs text-fg-2">{hint}</p> : null}
    </div>
  );
}

export function Badge({
  children,
  tone = "default",
  className,
  title,
}: {
  children: ReactNode;
  tone?: "default" | "success" | "warning" | "danger" | "accent";
  className?: string;
  title?: string;
}) {
  return (
    <span className={cx("badge", tone !== "default" && `badge-${tone}`, className)} title={title}>
      {children}
    </span>
  );
}

export function Spinner({ size = 16 }: { size?: number }) {
  return (
    <span
      role="status"
      aria-label="Loading"
      className="inline-block animate-spin rounded-full border-2 border-line border-t-fg"
      style={{ width: size, height: size }}
    />
  );
}

export function Alert({
  tone = "default",
  title,
  children,
}: {
  tone?: "default" | "success" | "warning" | "danger" | "accent";
  title?: string;
  children: ReactNode;
}) {
  const toneClass = {
    default: "border-line bg-surface",
    success: "border-live/40 bg-live/5",
    warning: "border-warning/40 bg-warning/5",
    danger: "border-danger/40 bg-danger/5",
    accent: "border-info/40 bg-info/5",
  }[tone];
  return (
    <div className={cx("rounded-[2px] border px-3.5 py-3 text-sm", toneClass)}>
      {title ? <p className="mb-1 font-medium text-fg">{title}</p> : null}
      <div className="text-fg-2">{children}</div>
    </div>
  );
}

export function ProgressBar({ value, label }: { value: number; label?: string }) {
  const clamped = Math.max(0, Math.min(100, value));
  return (
    <div>
      {label ? (
        <div className="mb-1 flex justify-between font-mono text-[0.6875rem] text-fg-2">
          <span>{label}</span>
          <span className="tabular">{clamped}%</span>
        </div>
      ) : null}
      <div
        className="h-1 w-full overflow-hidden bg-line"
        role="progressbar"
        aria-valuenow={clamped}
        aria-valuemin={0}
        aria-valuemax={100}
      >
        <div className="h-full bg-fg transition-all" style={{ width: `${clamped}%` }} />
      </div>
    </div>
  );
}

export function PageHeader({
  eyebrow,
  title,
  description,
  actions,
}: {
  eyebrow?: string;
  title: string;
  description?: string;
  actions?: ReactNode;
}) {
  return (
    <header className="mb-6 flex flex-wrap items-start justify-between gap-4 border-b border-line pb-5">
      <div>
        {eyebrow ? <p className="eyebrow mb-2">{eyebrow}</p> : null}
        <h1 className="h1">{title}</h1>
        {description ? <p className="prose-body mt-2 max-w-3xl text-sm">{description}</p> : null}
      </div>
      {actions ? <div className="flex flex-wrap items-center gap-2">{actions}</div> : null}
    </header>
  );
}

export function Stat({
  label,
  value,
  hint,
}: {
  label: string;
  value: ReactNode;
  hint?: string;
}) {
  return (
    <div className="panel-flush">
      <p className="micro text-fg-2">{label}</p>
      <p className="tabular mt-2 text-2xl font-medium text-fg">{value}</p>
      {hint ? <p className="mt-1 text-xs text-fg-2">{hint}</p> : null}
    </div>
  );
}

export function Skeleton({ className }: { className?: string }) {
  return <div className={cx("skeleton", className)} aria-hidden="true" />;
}

export function TableShell({ children }: { children: ReactNode }) {
  return <div className="scroll-thin overflow-x-auto rounded-[4px] border border-line">{children}</div>;
}
