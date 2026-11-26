import { ProtectedImage } from "@/components/protected-image";

const ALT =
  "Sentinel-2C optical satellite with gold thermal blanket, a blue multi-spectral imager and two solar wings, above the Earth limb at night.";

/**
 * Hero visual: the photograph is right-anchored over the HUD grid and carries its own
 * SENTINEL-2C callout in the top-right corner, as in the hero reference. Its background
 * is transparent, so the page grid shows through instead of sitting on a black plate.
 */
export function SatelliteHeroVisual() {
  return (
    <ProtectedImage
      src="/hero-sentinel-2c.webp"
      alt={ALT}
      fill
      priority
      sizes="100vw"
      unoptimized
      className="object-cover object-[62%_bottom] lg:object-contain lg:object-right-bottom lg:[mask-image:linear-gradient(to_right,transparent,black_25%)]"
    />
  );
}
