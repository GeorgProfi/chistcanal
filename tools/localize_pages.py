#!/usr/bin/env python3
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

PAGES = [
    "prochistka-kanalizaczii/index.html",
    "prochistka-kanalizaczii/gidrodinamicheskaya-prochistka/index.html",
    "vizvat-santehnika/index.html",
]

REPLACEMENTS = [
    ("Москва и Московская область", "Киров"),
    ("Устранение засоров и прочистка канализации в Москве и Московской области.", "Устранение засоров и прочистка канализации в Кирове и области."),
    ("Выезд мастера по Москве и области.", "Выезд мастера по Кирову и области."),
    ("Выезд мастера по Москве и МО", "Выезд мастера по Кирову и области"),
    ("Бесплатный выезд по Москве и МО", "Бесплатный выезд по Кирову и области"),
    ("в Москве и МО", "в Кирове"),
    ("в Москве и Московской области", "в Кирове и области"),
    ("Москве и МО", "Кирове"),
    ("+74951091721", "+79229194945"),
    ("+7 (495) 109-17-21", "+7 (922) 919-49-45"),
]

NAV_MARK = {
    "prochistka-kanalizaczii/index.html": (
        '<a href="/prochistka-kanalizaczii/">Прочистка канализации</a>',
        '<a href="/prochistka-kanalizaczii/" aria-current="page">Прочистка канализации</a>',
    ),
    "prochistka-kanalizaczii/gidrodinamicheskaya-prochistka/index.html": (
        '<a href="/prochistka-kanalizaczii/gidrodinamicheskaya-prochistka/">Гидропромывка</a>',
        '<a href="/prochistka-kanalizaczii/gidrodinamicheskaya-prochistka/" aria-current="page">Гидропромывка</a>',
    ),
    "vizvat-santehnika/index.html": (
        '<a href="/vizvat-santehnika/">Сантехник</a>',
        '<a href="/vizvat-santehnika/" aria-current="page">Сантехник</a>',
    ),
}


def asset_prefix(html_path: Path) -> str:
    depth = len(html_path.parent.relative_to(ROOT).parts)
    return "../" * depth + "site/"


def process(rel: str) -> None:
    path = ROOT / rel
    prefix = asset_prefix(path)
    html = path.read_text(encoding="utf-8")

    for old, new in REPLACEMENTS:
        html = html.replace(old, new)

    html = html.replace("?ver=pw-release-10", "")
    html = html.replace('"/site/', f'"{prefix}')
    html = html.replace("' /site/", f"' {prefix}")  # unlikely
    html = html.replace(", /site/", f", {prefix}")

    apple = f"{prefix}templates/assets/images/apple-touch-icon.png"
    fav_link = f'href="{prefix}templates/assets/images/favicon-32.png">'
    if "apple-touch-icon" not in html and fav_link in html:
        html = html.replace(
            fav_link,
            f'{fav_link}\n    <link rel="apple-touch-icon" sizes="180x180" href="{apple}">',
        )

    html = html.replace(
        'aria-label="Засор.рус Центр прочистки засоров"',
        'aria-label="Чистка канализации — на главную"',
    )
    html = html.replace(
        'aria-label="Центр прочистки засоров — на главную"',
        'aria-label="Чистка канализации — на главную"',
    )

    html = re.sub(
        r'(<header[\s\S]*?<img class="zr-brand__logo"[\s\S]*?)width="\d+"\s+height="\d+"',
        r'\1width="68" height="68"',
        html,
        count=1,
    )
    html = re.sub(
        r'(<footer[\s\S]*?<img class="zr-brand__logo"[\s\S]*?)width="\d+"\s+height="\d+"',
        r'\1width="80" height="80"',
        html,
        count=1,
    )

    html = re.sub(r'\s+aria-current="page"', "", html)
    old, new = NAV_MARK[rel]
    html = html.replace(old, new)

    path.write_text(html, encoding="utf-8")
    print("OK", rel, "prefix=", prefix)


if __name__ == "__main__":
    for rel in PAGES:
        process(rel)