#!/usr/bin/env python3
"""Build favicons from source logo for root + site/templates/assets/images."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "site/templates/assets/images/logo-brand.jpg"
if len(sys.argv) > 1:
    SRC = Path(sys.argv[1])

ASSETS = ROOT / "site/templates/assets/images"
SIZES = {
    "favicon-16.png": 16,
    "favicon-32.png": 32,
    "favicon-120.png": 120,
    "apple-touch-icon.png": 180,
    "icon-192.png": 192,
    "icon-512.png": 512,
}


def main() -> None:
    if not SRC.is_file():
        raise SystemExit(f"source not found: {SRC}")
    ASSETS.mkdir(parents=True, exist_ok=True)
    img = Image.open(SRC).convert("RGBA")
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    img = img.crop((left, top, left + side, top + side))

    for name, size in SIZES.items():
        out = img.resize((size, size), Image.Resampling.LANCZOS)
        out.save(ASSETS / name, optimize=True)
        if name in ("favicon-16.png", "favicon-32.png", "apple-touch-icon.png"):
            out.save(ROOT / name, optimize=True)

    ico_src = img.resize((256, 256), Image.Resampling.LANCZOS)
    ico_src.save(
        ROOT / "favicon.ico",
        format="ICO",
        sizes=[(16, 16), (32, 32), (48, 48), (64, 64)],
    )

    print("wrote", ROOT / "favicon.ico")
    for name in SIZES:
        print("wrote", ASSETS / name)
    for name in ("favicon-16.png", "favicon-32.png", "apple-touch-icon.png"):
        print("wrote", ROOT / name)


if __name__ == "__main__":
    main()