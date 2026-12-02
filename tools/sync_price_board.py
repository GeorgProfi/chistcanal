#!/usr/bin/env python3
"""Sync price board fragment and footer link across all site pages."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNIPPET = (ROOT / "site/templates/fragments/price-board.html").read_text(encoding="utf-8").strip()
PRICE_NOTE = (
    "Цены указаны «от» и зависят от типа засора, диаметра и протяжённости труб. "
    "Точную стоимость назовём после диагностики."
)


def page_paths() -> list[Path]:
    skip = {ROOT / "ustranit-zasor/index.html"}
    return sorted(p for p in ROOT.rglob("index.html") if p not in skip)


PAGES = page_paths()

BOARD_RE = re.compile(
    r"<!-- zr-price-board -->[\s\S]*?<!-- /zr-price-board -->",
    re.MULTILINE,
)
BOARD_SECTION_RE = re.compile(
    r'<section class="zr-section zr-section--tint zr-price-board"[\s\S]*?</section>\s*',
    re.MULTILINE,
)


def insert_or_replace_board(html: str, with_markers: bool = True) -> str:
    block = SNIPPET
    if with_markers:
        block = f"<!-- zr-price-board -->\n{SNIPPET}\n<!-- /zr-price-board -->"
    if BOARD_RE.search(html):
        return BOARD_RE.sub(block, html, count=1)
    if BOARD_SECTION_RE.search(html):
        return BOARD_SECTION_RE.sub(block + "\n", html, count=1)
    return html


def fix_notes(html: str) -> str:
    html = re.sub(
        r'<p class="zr-price-note">[^<]*</p>',
        f'<p class="zr-price-note">{PRICE_NOTE}</p>',
        html,
    )
    return html


def fix_footer(html: str) -> str:
    html = html.replace('href="/price.pdf"', 'href="/price/"')
    return html


def fix_estimates(html: str) -> str:
    html = html.replace('<p class="zr-estimate__price">от 690 ₽</p>', '<p class="zr-estimate__price">от 1 490 ₽</p>')
    html = html.replace('<p class="zr-estimate__price">от 1990 ₽</p>', '<p class="zr-estimate__price">от 9 990 ₽</p>')
    html = html.replace('<p class="zr-estimate__price">от 1490 ₽</p>', '<p class="zr-estimate__price">от 1 490 ₽</p>')
    return html


def main() -> None:
    for path in sorted(PAGES):
        html = path.read_text(encoding="utf-8")
        html = fix_footer(html)
        html = fix_notes(html)
        html = fix_estimates(html)
        with_markers = path.parent.name != "price"
        html = insert_or_replace_board(html, with_markers=with_markers)
        path.write_text(html, encoding="utf-8")
        print(path.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()