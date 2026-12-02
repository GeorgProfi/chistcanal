#!/usr/bin/env python3
"""Generate catalog hub/leaf pages from site/catalog.json, sync nav, footer, sitemap."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from xml.dom import minidom
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "site/catalog.json"
DOMAIN = "https://zasor43.ru"

FRAG_ANALYTICS = (ROOT / "site/templates/fragments/analytics-head.html").read_text(encoding="utf-8").rstrip()
FRAG_PRICE = (ROOT / "site/templates/fragments/price-board.html").read_text(encoding="utf-8").strip()
FRAG_MESSENGERS = (ROOT / "site/templates/fragments/header-messengers.html").read_text(encoding="utf-8").rstrip()

NAV_LINKS = [
    ("/", "Главная"),
    ("/ustranenie-zasorov/", "Засоры"),
    ("/prochistka-kanalizaczii/", "Прочистка"),
    ("/uslugi/", "Услуги"),
    ("/organizaciyam/", "Организациям"),
    ("/ceny/", "Цены"),
]


@dataclass
class PageRef:
    path: str
    title: str
    kind: str
    priority: float
    parent_path: str | None = None


def asset_prefix(rel_dir: str) -> str:
    if not rel_dir:
        return "/"
    depth = len(Path(rel_dir).parts)
    return ("../" * depth) if depth else "/"


def site_url(path: str) -> str:
    if path == "/":
        return f"{DOMAIN}/"
    return f"{DOMAIN}/{path}" if not path.endswith("/") else f"{DOMAIN}/{path}"


def join_path(*parts: str) -> str:
    return "/".join(p.strip("/") for p in parts if p) + "/"


def nav_active_href(current_path: str) -> str:
    if current_path == "/":
        return "/"
    best = "/"
    best_len = 0
    for href, _ in NAV_LINKS:
        if href == "/":
            continue
        if current_path == href or current_path.startswith(href):
            if len(href) > best_len:
                best = href
                best_len = len(href)
    return best


def render_nav(current_path: str) -> str:
    active = nav_active_href(current_path)
    lines = ['            <nav class="zr-nav" id="zr-menu" aria-label="Основная навигация">']
    for href, label in NAV_LINKS:
        if href == active:
            lines.append(f'                <a href="{href}" aria-current="page">{label}</a>')
        else:
            lines.append(f'                <a href="{href}">{label}</a>')
    lines.append("</nav>")
    return "\n".join(lines)


def footer_services() -> str:
    links = [
        ("/", "Главная"),
        ("/ustranenie-zasorov/", "Устранение засоров"),
        ("/prochistka-kanalizaczii/", "Прочистка канализации"),
        ("/uslugi/", "Дополнительные услуги"),
        ("/organizaciyam/", "Организациям"),
        ("/ceny/", "Цены"),
        ("/raboty/", "Наши работы"),
    ]
    return "\n".join(f'                <a href="{h}">{t}</a>' for h, t in links)


def breadcrumbs(crumbs: list[tuple[str, str]]) -> str:
    parts = ['    <nav class="zr-breadcrumbs" aria-label="Хлебные крошки">', "        <div class=\"zr-container\">"]
    for i, (href, label) in enumerate(crumbs):
        if i == len(crumbs) - 1:
            parts.append(f'            <span aria-current="page">{label}</span>')
        else:
            parts.append(f'            <a href="{href}">{label}</a>')
            parts.append('            <span aria-hidden="true">/</span>')
    parts.append("        </div>")
    parts.append("    </nav>")
    return "\n".join(parts)


def checks_html(items: list[str]) -> str:
    return "\n".join(f"                                    <li>{x}</li>" for x in items)


def scope_html(items: list[str]) -> str:
    return "\n".join(f'                            <li><span aria-hidden="true">✓</span>{x}</li>' for x in items)


def catalog_grid(children: list[tuple[str, str, str]]) -> str:
    cards = []
    for href, title, desc in children:
        cards.append(
            f"""            <article class="zr-catalog-card">
                <h3><a href="{href}">{title}</a></h3>
                <p>{desc}</p>
                <a class="zr-catalog-card__more" href="{href}">Подробнее</a>
            </article>"""
        )
    return f"""    <section class="zr-section zr-section--tint zr-catalog-hub">
        <div class="zr-container">
            <div class="zr-catalog-grid">
{chr(10).join(cards)}
            </div>
        </div>
    </section>"""


def leaf_body(child: dict, section_title: str, section_path: str) -> str:
    price = child.get("price_from", "1 490")
    checks = child.get("checks") or []
    scope = child.get("scope") or []
    return f"""
{breadcrumbs([("/", "Главная"), (f"/{section_path}/", section_title), ("", child["title"])])}
    <section class="zr-inner-hero">
        <img class="zr-inner-hero__image skip-lazy"
             src="{{{{ap}}}}site/templates/assets/images/hero.jpg"
             width="1024"
             height="682"
             loading="eager"
             decoding="async"
             fetchpriority="high"
             alt="">
        <div class="zr-inner-hero__veil"></div>
        <div class="zr-container zr-inner-hero__content">
            <p class="zr-hero__status"><span></span> Киров</p>
            <h1>{child["h1"]}</h1>
            <p class="zr-inner-hero__lead">{child["lead"]}</p>
            <ul class="zr-checks zr-checks--inner">
{checks_html(checks)}
                            </ul>
            <div class="zr-actions">
                <a class="zr-button" href="tel:+79229194945">Бесплатная консультация</a>
                <a class="zr-button zr-button--ghost" href="tel:+79229194945">+7 (922) 919-49-45</a>
            </div>
        </div>
    </section>

