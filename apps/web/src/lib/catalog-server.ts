import type { PublicCatalog } from "@/lib/types";
import { API_URL } from "@/lib/utils";

/** Server-side catalogue read used by public pages. Returns null when the API is unreachable. */
export async function getPublicCatalog(): Promise<PublicCatalog | null> {
  const base = (typeof window === "undefined" ? process.env.API_URL : undefined) ?? API_URL;
  try {
    const response = await fetch(`${base}/api/v1/public/catalog`, {
      next: { revalidate: 300 },
    });
    if (!response.ok) return null;
    return (await response.json()) as PublicCatalog;
  } catch {
    return null;
  }
}

/** Enabled providers only — the public catalogue can contain disabled rows. */
export function enabledProviders(catalog: PublicCatalog | null) {
  return (catalog?.providers ?? []).filter((provider) => provider.enabled);
}
