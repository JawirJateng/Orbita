import Link from "next/link";
import { SiteHeader } from "./site-header";

const COLUMNS = [
  {
    title: "Platform",
    links: [
      { href: "/app/explorer", label: "Explorer" },
      { href: "/app/catalog", label: "Catalog" },
      { href: "/app/analysis", label: "Analysis" },
      { href: "/app/downloads", label: "Downloads" },
    ],
  },
  {
    title: "Product",
    links: [
      { href: "/features", label: "Missions" },
      { href: "/data-sources", label: "Data sources" },
      { href: "/about", label: "About" },
      { href: "/documentation", label: "Documentation" },
    ],
  },
  {
    title: "Account",
    links: [
      { href: "/login", label: "Sign in" },
      { href: "/register", label: "Create account" },
    ],
  },
];

export function SiteFooter() {
  return (
    <footer className="border-t border-line">
      <div className="mx-auto grid max-w-[1440px] gap-10 px-5 py-12 sm:px-8 md:grid-cols-[1.4fr_repeat(3,1fr)]">
        <div>
          <p className="font-mono text-[0.8125rem] font-semibold tracking-[0.28em]">ORBITA</p>
          <p className="prose-body mt-3 max-w-xs text-sm">
            Multi-source Earth observation platform. Imagery remains the property of its
            providers and is subject to their licences.
          </p>
        </div>
        {COLUMNS.map((column) => (
          <nav key={column.title} aria-label={column.title}>
            <p className="micro mb-3 text-fg-2">{column.title}</p>
            <ul className="space-y-2">
              {column.links.map((link) => (
                <li key={link.href}>
                  <Link href={link.href} className="text-sm text-fg-2 hover:text-fg">
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
        ))}
      </div>
      <div className="mx-auto flex max-w-[1440px] flex-wrap justify-between gap-3 border-t border-line px-5 py-4 sm:px-8">
        <span className="micro text-fg-2">© {new Date().getFullYear()} ORBITA</span>
        <span className="micro text-fg-2">Earth observation · multi-provider · open data</span>
      </div>
    </footer>
  );
}

/** Wraps public pages: header on top, footer at the bottom. */
export function PublicShell({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-screen flex-col">
      <SiteHeader />
      {children}
      <SiteFooter />
    </div>
  );
}
