"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { useMe } from "@/lib/auth";
import { Spinner } from "./ui";

/**
 * Client-side guard for workspace/admin pages. Middleware only checks cookie presence;
 * this confirms the session is real, and bounces to /login when it is not.
 * ponytail: admin role check is UX only — the API enforces RBAC on every admin route.
 */
export function SessionGate({ admin = false, children }: { admin?: boolean; children: React.ReactNode }) {
  const { data: user, isPending, isError } = useMe();
  const router = useRouter();

  useEffect(() => {
    if (!isError) return;
    const target = window.location.pathname + window.location.search;
    router.replace(`/login?next=${encodeURIComponent(target)}`);
  }, [isError, router]);

  if (isPending || isError || !user) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center gap-3 text-sm text-fg-2">
        <Spinner /> Checking session…
      </div>
    );
  }

  if (admin && !user.roles.includes("admin")) {
    return (
      <div className="mx-auto max-w-lg px-6 py-20 text-center">
        <p className="eyebrow mb-2">403</p>
        <h1 className="text-2xl font-semibold">Administrator access required</h1>
        <p className="mt-2 text-sm text-fg-2">
          Your account does not hold the admin role. Ask an administrator to grant it.
        </p>
      </div>
    );
  }

  return <>{children}</>;
}
