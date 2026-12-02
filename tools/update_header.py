#!/usr/bin/env python3
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MESSENGERS = (ROOT / "site/templates/fragments/header-messengers.html").read_text(encoding="utf-8").rstrip()

MESSENGERS_RE = re.compile(
    r"\s*<div class=\"zr-header__messengers\"[\s\S]*?</div>\s*\n?",
)
BUTTON_RE = re.compile(
    r'\s*<a class="zr-button zr-button--small" href="[^"]+">Вызвать мастера</a>\s*',
)

PAGES = [
    ROOT / "index.html",
    ROOT / "ustranit-zasor/index.html",
    ROOT / "prochistka-kanalizaczii/gidrodinamicheskaya-prochistka/index.html",
]
for p in PAGES:
    html = p.read_text(encoding="utf-8")
    html = MESSENGERS_RE.sub("\n", html)
    html = BUTTON_RE.sub("\n            " + MESSENGERS + "\n", html, count=1)
    if "zr-header__messengers" not in html:
        html = re.sub(
            r'(class="zr-header__contact">[\s\S]*?</div>\s*\n)',
            r"\1            " + MESSENGERS + "\n",
            html,
            count=1,
        )
    html = re.sub(r'\s*<a href="/contacts/">Контакты</a>\s*', "\n", html)
    p.write_text(html, encoding="utf-8")
    print(p.relative_to(ROOT))