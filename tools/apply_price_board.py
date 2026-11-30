#!/usr/bin/env python3
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SNIPPET = (ROOT / "site/templates/fragments/price-board.html").read_text(encoding="utf-8").strip()
MARKER = '<!-- zr-price-board -->'
PAGES = [
    ROOT / "ustranit-zasor/index.html",
    ROOT / "prochistka-kanalizaczii/index.html",
    ROOT / "prochistka-kanalizaczii/gidrodinamicheskaya-prochistka/index.html",
    ROOT / "vizvat-santehnika/index.html",
]

PRICE_NOTE = (
    "Цены указаны «от» и зависят от типа засора, диаметра и протяжённости труб. "
    "Точную стоимость назовём после диагностики."
)

REPLACEMENTS = [
    (">от 690 ₽</b>", ">от 1 490 ₽</b>"),
    (">от 1 290 ₽</b>", ">от 2 999 ₽</b>"),
    (">от 890 ₽</b>", ">от 1 490 ₽</b>"),
    (">от 1 190 ₽</b>", ">от 2 490 ₽</b>"),
    (">от 1 990 ₽</b>", ">от 2 990 ₽</b>"),
    (">от 2 990 ₽</b>", ">от 2 990 ₽</b>"),  # noop guard below
    ('<p class="zr-estimate__price">от 690 ₽</p>', '<p class="zr-estimate__price">от 1 490 ₽</p>'),
    ('<p class="zr-estimate__price">от 1990 ₽</p>', '<p class="zr-estimate__price">от 9 990 ₽</p>'),
    ('href="/price.pdf"', 'href="/price/"'),
]

# Specific service-list fixes (after generic)
LIST_FIXES = [
    (
        "ustranit-zasor/index.html",
        [
            (">от 1 490 ₽</b><i>→</i></a>\n<a href=\"/ustranit-zasor/ustranit-zasor-v-dome/\"", ">от 1 490 ₽</b><i>→</i></a>\n<a href=\"/ustranit-zasor/ustranit-zasor-v-dome/\""),  # noop
        ],
    ),
]


def strip_old_board(html: str) -> str:
    return re.sub(
        r"\n?<!-- zr-price-board -->[\s\S]*?<!-- /zr-price-board -->\n?",
        "\n",
        html,
    )


def insert_board(html: str) -> str:
    html = strip_old_board(html)
    if MARKER in html:
        return html
    block = f"\n{MARKER}\n{SNIPPET}\n<!-- /zr-price-board -->\n"
    if 'class="zr-section zr-section--tint zr-sewer-methods"' in html:
        return html.replace(
            '<section class="zr-section zr-section--tint zr-sewer-methods">',
            block + '<section class="zr-section zr-section--tint zr-sewer-methods">',
            1,
        )
    if 'class="zr-section zr-section--tint zr-estimate"' in html:
        return html.replace(
            '<section class="zr-section zr-section--tint zr-estimate">',
            block + '<section class="zr-section zr-section--tint zr-estimate">',
            1,
        )
    return html.replace(
        '<section class="zr-section zr-contact" id="zr-contact">',
        block + '<section class="zr-section zr-contact" id="zr-contact">',
        1,
    )


def patch_list(html: str, rel: str) -> str:
    if rel == "ustranit-zasor/index.html":
        html = html.replace(
            "Засор в трубах</strong><small>Механическая или гидродинамическая прочистка</small></span><b>от 1 490 ₽</b>",
            "Засор в трубах</strong><small>Механическая или гидродинамическая прочистка</small></span><b>от 2 499 ₽</b>",
        )
        html = html.replace(
            "Засор в частном доме</strong><small>Внутренние и наружные трубы, стояки и септики</small></span><b>от 2 999 ₽</b>",
            "Засор в частном доме</strong><small>Внутренние и наружные трубы, стояки и септики</small></span><b>от 2 999 ₽</b>",
        )
    if rel == "prochistka-kanalizaczii/index.html":
        html = re.sub(
            r"(<strong>Механическая прочистка</strong>[\s\S]*?<b>)от [^<]+(</b>)",
            r"\1от 2 490 ₽\2",
            html,
            count=1,
        )
        html = re.sub(
            r"(<strong>Гидродинамическая прочистка</strong>[\s\S]*?<b>)от [^<]+(</b>)",
            r"\1от 9 990 ₽\2",
            html,
            count=1,
        )
        html = re.sub(
            r"(<strong>Прочистка в частном доме</strong>[\s\S]*?<b>)от [^<]+(</b>)",
            r"\1от 2 999 ₽\2",
            html,
            count=1,
        )
    return html


