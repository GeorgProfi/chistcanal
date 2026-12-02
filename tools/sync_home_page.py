#!/usr/bin/env python3
"""Keep ustranit-zasor/index.html in sync with root landing (legacy URL, same canonical)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANDING = ROOT / "index.html"
LEGACY = ROOT / "ustranit-zasor/index.html"


def to_legacy(html: str) -> str:
    html = html.replace('"/site/', '"../site/').replace("'/site/", "'../site/")
    return html.replace('"site/', '"../site/').replace("'site/", "'../site/")


def main() -> None:
    landing = LANDING.read_text(encoding="utf-8")
    LEGACY.write_text(to_legacy(landing), encoding="utf-8")
    print("ustranit-zasor/index.html")


if __name__ == "__main__":
    main()