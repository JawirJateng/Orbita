"use client";

import Link from "next/link";
import { ProtectedImage } from "@/components/protected-image";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { Menu, X } from "lucide-react";
import { PrimaryButton } from "@/components/orbita/primitives";
import { cx } from "@/lib/utils";

/** §7.1 top navigation: Missions · Data · Analysis · Docs · Launch App. */
const NAV = [
  { href: "/features", label: "Missions" },
  { href: "/data-sources", label: "Data" },
  { href: "/documentation#analysis", label: "Analysis" },
  { href: "/documentation", label: "Docs" },
];

export function SiteHeader() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  const panelRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") setOpen(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);

  useEffect(() => setOpen(false), [pathname]);

  const isActive = (href: string) => pathname === href.split("#")[0];

  return (
    <header className="relative z-30 border-b border-line/70 bg-black">
      <div className="mx-auto flex h-14 max-w-[1440px] items-center justify-between gap-6 px-5 sm:px-8">
        <Link href="/" className="flex items-center gap-2.5" aria-label="ORBITA home">
          {/* Orbit mark cropped from the brand sheet: the wordmark is set in type, not raster. */}
          <ProtectedImage
            src="/logo-mark.png"
            alt=""
            width={160}
            height={115}
            priority
            aria-hidden="true"
            className="h-8 w-auto object-contain"
          />
          <span className="font-mono text-[0.8125rem] font-semibold tracking-[0.28em]">ORBITA</span>
        </Link>

        <nav aria-label="Primary" className="hidden items-center gap-7 lg:flex">
          {NAV.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              aria-current={isActive(item.href) ? "page" : undefined}
              className={cx(
                "font-mono text-[0.75rem] tracking-[0.08em] transition-colors",
                isActive(item.href) ? "text-fg" : "text-fg-2 hover:text-fg",
              )}
            >
              {item.label}
            </Link>
          ))}
        </nav>

        <div className="flex items-center gap-2">
          <Link href="/login" className="hidden font-mono text-[0.75rem] tracking-[0.08em] text-fg-2 hover:text-fg sm:block">
            Sign in
          </Link>
          <Link href="/app" className="hidden lg:block">
            <PrimaryButton size="sm">Launch App</PrimaryButton>
          </Link>
          <button
            type="button"
            className="btn btn-ghost btn-sm lg:hidden"
            aria-expanded={open}
            aria-controls="mobile-nav"
            onClick={() => setOpen((value) => !value)}
          >
            {open ? <X size={18} aria-hidden="true" /> : <Menu size={18} aria-hidden="true" />}
            <span className="sr-only">{open ? "Close menu" : "Open menu"}</span>
          </button>
        </div>
      </div>

      {open ? (
        <div
          id="mobile-nav"
          ref={panelRef}
          className="border-t border-line bg-void px-5 py-4 lg:hidden"
        >
          <nav aria-label="Mobile" className="flex flex-col">
            {NAV.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className="border-b border-line/60 py-3 font-mono text-sm text-fg-2 hover:text-fg"
              >
                {item.label}
              </Link>
            ))}
            <Link href="/login" className="border-b border-line/60 py-3 font-mono text-sm text-fg-2 hover:text-fg">
              Sign in
            </Link>
          </nav>
          <Link href="/app" className="mt-4 block">
            <PrimaryButton className="w-full">Launch App</PrimaryButton>
          </Link>
        </div>
      ) : null}
    </header>
  );
}
