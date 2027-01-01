"""Builds one share page per recipe: a title and photo for link previews, then a redirect to the recipe in the cookbook.

Usage: python build.py SOURCE_DIR
SOURCE_DIR holds the cookbook's own files: cooks.json, <book>.json and <book>/<n>.jpg (sheets of 4 x 5 photos).
"""
import json, sys
from html import escape
from pathlib import Path
from PIL import Image

SITE = "https://daniel1maymon.github.io/cookbook/"
BOOK = "https://claude.ai/artifact/FrPYVpdrDiqtEK6tbXqhkd#"
src, out = Path(sys.argv[1]), Path(__file__).parent
(out / "img").mkdir(exist_ok=True)

PAGE = """<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="utf-8"><title>{title}</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<meta property="og:type" content="article"><meta property="og:site_name" content="ספר המתכונים">
<meta property="og:title" content="{title}"><meta property="og:description" content="{intro}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{site}img/{key}.jpg">
<meta property="og:image:width" content="{w}"><meta property="og:image:height" content="{h}">
<meta name="twitter:card" content="summary_large_image">
<script>location.replace("{target}")</script>
<style>body{{margin:0;padding:24px;font:18px/1.5 system-ui,sans-serif;text-align:center}}img{{max-width:100%;border-radius:18px}}</style>
</head><body><a href="{target}"><img src="img/{key}.jpg" alt=""><h1>{title}</h1></a></body></html>
"""

def key(book, r):  # must match link() in the cookbook page
    return book + "-r-" + r["id"].replace("-", "-d").replace("_", "-u")

count = 0
for cook in json.loads((src / "cooks.json").read_text()):
    book, sheets = cook["key"], {}
    for r in json.loads((src / f"{book}.json").read_text()):
        n, k = r["n"], key(book, r)
        sheet = sheets.setdefault(n // 20, Image.open(src / book / f"{n // 20 + 1}.jpg").convert("RGB"))
        w, h, i = sheet.width // 4, sheet.height // 5, n % 20
        tile = sheet.crop((i % 4 * w, i // 4 * h, (i % 4 + 1) * w, (i // 4 + 1) * h))
        tile.save(out / "img" / f"{k}.jpg", quality=84, optimize=True)
        (out / f"{k}.html").write_text(PAGE.format(title=escape(r["he"]["title"]), intro=escape(r["he"]["intro"]),
            url=SITE + k, site=SITE, key=k, w=w, h=h, target=BOOK + k))
        count += 1
(out / "index.html").write_text(f'<!DOCTYPE html><meta charset="utf-8"><title>ספר המתכונים</title><script>location.replace("{BOOK[:-1]}")</script><a href="{BOOK[:-1]}">ספר המתכונים</a>\n')
(out / ".nojekyll").touch()
print(count, "pages")
