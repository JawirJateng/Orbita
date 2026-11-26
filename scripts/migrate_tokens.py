"""One-off token migration for apps/web/src.

Maps the old navy-theme utility names onto the ORBITA token names defined in
globals.css, then normalises radii to the spec's 2–4 px. Idempotent.
"""
from __future__ import annotations

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1] / "apps" / "web" / "src"

MAP = [
    (r"\btext-accent\b", "text-info"),
    (r"\bbg-accent\b", "bg-info"),
    (r"\bbg-accent/(\d+)\b", r"bg-info/\1"),
    (r"\btext-accent/(\d+)\b", r"text-info/\1"),
    (r"\bborder-accent\b", "border-info"),
    (r"\bborder-accent/(\d+)\b", r"border-info/\1"),
    (r"\bring-accent\b", "ring-info"),
    (r"\bborder-border\b", "border-line"),
    (r"\bdivide-border\b", "divide-line"),
    (r"\bbg-border\b", "bg-line"),
    (r"\bborder-t-accent\b", "border-t-fg"),
    (r"\bbg-surface-2\b", "bg-raised"),
    (r"\bbg-surface-2/(\d+)\b", r"bg-raised/\1"),
    (r"\bhover:bg-surface-2\b", "hover:bg-raised"),
    (r"\bbg-bg\b", "bg-black"),
    (r"\bbg-bg/(\d+)\b", r"bg-black/\1"),
    (r"\bborder-bg\b", "border-line"),
    (r"\brounded-(?:lg|xl|2xl)\b", "rounded-[4px]"),
    (r"\brounded-md\b", "rounded-[3px]"),
    (r"\bshadow-lg\b", "shadow-none"),
    (r"\bshadow\b(?!-none)", "shadow-none"),
    (r"\var\(--accent\)", "var(--orbita-text)"),
    (r"\btext-success\b", "text-live"),
    (r"\bbg-success\b", "bg-live"),
    (r"\bborder-success/(\d+)\b", r"border-live/\1"),
    (r"\bbg-success/(\d+)\b", r"bg-live/\1"),
    # migrated last so it does not eat the token names above
    (r"\btext-muted\b", "text-fg-2"),
]

skip_names = {"globals.css"}
changed = []
for path in ROOT.rglob("*"):
    if path.suffix not in {".tsx", ".ts"} or path.name in skip_names:
        continue
    text = original = path.read_text(encoding="utf-8")
    for pattern, repl in MAP:
        text = re.sub(pattern, repl, text)
    # text-muted must stay for the new muted token only where the file wants it:
    # primitives.tsx re-applies it explicitly below.
    text = text.replace("\u2014", "\u2014")
    if text != original:
        path.write_text(text, encoding="utf-8", newline="\n")
        changed.append(str(path.relative_to(ROOT)))

print(f"{len(changed)} files updated")
for item in changed:
    print(" ", item)