<!-- zr-price-board -->
{FRAG_PRICE}
<!-- /zr-price-board -->
<section class="zr-section zr-service-detail">
    <div class="zr-container zr-detail-intro">
        <div>
            <h2>Что входит в услугу</h2>
            <p>Подберём способ под тип объекта и согласуем цену до начала работ.</p>
        </div>
        <ul class="zr-scope-list">
{scope_html(scope)}
        </ul>
    </div>
</section>

<section class="zr-section zr-section--tint zr-estimate">
    <div class="zr-container zr-estimate-grid">
        <div>
            <h2>Стоимость: {child["title"]}</h2>
            <p class="zr-estimate__price">от {price} ₽</p>
            <p>Итоговая цена фиксируется после осмотра и до начала работ.</p>
        </div>
        <dl class="zr-cost-factors">
            <div><dt>Доступ</dt><dd>Сложность подхода к месту работ</dd></div>
            <div><dt>Объём</dt><dd>Количество точек и протяжённость участка</dd></div>
            <div><dt>Состояние</dt><dd>Материал, износ и конфигурация коммуникаций</dd></div>
            <div><dt>Метод</dt><dd>Нужное оборудование и расходные материалы</dd></div>
        </dl>
    </div>
</section>

<section class="zr-section zr-process zr-inner-process">
    <div class="zr-container zr-process__grid">
        <div class="zr-process__intro">
            <h2>Как проходит работа</h2>
            <p>Стоимость и способ согласуются до начала. Оплата — после выполнения и проверки.</p>
        </div>
        <ol class="zr-steps">
            <li><span>1</span><div><strong>Заявка</strong><p>Позвоните или оставьте номер на сайте.</p></div></li>
            <li><span>2</span><div><strong>Диагностика</strong><p>Мастер определит причину, объём и стоимость.</p></div></li>
            <li><span>3</span><div><strong>Работа и проверка</strong><p>Выполним работу, проверим результат и выдадим документы.</p></div></li>
        </ol>
    </div>
</section>"""


def special_body(page_type: str, title: str, intro: str, ap: str) -> str:
    if page_type == "prices":
        return f"""
{breadcrumbs([("/", "Главная"), ("", title)])}
    <section class="zr-inner-hero zr-inner-hero--compact">
        <div class="zr-container zr-inner-hero__content">
            <h1>{title}</h1>
            <p class="zr-inner-hero__lead">{intro}</p>
        </div>
    </section>
