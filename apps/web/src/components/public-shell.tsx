import type { ReactNode } from "react";
import { PublicShell as BasePublicShell } from "@/components/orbita/site-footer";

/**
 * Back-compat wrapper: public pages keep importing `PublicShell`, now backed by
 * the ORBITA `SiteHeader`/`SiteFooter` pair.
 */
export function PublicShell({ children }: { children: ReactNode }) {
  return (
    <BasePublicShell>
      <main className="mx-auto w-full max-w-[1100px] flex-1 px-5 py-14 sm:px-8">{children}</main>
    </BasePublicShell>
  );
}
