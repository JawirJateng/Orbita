"use client";

import {
  Activity,
  Database,
  Download,
  FolderOpen,
  HardDrive,
  LayoutDashboard,
  LogOut,
  Map,
  ScanSearch,
  ScrollText,
  Server,
  Settings,
  Users,
} from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { useLogout, useMe } from "@/lib/auth";
import { cx } from "@/lib/utils";
import { SessionGate } from "./session-gate";

export const WORKSPACE_NAV = [
  { href: "/app", label: "Dashboard", short: "Dash", icon: LayoutDashboard },
  { href: "/app/explorer", label: "Explorer", short: "Map", icon: Map },
  { href: "/app/catalog", label: "Catalog", short: "Cat", icon: Database },
  { href: "/app/analysis", label: "Analysis", short: "Anal", icon: ScanSearch },
  { href: "/app/downloads", label: "Downloads", short: "Dl", icon: Download },
  { href: "/app/workspace", label: "Workspace", short: "Work", icon: FolderOpen },
  { href: "/app/settings", label: "Settings", short: "Set", icon: Settings },
];

export const ADMIN_NAV = [
  { href: "/admin", label: "Overview", short: "Over", icon: Activity },
  { href: "/admin/users", label: "Users", short: "Usr", icon: Users },
  { href: "/admin/providers", label: "Providers", short: "Prov", icon: Server },
  { href: "/admin/downloads", label: "Downloads", short: "Dl", icon: Download },
  { href: "/admin/storage", label: "Storage", short: "Stor", icon: HardDrive },
  { href: "/admin/usage", label: "Usage", short: "Use", icon: Activity },
  { href: "/admin/logs", label: "Logs", short: "Log", icon: ScrollText },
];

function isActive(pathname: string, href: string) {
  return href === "/app" || href === "/admin" ? pathname === href : pathname.startsWith(href);
}

/** §10.2/§10.3 sidebar: 240 px, mono micro-labels, active item marked with a 2 px rail. */
export function WorkspaceSidebar({ admin }: { admin: boolean }) {
  const pathname = usePathname();
  const { data: user } = useMe();
  const nav = admin ? ADMIN_NAV : WORKSPACE_NAV;
  const isAdmin = Boolean(user?.roles.includes("admin"));

  return (
    <aside className="sticky top-0 hidden h-screen w-60 shrink-0 flex-col border-r border-line bg-surface/40 lg:flex">
      <Link
        href="/"
        className="flex h-14 items-center gap-2.5 border-b border-line px-5"
        aria-label="ORBITA home"
      >
        <span aria-hidden="true" className="flex h-4 w-4 items-center justify-center border border-fg/70">
          <span className="h-1 w-1 rounded-full bg-fg" />
        </span>
        <span className="font-mono text-xs font-semibold tracking-[0.28em]">ORBITA</span>
        <span className="micro ml-auto text-fg-2">{admin ? "ADMIN" : "LAB"}</span>
      </Link>

      <nav aria-label={admin ? "Admin" : "Workspace"} className="scroll-thin min-h-0 flex-1 overflow-y-auto py-4">
        <p className="micro mb-2 px-5 text-fg-2">{admin ? "Administration" : "Workspace"}</p>
        <ul>
          {nav.map(({ href, label, icon: Icon }) => {
            const active = isActive(pathname, href);
            return (
              <li key={href}>
                <Link
                  href={href}
                  aria-current={active ? "page" : undefined}
                  className={cx(
                    "group relative flex items-center gap-3 px-5 py-2 text-[0.8125rem] transition-colors",
                    active
                      ? "bg-raised/60 text-fg"
                      : "text-fg-2 hover:bg-raised/40 hover:text-fg",
                  )}
                >
                  {active ? (
                    <span aria-hidden="true" className="absolute inset-y-0 left-0 w-0.5 bg-fg" />
                  ) : null}
                  <Icon size={15} aria-hidden="true" className={active ? "text-fg" : "text-fg-2"} />
                  {label}
                </Link>
              </li>
            );
          })}
        </ul>
        {!admin && isAdmin ? (
          <Link
            href="/admin"
            className="mt-4 flex items-center gap-3 border-t border-line px-5 pt-4 text-[0.8125rem] text-fg-2 hover:text-fg"
          >
            <Server size={15} aria-hidden="true" className="text-fg-2" />
            Admin console
          </Link>
        ) : null}
        {admin ? (
          <Link
            href="/app"
            className="mt-4 flex items-center gap-3 border-t border-line px-5 pt-4 text-[0.8125rem] text-fg-2 hover:text-fg"
          >
            <Map size={15} aria-hidden="true" className="text-fg-2" />
            Back to workspace
          </Link>
        ) : null}
      </nav>

      <div className="border-t border-line px-5 py-3 leading-tight">
        <p className="truncate text-[0.8125rem] text-fg">{user?.full_name}</p>
        <p className="truncate font-mono text-[0.6875rem] text-fg-2">{user?.email}</p>
        <p className="micro mt-1 text-fg-2">{user?.roles.join(" · ")}</p>
      </div>
    </aside>
  );
}

