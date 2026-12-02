#!/usr/bin/env python3
"""Replace head analytics with localhost-safe fragment on all pages."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRAG = (ROOT / "site/templates/fragments/analytics-head.html").read_text(encoding="utf-8").rstrip() + "\n"


def page_paths() -> list[Path]:
    skip = {ROOT / "ustranit-zasor/index.html"}
    return sorted(p for p in ROOT.rglob("index.html") if p not in skip)


PAGES = page_paths()

ANALYTICS_RE = re.compile(r"<script>\s*var _mtm[\s\S]*?<!-- calltouch -->\s*", re.MULTILINE)


def main() -> None:
    for p in PAGES:
        html = p.read_text(encoding="utf-8")
        html, n = ANALYTICS_RE.subn(FRAG, html, count=1)
        if n != 1:
            raise SystemExit(f"analytics block not found: {p}")
        p.write_text(html, encoding="utf-8")
        print(p.relative_to(ROOT))


if __name__ == "__main__":
    main()