import Link from "next/link";
import type { Metadata } from "next";
import { Suspense } from "react";
import { LoginForm } from "@/components/login-form";

export const metadata: Metadata = { title: "Sign in" };

export default function LoginPage() {
  return (
    <div className="grid min-h-screen lg:grid-cols-[minmax(0,1fr)_minmax(0,1.1fr)]">
      <aside className="relative hidden overflow-hidden border-r border-line bg-void lg:block">
        <div aria-hidden="true" className="grid-lines grid-fade absolute inset-0 opacity-60" />
        <div className="relative flex h-full flex-col justify-between p-12">
          <Link href="/" className="font-mono text-[0.8125rem] font-semibold tracking-[0.28em]">
            ORBITA
          </Link>
          <div className="max-w-sm">
            <p className="eyebrow">Earth Observation Platform</p>
            <p className="h2 mt-4 text-fg">
              Search, analyse and download imagery from global satellite providers.
            </p>
          </div>
          <p className="micro text-fg-2">Session protected · HttpOnly cookies · rotating refresh</p>
        </div>
      </aside>
      <main className="flex items-center justify-center px-5 py-14 sm:px-10">
        <div className="w-full max-w-sm">
          <Link href="/" className="mb-10 inline-block font-mono text-[0.8125rem] font-semibold tracking-[0.28em] lg:hidden">
            ORBITA
          </Link>
          <Suspense>
            <LoginForm />
          </Suspense>
        </div>
      </main>
    </div>
  );
}