/** §10.2 topbar: context + session actions. Mobile nav lives here as a scrollable row. */
export function WorkspaceTopbar({
  admin,
  title,
  actions,
}: {
  admin: boolean;
  title?: ReactNode;
  actions?: ReactNode;
}) {
  const pathname = usePathname();
  const logout = useLogout();
  const nav = admin ? ADMIN_NAV : WORKSPACE_NAV;

  return (
    <header className="sticky top-0 z-20 border-b border-line bg-black/95 backdrop-blur">
      <div className="flex h-14 items-center gap-4 px-5">
        <Link href="/" className="font-mono text-xs font-semibold tracking-[0.28em] lg:hidden">
          ORBITA
        </Link>
        <div className="hidden min-w-0 flex-1 items-center gap-3 lg:flex">
          {title ?? <span className="micro text-fg-2">{admin ? "Administration" : "Workspace"}</span>}
        </div>
        <div className="ml-auto flex items-center gap-2">
          {actions}
          <button
            type="button"
            className="btn btn-ghost btn-sm"
            onClick={() => logout.mutate()}
            disabled={logout.isPending}
            aria-label="Sign out"
            title="Sign out"
          >
            <LogOut size={15} aria-hidden="true" />
          </button>
        </div>
      </div>
      <nav aria-label="Mobile" className="scroll-thin flex gap-1 overflow-x-auto border-t border-line/70 px-3 py-1.5 lg:hidden">
        {nav.map((item) => (
          <Link
            key={item.href}
            href={item.href}
            aria-current={isActive(pathname, item.href) ? "page" : undefined}
            className={cx(
              "shrink-0 px-2.5 py-1 font-mono text-[0.75rem] tracking-[0.06em]",
              isActive(pathname, item.href) ? "bg-raised text-fg" : "text-fg-2",
            )}
          >
            {item.label}
          </Link>
        ))}
      </nav>
    </header>
  );
}

export function WorkspaceShell({
  admin = false,
  children,
}: {
  admin?: boolean;
  children: ReactNode;
}) {
  return (
    <SessionGate admin={admin}>
      <div className="flex min-h-screen">
        <WorkspaceSidebar admin={admin} />
        <div className="flex min-w-0 flex-1 flex-col">
          <WorkspaceTopbar admin={admin} />
          <main className="min-w-0 flex-1 px-4 py-5 sm:px-6">{children}</main>
        </div>
      </div>
    </SessionGate>
  );
}

/** Back-compat alias used by the existing `/app` and `/admin` layouts. */
export function Shell({ admin = false, children }: { admin?: boolean; children: ReactNode }) {
  return <WorkspaceShell admin={admin}>{children}</WorkspaceShell>;
}
