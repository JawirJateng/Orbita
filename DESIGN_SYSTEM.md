# ORBITA — Design System

Direction: **Geospatial Intelligence + Hybrid Earth**, dark-first. The spec's palette is
authoritative; the UI UX Pro Max run in `design-system/orbita/MASTER.md` proposed Neumorphism with
an orange accent and was overridden (recorded in that file). No decoration without function.

## Colour

Semantic tokens live in `apps/web/src/app/globals.css` and are exposed to Tailwind through
`@theme inline`, so components use `bg-surface`, `text-muted`, `border-border`, `text-accent`, etc.

| Token | Dark | Light | Use |
| --- | --- | --- | --- |
| `--bg` | `#080f1c` | `#f8fafc` | Page background |
| `--surface` | `#101c2e` | `#ffffff` | Panels, cards |
| `--surface-2` | `#17263b` | `#f1f5f9` | Raised rows, map chrome |
| `--primary` | `#3b82f6` | same | Analysis series, secondary emphasis |
| `--accent` | `#22d3ee` | same | Primary action, selection, focus |
| `--fg` / `--muted` | `#f1f5f9` / `#94a3b8` | `#0f172a` / `#475569` | Text hierarchy |
| `--border` | `#26364b` | `#cbd5e1` | Hairlines only |
| `--success` / `--warning` / `--danger` | `#22c55e` / `#f59e0b` / `#ef4444` | same | Status semantics |

Rules: status colour is the only saturated colour allowed outside charts; a badge's tone must match
the real backend status; no gradients on data surfaces.

## Type

- Sans: Inter → Segoe UI → system. Mono: JetBrains Mono → Cascadia → Consolas.
- Scale: 0.65rem labels / 0.75rem meta / 0.875rem body / 1rem section titles /
  clamp-on-landing display.
- Numeric data always uses `.tabular` (monospace, tabular figures). Uppercase eyebrows use
  `.eyebrow` at 0.7rem with 0.18em tracking.

## Space, radius, elevation

- 4 px grid; panel padding 0.75–1rem; section gap 1.25–1.5rem.
- Radius 0.5rem (960 in Tailwind's `rounded-lg`), inputs and buttons share it.
- One shadow token, `--shadow`, reserved for the sticky header and popovers. Panels use a hairline
  border instead of a shadow.

## Components

Primitives in `apps/web/src/components/ui.tsx`: `Button` (primary/secondary/ghost/danger, sizes),
`Field`, `Input`, `Select`, `textarea`, `Badge` (default/success/warning/danger/accent, optional
`title`), `Alert`, `Spinner`, `Skeleton`, `ProgressBar`, `Stat`, `PageHeader`, `EmptyState`,
`TableShell`. Styling lives in CSS classes (`.btn`, `.panel`, `.badge`, `.table`), not utilities,
so state styles stay in one place.

Map shell (`.map-shell`) has its own chrome: dark `--surface-2` control clusters, 0.5rem radius,
always a visible basemap layer legend.

## Layout

- Public pages: centered 72rem column, sticky header, footer with licence notice.
- Workspace: 3-column explorer (filters 300 px | map fluid | results 340 px) collapsing to stacked
  sections below `lg`; other workspaces use a single content column with a 360 px side rail.
- Admin: full-width tables with `.scroll-thin` horizontal scrolling; filters in the page header.

## States

Every async surface has four explicit states: skeleton while loading, empty state with the reason,
error alert with the API message and request id, and the populated view. Job tables show progress
only while a job is active (`isActiveStatus`).

## Accessibility

Focus ring is a 2 px `--accent` outline with 2 px offset (`:focus-visible`). Charts and badges carry
text labels, never colour alone; map footprints have `aria-label`s and the legend lists layers.
Icon-only buttons always have `aria-label` plus `title`.

## Motion

150 ms colour/border transitions on interactive elements only. No entrance animations, no parallax —
the map and job progress are the only moving surfaces.