<!-- zr-price-board -->
{FRAG_PRICE}
<!-- /zr-price-board -->
    <p class="zr-container zr-catalog-note">Полный прайс на главной: <a href="/#zr-price">перейти к блоку цен</a>.</p>"""
    if page_type == "works":
        return f"""
{breadcrumbs([("/", "Главная"), ("", title)])}
    <section class="zr-inner-hero zr-inner-hero--compact">
        <div class="zr-container zr-inner-hero__content">
            <h1>{title}</h1>
            <p class="zr-inner-hero__lead">{intro}</p>
        </div>
    </section>
    <section class="zr-section zr-section--tint">
        <div class="zr-container">
            <p>Фотоотчёты добавляем по мере выполнения объектов. Нужна консультация по вашему случаю — <a href="tel:+79229194945">позвоните нам</a>.</p>
        </div>
    </section>"""
    return ""


def hub_body(section: dict, children: list[tuple[str, str, str]], ap: str) -> str:
    return f"""
{breadcrumbs([("/", "Главная"), ("", section["title"])])}
    <section class="zr-inner-hero zr-inner-hero--compact">
        <div class="zr-container zr-inner-hero__content">
            <h1>{section["title"]}</h1>
            <p class="zr-inner-hero__lead">{section["hub_intro"]}</p>
        </div>
    </section>
{catalog_grid(children)}"""


def render_page(
    *,
    rel_dir: str,
    title_seo: str,
    description: str,
    canonical_path: str,
    current_path: str,
    main_html: str,
) -> str:
    ap = asset_prefix(rel_dir)
    if ap == "/":
        css = "/site/templates/assets/site.css"
        js = "/site/templates/assets/site.js"
        fav = "/site/templates/assets/images/favicon-32.png"
        logo = "/site/templates/assets/images/zasor-logo.png"
        price_link = "/#zr-price"
    else:
        css = f"{ap}site/templates/assets/site.css"
        js = f"{ap}site/templates/assets/site.js"
        fav = f"{ap}site/templates/assets/images/favicon-32.png"
        logo = f"{ap}site/templates/assets/images/zasor-logo.png"
        price_link = "/#zr-price"

    main_html = main_html.replace("{{ap}}", ap)

    return f"""<!doctype html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <title>{title_seo} — Чистка канализации</title><meta name="description" content="{description}"><meta name="robots" content="index,follow,max-image-preview:large"><meta name="generator" content="Zasor CMS"><link rel="canonical" href="{site_url(canonical_path)}"><link rel="icon" type="image/png" sizes="32x32" href="{fav}"><link rel="stylesheet" href="{css}">{FRAG_ANALYTICS}
<!-- calltouch -->
</head>
<body class="zr-redesign-active zr-redesign-inner">
    <a class="zr-skip-link" href="#zr-main">Перейти к содержанию</a>
    <header class="zr-header" data-zr-header>
        <div class="zr-container zr-header__row">
            <a class="zr-brand" href="/" aria-label="Чистка канализации — на главную">
                <img class="zr-brand__logo"
                     src="{logo}"
                     width="68"
                     height="68"
                     alt=""
                     aria-hidden="true"
                     decoding="async">
            </a>
            <button class="zr-menu-toggle" type="button" aria-expanded="false" aria-controls="zr-menu">
                <span></span><span></span><span></span>
                <span class="screen-reader-text">Открыть меню</span>
            </button>

