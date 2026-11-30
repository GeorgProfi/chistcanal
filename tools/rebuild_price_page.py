#!/usr/bin/env python3
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNIPPET = (ROOT / "site/templates/fragments/price-board.html").read_text(encoding="utf-8").strip()
base = (ROOT / "vizvat-santehnika/index.html").read_text(encoding="utf-8")

head = re.search(r".*</head>", base, re.S).group(0)
head = re.sub(
    r"<title>[^<]+</title>",
    "<title>Прайс-лист — Чистка канализации в Кирове</title>",
    head,
)

skip = re.search(
    r'<body class="zr-redesign-active zr-redesign-inner">\s*<a class="zr-skip-link"[^>]*>.*?</a>',
    base,
    re.S,
).group(0)

header = re.search(r'<header class="zr-header"[\s\S]*?</header>', base).group(0)
header = re.sub(r'\s+aria-current="page"', "", header)
header = header.replace(
    '<a href="/price/">Прайс</a>',
    '<a href="/price/" aria-current="page">Прайс</a>',
)

contact = re.search(
    r'<section class="zr-section zr-contact" id="zr-contact">[\s\S]*?</section>',
    base,
).group(0)
footer = re.search(r'<footer class="zr-footer"[\s\S]*?</html>', base).group(0)

main = f"""<main id="zr-main" class="zr-main zr-inner-main">
    <nav class="zr-breadcrumbs" aria-label="Хлебные крошки">
        <div class="zr-container">
            <a href="/">Главная</a>
            <span aria-hidden="true">/</span>
            <span aria-current="page">Прайс-лист</span>
        </div>
    </nav>
{SNIPPET}
{contact}
</main>"""

page = f"{head}\n{skip}\n    {header}\n    {main}\n    {footer}\n"
(ROOT / "price/index.html").write_text(page, encoding="utf-8")
print("ok")