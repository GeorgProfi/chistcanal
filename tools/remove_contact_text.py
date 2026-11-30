#!/usr/bin/env python3
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAT = re.compile(
    r"\s*<div>\s*<p class=\"zr-contact__label\">[\s\S]*?</div>\s*(?=<div class=\"zr-contact__form\")"
)

for p in ROOT.rglob("index.html"):
    if "site" in p.parts:
        continue
    text = p.read_text(encoding="utf-8")
    new = PAT.sub("\n            ", text)
    if new != text:
        p.write_text(new, encoding="utf-8")
        print(p.relative_to(ROOT))