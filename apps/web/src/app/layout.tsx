import type { Metadata } from "next";
import localFont from "next/font/local";
import "@fontsource/ibm-plex-mono/400.css";
import "@fontsource/ibm-plex-mono/500.css";
import "@fontsource/ibm-plex-mono/600.css";
import "@fontsource/inter/700.css";
import { QueryProvider } from "@/components/query-provider";
import "./globals.css";

/**
 * Geist Sans is the display face (headlines 700, subheadlines 500); IBM Plex Mono is
 * body, navigation and technical labels. Geist Mono is no longer loaded.
 */
const geistSans = localFont({
  src: "../../../../node_modules/geist/dist/fonts/geist-sans/Geist-Variable.woff2",
  variable: "--font-geist-sans",
  weight: "100 900",
  display: "swap",
  fallback: ["Segoe UI", "system-ui", "sans-serif"],
});

export const metadata: Metadata = {
  title: {
    default: "ORBITA — Earth Observation Platform",
    template: "%s · ORBITA",
  },
  description:
    "Search, compare and download satellite and aerial imagery from multiple open Earth observation providers in one workspace.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={geistSans.variable}>
      <body>
        <QueryProvider>{children}</QueryProvider>
      </body>
    </html>
  );
}
