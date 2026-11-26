"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { Alert, Badge, PageHeader } from "@/components/ui";
import { MetadataPanel } from "@/components/workspace/metadata-panel";
import { errorMessage, patchJson } from "@/lib/api";
import { useMe } from "@/lib/auth";

export default function SettingsPage() {
  const { data: user } = useMe();
  const router = useRouter();
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [confirm, setConfirm] = useState("");
  const [state, setState] = useState<{ pending: boolean; error?: string; done?: string }>({ pending: false });
  const mismatch = confirm.length > 0 && confirm !== next;

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    if (mismatch) return;
    setState({ pending: true });
    try {
      const result = await patchJson<{ message: string }>("/auth/password", {
        current_password: current,
        new_password: next,
      });
      setState({ pending: false, done: result.message });
      setCurrent("");
      setNext("");
      setConfirm("");
      setTimeout(() => router.replace("/login"), 1500);
    } catch (error) {
      setState({ pending: false, error: errorMessage(error) });
    }
  }

  return (
    <>
      <PageHeader
        eyebrow="Settings"
        title="Account"
        description="Profile details come from the identity service. Changing your password revokes every refresh token."
      />

      <div className="grid gap-3 lg:grid-cols-[320px_minmax(0,1fr)]">
        <aside className="space-y-3">
          <MetadataPanel
            title="Profile"
            rows={[
              { label: "Name", value: user?.full_name ?? "—" },
              { label: "Email", value: user?.email ?? "—" },
              { label: "Status", value: user ? (user.is_active ? "active" : "inactive") : "—" },
              { label: "Roles", value: (user?.roles ?? []).join(" · ") || "—" },
            ]}
          />
          <section className="panel p-3" aria-labelledby="roles-title">
            <h2 id="roles-title" className="micro mb-2 text-fg-2">
              Roles
            </h2>
            <div className="flex flex-wrap gap-1.5">
              {(user?.roles ?? []).map((role) => (
                <Badge key={role} tone={role === "admin" ? "accent" : "default"}>
                  {role}
                </Badge>
              ))}
              {(user?.roles ?? []).length === 0 ? <span className="text-sm text-fg-2">—</span> : null}
            </div>
            <p className="mt-2 text-xs leading-relaxed text-fg-2">
              Authorisation is enforced by the API on every request; roles shown here come from the session.
            </p>
          </section>
        </aside>

        <form onSubmit={submit} className="panel max-w-xl space-y-3 p-4" aria-labelledby="password-title">
          <h2 id="password-title" className="micro text-fg-2">
            Change password
          </h2>
          <div>
            <label className="label" htmlFor="current">
              Current password
            </label>
            <input
              id="current"
              type="password"
              autoComplete="current-password"
              required
              value={current}
              onChange={(event) => setCurrent(event.target.value)}
              className="input"
            />
          </div>
          <div>
            <label className="label" htmlFor="next">
              New password
            </label>
            <input
              id="next"
              type="password"
              autoComplete="new-password"
              required
              minLength={10}
              value={next}
              onChange={(event) => setNext(event.target.value)}
              className="input"
            />
            <p className="mt-1 text-xs text-fg-2">At least 10 characters, different from the current one.</p>
          </div>
          <div>
            <label className="label" htmlFor="confirm">
              Confirm new password
            </label>
            <input
              id="confirm"
              type="password"
              autoComplete="new-password"
              required
              value={confirm}
              onChange={(event) => setConfirm(event.target.value)}
              className="input"
            />
          </div>
          {mismatch ? <Alert tone="warning">Passwords do not match.</Alert> : null}
          {state.error ? <Alert tone="danger">{state.error}</Alert> : null}
          {state.done ? <Alert tone="success">{state.done}</Alert> : null}
          <button type="submit" className="btn btn-primary" disabled={state.pending || mismatch}>
            {state.pending ? "Updating…" : "Update password"}
          </button>
        </form>
      </div>
    </>
  );
}
