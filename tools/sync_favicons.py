#!/usr/bin/env python3
"""Insert unified favicon links (root URLs) into all site pages."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRAG = (ROOT / "site/templates/fragments/favicon-head.html").read_text(encoding="utf-8").strip()

ICON_BLOCK_RE = re.compile(
    r"<link rel=\"icon\"[^>]*>\s*"
    r"(?:<link rel=\"apple-touch-icon\"[^>]*>\s*)?"
    r"(?:<link rel=\"manifest\"[^>]*>\s*)?"
    r"(?:<meta name=\"theme-color\"[^>]*>\s*)?",
)


def process(path: Path) -> None:
    html = path.read_text(encoding="utf-8")
    if "/favicon.ico" in html and "site.webmanifest" in html:
        print(path.relative_to(ROOT).as_posix(), "(ok)")
        return
    if '<link rel="canonical"' not in html:
        return
    html = ICON_BLOCK_RE.sub("", html)
    html = html.replace(
        '<link rel="canonical"',
        FRAG + '\n    <link rel="canonical"',
        1,
    )
    path.write_text(html, encoding="utf-8")
    print(path.relative_to(ROOT).as_posix())


def main() -> None:
    skip = {ROOT / "ustranit-zasor/index.html"}
    for p in sorted(ROOT.rglob("index.html")):
        if p in skip:
            continue
        process(p)
    if (ROOT / "404.html").is_file():
        process(ROOT / "404.html")


if __name__ == "__main__":
    main()