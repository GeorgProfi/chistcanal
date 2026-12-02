#!/usr/bin/env python3
"""Place unified price board on every page (after hero). Remove legacy lists."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNIPPET = (ROOT / "site/templates/fragments/price-board.html").read_text(encoding="utf-8").strip()
BLOCK = f"<!-- zr-price-board -->\n{SNIPPET}\n<!-- /zr-price-board -->"


def page_paths() -> list[Path]:
    skip = {ROOT / "ustranit-zasor/index.html"}
    return sorted(p for p in ROOT.rglob("index.html") if p not in skip)


PAGES = page_paths()

BOARD_RE = re.compile(r"\n?<!-- zr-price-board -->[\s\S]*?<!-- /zr-price-board -->\n?")
OVERVIEW_RE = re.compile(
    r"\s*<section class=\"zr-section zr-overview-services\">[\s\S]*?</section>\s*",
)
SERVICE_LIST_RE = re.compile(r"\s*<div class=\"zr-service-list\">[\s\S]*?</div>\s*")
INNER_HERO_RE = re.compile(
    r"(<section class=\"zr-inner-hero\">[\s\S]*?</section>)(\s*)",
)


def update_estimates(html: str) -> str:
    return html.replace(
        '<p class="zr-estimate__price">от 9 990 ₽</p>',
        '<p class="zr-estimate__price">от 3 990 ₽</p>',
    )


def process(path: Path) -> None:
    html = path.read_text(encoding="utf-8")
    html = BOARD_RE.sub("\n", html)
    html = OVERVIEW_RE.sub("\n", html)
    html = SERVICE_LIST_RE.sub("\n", html)
    html = update_estimates(html)

    if "<!-- zr-price-board -->" in html:
        path.write_text(html, encoding="utf-8")
        print(path.relative_to(ROOT).as_posix(), "(already)")
        return

    if path.parent.name == "price":
        return  # dedicated page, maintain manually / via rebuild

    if INNER_HERO_RE.search(html):
        html = INNER_HERO_RE.sub(rf"\1\2\n{BLOCK}\n", html, count=1)

    path.write_text(html, encoding="utf-8")
    print(path.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    for p in sorted(PAGES):
        process(p)