def update_price_notes(html: str) -> str:
    return re.sub(
        r'<p class="zr-price-note">[^<]+</p>',
        f'<p class="zr-price-note">{PRICE_NOTE}</p>',
        html,
        count=1,
    )


def process(path: Path) -> None:
    rel = path.relative_to(ROOT).as_posix()
    html = path.read_text(encoding="utf-8")
    for old, new in REPLACEMENTS:
        if old == ">от 2 990 ₽</b>":
            continue
        html = html.replace(old, new)
    html = update_price_notes(html)
    html = patch_list(html, rel)
    html = insert_board(html)
    path.write_text(html, encoding="utf-8")
    print("patched", rel)


def build_price_page() -> None:
    depth_prefix = "../"  # price/ is one level deep
    head = (ROOT / "ustranit-zasor/index.html").read_text(encoding="utf-8")
    head_end = head.index("</head>")
    body_start = head.index("<body")
    head_part = head[:head_end]
    head_part = head_part.replace("../site/", f"{depth_prefix}site/")
    body_open = head[body_start : head.index(">", body_start) + 1]

    footer_start = head.index("<footer class=\"zr-footer\">")
    footer = head[footer_start:]
    footer = footer.replace('aria-current="page"', "")
    footer = footer.replace(
        '<a href="/ustranit-zasor/" aria-current="page">',
        '<a href="/ustranit-zasor/">',
    )

    nav = head[head.index("<header"): head.index("</header>") + len("</header>")]
    nav = re.sub(r'\s+aria-current="page"', "", nav)

    page = (
        f"{head_part}"
        f"<title>Прайс-лист — Чистка канализации в Кирове</title>"
        f"{head[head.index('<meta name=\"description\"'):head.index('</head>')].split('</title>',1)[-1] if False else ''}"
    )
    # simpler rebuild
    main = f"""
    <main id="zr-main" class="zr-main zr-inner-main">
    <nav class="zr-breadcrumbs" aria-label="Хлебные крошки">
        <div class="zr-container">
            <a href="/">Главная</a>
            <span aria-hidden="true">/</span>
            <span aria-current="page">Прайс-лист</span>
        </div>
    </nav>
    {SNIPPET.replace('id="zr-price"', 'id="zr-price"')}
    <section class="zr-section zr-contact" id="zr-contact">
        <div class="zr-container zr-contact__grid">
            <div>
                <p class="zr-contact__label">Связаться с диспетчером</p>
                <h2>Уточним стоимость по вашей задаче</h2>
                <p>круглосуточно. Киров.</p>
                <a class="zr-contact__phone" href="tel:+79229194945">+7 (922) 919-49-45</a>
            </div>
            <div class="zr-contact__form" id="zr-request-form">
                <h3>Оставить заявку</h3>
            </div>
        </div>
    </section>
</main>
"""
    # use template from ustranit with replacements
    template = (ROOT / "ustranit-zasor/index.html").read_text(encoding="utf-8")
    template = template.replace("../site/", f"{depth_prefix}site/")
    template = re.sub(
        r"<main id=\"zr-main\"[\s\S]*?</main>",
        main.strip(),
        template,
        count=1,
    )
    template = re.sub(
        r"<title>[^<]+</title>",
        "<title>Прайс-лист — Чистка канализации в Кирове</title>",
        template,
        count=1,
    )
    template = re.sub(r'\s+aria-current="page"', "", template)
    out = ROOT / "price/index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template, encoding="utf-8")
    print("wrote price/index.html")


if __name__ == "__main__":
    for p in PAGES:
        process(p)
    build_price_page()