{render_nav(current_path)}

            <div class="zr-header__contact">
                <span>круглосуточно</span>
                <a href="tel:+79229194945">+7 (922) 919-49-45</a>
            </div>
            {FRAG_MESSENGERS}
        </div>
    </header>
    <main id="zr-main" class="zr-main zr-inner-main">
{main_html}
</main>
    <footer class="zr-footer">
        <div class="zr-container zr-footer__grid">
            <div>
                <a class="zr-brand zr-brand--footer" href="/" aria-label="Чистка канализации — на главную">
                    <img class="zr-brand__logo"
                         src="{logo}"
                         width="80"
                         height="80"
                         alt=""
                         aria-hidden="true"
                         loading="lazy"
                         decoding="async">
                </a>
                <p>Устранение засоров и прочистка канализации в Кирове и области.</p>
            </div>
            <div>
                <h2>Каталог</h2>
{footer_services()}
                <h2>Контакты</h2>
                <a class="zr-footer__phone" href="tel:+79229194945">+7 (922) 919-49-45</a>
                <a href="mailto:chistcanal43@gmail.com">chistcanal43@gmail.com</a>
                <span>круглосуточно</span>
                <span>Киров</span>
            </div>
            <div>
                <h2>Документы</h2>
                <a href="{price_link}">Прайс-лист</a>
            </div>
        </div>
        <div class="zr-container zr-footer__legal">
            <span>© 2026 Центр прочистки засоров</span>
            <span>Информационный сервис не является лицом, непосредственно выполняющим работы.</span>
        </div>
    </footer>

    <div class="zr-mobile-cta" aria-label="Быстрая связь">
        <a href="tel:+79229194945" aria-label="Оставить заявку" title="Оставить заявку">
            <svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M4 3h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H8l-6 4V5a2 2 0 0 1 2-2Z"/><g fill="var(--zr-green)"><circle cx="7" cy="11" r="1.5"/><circle cx="12" cy="11" r="1.5"/><circle cx="17" cy="11" r="1.5"/></g></svg>
        </a>
        <a href="tel:+79229194945" aria-label="Позвонить" title="Позвонить">
            <svg class="zr-mobile-cta__phone" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M6.62 10.79a15.05 15.05 0 0 0 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1C10.61 21 3 13.39 3 4c0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2Z"/></svg>
        </a>
    </div>
    <noscript><div><img src="https://mc.yandex.ru/watch/83326219" style="position:absolute;left:-9999px" alt=""></div></noscript>
    <script defer src="{js}"></script></body>
</html>
"""


def footer_catalog_column() -> str:
    return f"""            <div>
                <h2>Каталог</h2>
{footer_services()}
                <h2>Контакты</h2>"""


def patch_chrome(html: str, current_path: str, rel_dir: str) -> str:
    nav = render_nav(current_path)
    html = re.sub(r"<nav class=\"zr-nav\"[\s\S]*?</nav>", nav, html, count=1)
    html = re.sub(
        r"<div>\s*<h2>(?:Услуги|Каталог)</h2>[\s\S]*?<h2>Контакты</h2>",
        footer_catalog_column(),
        html,
        count=1,
    )
    return html


def home_catalog_section(sections: list[dict]) -> str:
    hub_links: list[tuple[str, str, str]] = []
    for s in sections:
        slug = s["slug"]
        intro = s.get("hub_intro") or s.get("title", "")
        hub_links.append((f"/{slug}/", s["title"], intro[:120] + ("…" if len(intro) > 120 else "")))
    return f"""<!-- zr-catalog-home -->
<section class="zr-section zr-section--tint" id="zr-catalog">
    <div class="zr-container">
        <div class="zr-section-head">
            <h2>Каталог услуг</h2>
            <p>Все направления по запросам клиентов: от засора в раковине до обслуживания организаций.</p>
        </div>
        <div class="zr-catalog-grid">
{chr(10).join(
    f'''            <article class="zr-catalog-card">
                <h3><a href="{h}">{t}</a></h3>
                <p>{d}</p>
                <a class="zr-catalog-card__more" href="{h}">Смотреть раздел</a>
            </article>'''
    for h, t, d in hub_links
)}
        </div>
    </div>
