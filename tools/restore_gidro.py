#!/usr/bin/env python3
"""Localize gidro page and align header/footer with ustranit-zasor."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GIDRO = ROOT / "prochistka-kanalizaczii/gidrodinamicheskaya-prochistka/index.html"
USTRANIT = ROOT / "ustranit-zasor/index.html"
PREFIX = "../../site/"

NAV_USTRANIT = """            <nav class="zr-nav" id="zr-menu" aria-label="Основная навигация">
                <a href="/ustranit-zasor/">Устранение засоров</a>
                <a href="/prochistka-kanalizaczii/gidrodinamicheskaya-prochistka/">Гидропромывка</a>
</nav>"""

NAV_GIDRO = """            <nav class="zr-nav" id="zr-menu" aria-label="Основная навигация">
                <a href="/ustranit-zasor/">Устранение засоров</a>
                <a href="/prochistka-kanalizaczii/gidrodinamicheskaya-prochistka/" aria-current="page">Гидропромывка</a>
</nav>"""

FOOTER_SERVICES = """                <h2>Услуги</h2>
                <a href="/ustranit-zasor/">Устранение засоров</a>
                <a href="/prochistka-kanalizaczii/gidrodinamicheskaya-prochistka/">Гидродинамическая прочистка</a>
                <a href="/ustranit-zasor/teleinspekcziya/">Телеинспекция</a>"""

REPLACEMENTS = [
    ("Москва и Московская область", "Киров"),
    ("Москве и МО", "Кирове"),
    ("+74951091721", "+79229194945"),
    ("+7 (495) 109-17-21", "+7 (922) 919-49-45"),
    ("в Москве и Московской области", "в Кирове и области"),
    ("Устранение засоров и прочистка канализации в Москве и Московской области.", "Устранение засоров и прочистка канализации в Кирове и области."),
]


def localize_raw(html: str) -> str:
    for a, b in REPLACEMENTS:
        html = html.replace(a, b)
    html = html.replace("?ver=pw-release-10", "")
    html = html.replace('"/site/', f'"{PREFIX}')
    html = html.replace(", /site/", f", {PREFIX}")
    html = re.sub(r"<title>[^<]+</title>", "<title>Гидродинамическая прочистка в Кирове — Чистка канализации</title>", html, count=1)
    html = html.replace('href="#zr-contact"', 'href="tel:+79229194945"')
    return html


def replace_header(html: str, nav: str) -> str:
    u = USTRANIT.read_text(encoding="utf-8")
    header = re.search(r'<header class="zr-header"[\s\S]*?</header>', u).group(0)
    header = re.sub(r"<nav class=\"zr-nav\"[\s\S]*?</nav>", nav, header, count=1)
    header = header.replace("../site/", PREFIX)
    return re.sub(r'<header class="zr-header"[\s\S]*?</header>', header, html, count=1)


def fix_breadcrumbs(html: str) -> str:
    return re.sub(
        r'<nav class="zr-breadcrumbs"[\s\S]*?</nav>',
        """<nav class="zr-breadcrumbs" aria-label="Хлебные крошки">
        <div class="zr-container">
            <a href="/ustranit-zasor/">Главная</a>
            <span aria-hidden="true">/</span>
            <span aria-current="page">Гидродинамическая прочистка</span>
        </div>
    </nav>""",
        html,
        count=1,
    )


def fix_footer(html: str) -> str:
    html = re.sub(
        r"<h2>Услуги</h2>[\s\S]*?(?=<h2>Контакты</h2>)",
        FOOTER_SERVICES + "\n",
        html,
        count=1,
    )
    html = html.replace('href="/price/"', 'href="/ustranit-zasor/#zr-price"')
    html = html.replace('href="/price.pdf"', 'href="/ustranit-zasor/#zr-price"')
    html = re.sub(
        r'<a class="zr-brand zr-brand--footer" href="[^"]*"',
        '<a class="zr-brand zr-brand--footer" href="/ustranit-zasor/"',
        html,
        count=1,
    )
    return html


def main() -> None:
    html = GIDRO.read_text(encoding="utf-8")
    html = localize_raw(html)
    html = replace_header(html, NAV_GIDRO)
    html = fix_breadcrumbs(html)
    html = fix_footer(html)
    GIDRO.write_text(html, encoding="utf-8")

  # post-process
    for script in ("remove_contact_section.py",):
        subprocess.run([sys.executable, str(ROOT / "tools" / script)], check=True)
    subprocess.run([sys.executable, str(ROOT / "tools" / "sync_price_board.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "tools" / "ensure_price_all_pages.py")], check=True)

    # ustranit nav
    u = USTRANIT.read_text(encoding="utf-8")
    u = re.sub(r"<nav class=\"zr-nav\"[\s\S]*?</nav>", NAV_USTRANIT, u, count=1)
    u = re.sub(
        r"<h2>Услуги</h2>[\s\S]*?(?=<h2>Контакты</h2>)",
        FOOTER_SERVICES + "\n",
        u,
        count=1,
    )
    USTRANIT.write_text(u, encoding="utf-8")

    html = GIDRO.read_text(encoding="utf-8")
    html = replace_header(html, NAV_GIDRO)
    GIDRO.write_text(html, encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "tools" / "update_header.py")], check=True)

    print("gidro restored")


if __name__ == "__main__":
    main()