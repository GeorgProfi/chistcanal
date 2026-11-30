#!/usr/bin/env python3
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECTION = re.compile(
    r"\s*<section class=\"zr-section zr-contact\" id=\"zr-contact\">[\s\S]*?</section>\s*",
)

for p in ROOT.rglob("index.html"):
    if "site" in p.parts:
        continue
    html = p.read_text(encoding="utf-8")
    html = SECTION.sub("\n", html)
    html = html.replace('href="#zr-contact"', 'href="tel:+79229194945"')
    html = html.replace('href="#zr-request-form"', 'href="tel:+79229194945"')
    p.write_text(html, encoding="utf-8")
    print(p.relative_to(ROOT))