</section>
<!-- /zr-catalog-home -->"""


def write_sitemap(urls: list[PageRef]) -> None:
    root_el = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for ref in urls:
        url = ET.SubElement(root_el, "url")
        ET.SubElement(url, "loc").text = site_url(ref.path)
        ET.SubElement(url, "changefreq").text = "monthly" if ref.kind == "leaf" else "weekly"
        ET.SubElement(url, "priority").text = f"{ref.priority:.1f}"
    rough = ET.tostring(root_el, encoding="unicode")
    pretty = minidom.parseString(rough).toprettyxml(indent="  ", encoding="UTF-8")
    lines = pretty.decode("utf-8").splitlines()
    out = '<?xml version="1.0" encoding="UTF-8"?>\n' + "\n".join(lines[1:])
    (ROOT / "sitemap.xml").write_text(out + "\n", encoding="utf-8")


def main() -> None:
    data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    sections: list[dict] = data["sections"]
    refs: list[PageRef] = [PageRef("/", "Главная", "home", 1.0)]

    for section in sections:
        slug = section["slug"]
        sec_path = f"{slug}/"
        sec_dir = ROOT / slug
        page_type = section.get("type")

        if page_type in ("prices", "works"):
            body = special_body(page_type, section["title"], section.get("hub_intro", ""), "../")
            html = render_page(
                rel_dir=slug,
                title_seo=section["title"],
                description=section.get("hub_intro", section["title"]),
                canonical_path=sec_path,
                current_path=f"/{sec_path}",
                main_html=body,
            )
            sec_dir.mkdir(parents=True, exist_ok=True)
            (sec_dir / "index.html").write_text(html, encoding="utf-8")
            print(sec_dir / "index.html")
            refs.append(PageRef(sec_path, section["title"], "hub", 0.7))
            continue

        children = section.get("children") or []
        child_links: list[tuple[str, str, str]] = []
        for child in children:
            child_slug = child["slug"]
            child_path = join_path(slug, child_slug)
            child_links.append((f"/{child_path}", child["title"], child.get("lead", child.get("description", ""))[:100]))

            child_dir = ROOT / slug / child_slug
            out_file = child_dir / "index.html"
            if child.get("preserve") and out_file.is_file():
                existing = out_file.read_text(encoding="utf-8")
                existing = patch_chrome(existing, f"/{child_path}", f"{slug}/{child_slug}")
                crumbs = breadcrumbs(
                    [("/", "Главная"), (f"/{slug}/", section["title"]), ("", child["title"])]
                )
                existing = re.sub(
                    r'<nav class="zr-breadcrumbs"[\s\S]*?</nav>',
                    crumbs,
                    existing,
                    count=1,
                )
                out_file.write_text(existing, encoding="utf-8")
                print(out_file, "(chrome)")
            else:
                body = leaf_body(child, section["title"], slug)
                html = render_page(
                    rel_dir=f"{slug}/{child_slug}",
                    title_seo=child.get("title_seo", child["title"]),
                    description=child["description"],
                    canonical_path=child_path,
                    current_path=f"/{child_path}",
                    main_html=body,
                )
                out_file.parent.mkdir(parents=True, exist_ok=True)
                out_file.write_text(html, encoding="utf-8")
                print(out_file)
            refs.append(PageRef(child_path, child["title"], "leaf", 0.8))

        hub_html = render_page(
            rel_dir=slug,
            title_seo=section["title"],
            description=section["hub_intro"],
            canonical_path=sec_path,
            current_path=f"/{sec_path}",
            main_html=hub_body(section, child_links, "../"),
        )
        sec_dir.mkdir(parents=True, exist_ok=True)
        (sec_dir / "index.html").write_text(hub_html, encoding="utf-8")
        print(sec_dir / "index.html")
        refs.append(PageRef(sec_path, section["title"], "hub", 0.85))

    # Home page: nav, footer, catalog block
    index = ROOT / "index.html"
    html = index.read_text(encoding="utf-8")
    html = patch_chrome(html, "/", "")
    catalog = home_catalog_section(sections)
    html = re.sub(
        r"\n?<!-- zr-catalog-home -->[\s\S]*?<!-- /zr-catalog-home -->\n?",
        "\n",
        html,
    )
    marker = "<!-- /zr-price-board -->"
    if marker in html and "<!-- zr-catalog-home -->" not in html:
        html = html.replace(marker, marker + "\n" + catalog, 1)
    index.write_text(html, encoding="utf-8")
    print("index.html")

    # Gidro already patched if preserve; other legacy pages
    for legacy in (ROOT / "ustranit-zasor/index.html",):
        if legacy.is_file():
            legacy.write_text(
                patch_chrome(legacy.read_text(encoding="utf-8"), "/", "ustranit-zasor"),
                encoding="utf-8",
            )
            print(legacy)

    write_sitemap(refs)
    print("sitemap.xml")


if __name__ == "__main__":
    main()