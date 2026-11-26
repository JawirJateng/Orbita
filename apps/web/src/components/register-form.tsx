"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { PrimaryButton } from "@/components/orbita/primitives";
import { Alert, Field, Input } from "@/components/ui";
import { errorMessage } from "@/lib/api";
import { useRegister } from "@/lib/auth";

export function RegisterForm() {
  const register = useRegister();
  const router = useRouter();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const mismatch = confirm.length > 0 && confirm !== password;

  function submit(event: React.FormEvent) {
    event.preventDefault();
    if (mismatch) return;
    register.mutate(
      { full_name: fullName, email, password },
      { onSuccess: () => router.replace("/app") },
    );
  }

  return (
    <div className="w-full max-w-sm">
      <p className="eyebrow">New account</p>
      <h1 className="h2 mt-3">Create account</h1>
      <p className="prose-body mt-2 text-sm">New accounts receive the standard user role.</p>

      <form onSubmit={submit} className="mt-8 space-y-4">
        <Field label="Full name" htmlFor="full_name">
          <Input
            id="full_name"
            autoComplete="name"
            required
            minLength={2}
            maxLength={120}
            value={fullName}
            onChange={(event) => setFullName(event.target.value)}
          />
        </Field>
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
        <Field label="Password" htmlFor="password" hint="At least 10 characters, mixing letters and numbers.">
          <Input
            id="password"
            type="password"
            autoComplete="new-password"
            required
            minLength={10}
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
        </Field>
        <Field label="Confirm password" htmlFor="confirm">
          <Input
            id="confirm"
            type="password"
            autoComplete="new-password"
            required
            value={confirm}
            onChange={(event) => setConfirm(event.target.value)}
          />
        </Field>
        {mismatch ? <Alert tone="warning">Passwords do not match.</Alert> : null}
        {register.isError ? <Alert tone="danger">{errorMessage(register.error)}</Alert> : null}
        <PrimaryButton type="submit" className="w-full" disabled={register.isPending || mismatch}>
          {register.isPending ? "Creating account…" : "Create account"}
        </PrimaryButton>
      </form>

      <p className="mt-6 text-sm text-fg-2">
        Already registered?{" "}
        <Link href="/login" className="link">
          Sign in
        </Link>
      </p>
    </div>
  );
}
