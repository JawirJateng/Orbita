"use client";

import Image, { type ImageProps } from "next/image";
import type { ImgHTMLAttributes } from "react";
import { cx } from "@/lib/utils";

/**
 * Frontend deterrent only: stops drag-to-desktop, text selection and the right-click menu.
 * The bytes still reach the browser, so this is not a download guarantee.
 */
const GUARD = {
  draggable: false,
  onDragStart: (event: { preventDefault(): void }) => event.preventDefault(),
  onContextMenu: (event: { preventDefault(): void }) => event.preventDefault(),
};

/** `next/image` for assets in /public (local, optimised, responsive). */
export function ProtectedImage({ className, ...props }: ImageProps) {
  // eslint-disable-next-line jsx-a11y/alt-text -- alt is a required ImageProps forwarded by `...props`.
  return <Image {...GUARD} {...props} className={cx("protected-image", className)} />;
}

/** Plain `<img>` for remote provider URLs that bypass the Next image loader. */
export function ProtectedImg({ className, ...props }: ImgHTMLAttributes<HTMLImageElement>) {
  // eslint-disable-next-line @next/next/no-img-element, jsx-a11y/alt-text -- caller supplies alt.
  return <img {...GUARD} {...props} className={cx("protected-image", className)} />;
}
