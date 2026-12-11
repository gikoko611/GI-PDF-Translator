#!/usr/bin/env python3
from pathlib import Path
import html
import markdown
from weasyprint import HTML

ROOT = Path(__file__).resolve().parent
CHAPTERS = sorted((ROOT / "chapters").glob("*.md"))
if not CHAPTERS:
    raise SystemExit("No chapter files found")

parts = []
for path in CHAPTERS:
    source = path.read_text(encoding="utf-8")
    parts.append('<section class="chapter">' + markdown.markdown(source, extensions=["extra", "sane_lists"]) + '</section>')

document = """<!doctype html>
<html lang="my"><head><meta charset="utf-8">
<style>
@page { size: A5; margin: 17mm 16mm 18mm;
  @bottom-center { content: counter(page); font-family: "Noto Sans Myanmar"; font-size: 8pt; color: #777; } }
html, body { font-family: "Noto Sans Myanmar", "Myanmar Text", sans-serif; }
body { font-size: 10.5pt; line-height: 1.85; color: #171717; text-align: justify; }
h1 { font-size: 17pt; text-align: center; margin: 0 0 18pt; line-height: 1.6; }
h2 { font-size: 14pt; text-align: center; margin: 0 0 16pt; }
p { margin: 0 0 8pt; text-indent: 1.2em; }
.chapter { page-break-before: always; }
.cover { page-break-after: always; height: 210mm; display: flex; flex-direction: column; justify-content: center; text-align: center; }
.cover h1 { font-size: 25pt; }
.subtitle { font-size: 12pt; margin-top: 16pt; }
</style></head><body>
<div class="cover"><h1>ရိုးမတောင်၏ မဟာပရလောက</h1>
<div class="subtitle">တောတွင်းစွန့်စားခန်း • ဂမ္ဘီရလျှို့ဝှက်သည်းဖို</div>
<div class="subtitle">မူရင်းမြန်မာဝတ္ထု</div></div>
""" + "\n".join(parts) + "</body></html>"

out = ROOT / "dist" / "ရိုးမတောင်၏-မဟာပရလောက.pdf"
out.parent.mkdir(parents=True, exist_ok=True)
HTML(string=document, base_url=str(ROOT)).write_pdf(out)
print(f"Created: {out} ({out.stat().st_size:,} bytes)")
