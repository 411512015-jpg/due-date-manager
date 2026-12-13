"""把 docs/ 下的 Markdown 轉成 PDF。

用法：python scripts/md_to_pdf.py [檔案名稱.md]
預設：90秒腳本.md
"""

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
name = sys.argv[1] if len(sys.argv) > 1 else "90秒腳本.md"
MD = DOCS / name
OUT = DOCS / (MD.stem + ".pdf")

raw = MD.read_text(encoding="utf-8")

# --- 簡易 Markdown → HTML（只涵蓋本檔用到的語法）---
import html as h
import re

lines = raw.split("\n")
body = []
in_list = False
in_quote = False


def close_list():
    global in_list
    if in_list:
        body.append("</ul>")
        in_list = False


def close_quote():
    global in_quote
    if in_quote:
        body.append("</blockquote>")
        in_quote = False


def inline(t: str) -> str:
    t = h.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    return t


for ln in lines:
    if ln.startswith("# "):
        close_list(); close_quote()
        body.append(f"<h1>{inline(ln[2:])}</h1>")
    elif ln.startswith("## "):
        close_list(); close_quote()
        body.append(f"<h2>{inline(ln[3:])}</h2>")
    elif ln.startswith("> "):
        close_list()
        if not in_quote:
            body.append("<blockquote>"); in_quote = True
        body.append(f"<p>{inline(ln[2:])}</p>")
    elif ln.startswith("- "):
        close_quote()
        if not in_list:
            body.append("<ul>"); in_list = True
        body.append(f"<li>{inline(ln[2:])}</li>")
    elif ln.strip() == "---":
        close_list(); close_quote()
        body.append("<hr>")
    elif ln.strip() == "":
        close_list(); close_quote()
    else:
        close_quote()
        body.append(f"<p>{inline(ln)}</p>")
close_list(); close_quote()

CSS = """
@page { size: A4; margin: 16mm 15mm; }
* { box-sizing: border-box; }
body {
  margin: 0; color: #1c2a22;
  font-family: "Microsoft JhengHei", "Noto Sans TC", sans-serif;
  font-size: 10.5pt; line-height: 1.75;
}
h1 {
  font-size: 22pt; margin: 0 0 4mm; color: #14251c;
  letter-spacing: -.02em; border-bottom: 2.5pt solid #0aa95a; padding-bottom: 3mm;
}
h2 {
  font-size: 13.5pt; margin: 6mm 0 2mm; color: #087a42;
  background: #eef6f0; border-left: 3.5pt solid #0aa95a;
  padding: 1.6mm 3mm; border-radius: 0 2mm 2mm 0;
  page-break-after: avoid;
}
p { margin: 0 0 2.5mm; text-align: justify; }
strong { color: #067a3f; }
blockquote {
  margin: 0 0 5mm; padding: 2.5mm 4mm; background: #f4f3ec;
  border-left: 3pt solid #c9d3cb; border-radius: 0 2mm 2mm 0;
  color: #4a5a51; font-size: 9.6pt;
}
blockquote p { margin: 0; }
ul { margin: 0 0 3mm 5mm; padding: 0; }
li { margin: 0 0 1.6mm; }
code {
  font-family: Consolas, monospace; font-size: 9.2pt;
  background: #eef4ef; color: #174d2c; padding: .3mm 1.4mm; border-radius: 1.5mm;
}
hr { border: 0; border-top: 1pt solid #d8ded9; margin: 6mm 0; }
"""

doc = f"<!doctype html><html lang='zh-Hant'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(body)}</body></html>"

html_path = DOCS / "_腳本暫存.html"
html_path.write_text(doc, encoding="utf-8")

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page()
    page.goto(html_path.as_uri())
    page.pdf(path=str(OUT), format="A4", print_background=True,
             margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
    browser.close()

html_path.unlink()
print("saved:", OUT)
