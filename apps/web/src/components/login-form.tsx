"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";
import { PrimaryButton } from "@/components/orbita/primitives";
import { Alert, Field, Input } from "@/components/ui";
import { errorMessage } from "@/lib/api";
import { useLogin } from "@/lib/auth";

export function LoginForm() {
  const login = useLogin();
  const router = useRouter();
  const params = useSearchParams();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  function submit(event: React.FormEvent) {
    event.preventDefault();
    login.mutate(
      { email, password },
      {
        onSuccess: () => {
          const next = params.get("next");
          router.replace(next && next.startsWith("/") ? next : "/app");
        },
      },
    );
  }

  return (
    <div className="w-full max-w-sm">
      <p className="eyebrow">Secure access</p>
      <h1 className="h2 mt-3">Sign in</h1>
      <p className="prose-body mt-2 text-sm">Access the exploration workspace.</p>

      <form onSubmit={submit} className="mt-8 space-y-4">
        <Field label="Email" htmlFor="email">
          <Input
            id="email"
            type="email"
            autoComplete="email"
            required
            value={email}
            onChange={(event) => setEmail(event.target.value)}
          />
        </Field>
        <Field label="Password" htmlFor="password">
          <Input
            id="password"
            type="password"
            autoComplete="current-password"
            required
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
        </Field>
        {login.isError ? <Alert tone="danger">{errorMessage(login.error)}</Alert> : null}
        <PrimaryButton type="submit" className="w-full" disabled={login.isPending}>
          {login.isPending ? "Signing in…" : "Sign in"}
        </PrimaryButton>
      </form>

      <p className="mt-6 text-sm text-fg-2">
        No account yet?{" "}
        <Link href="/register" className="link">
          Create one
        </Link>
      </p>
    </div>
  );
}
