#!/usr/bin/env python3
from pathlib import Path
import re, html
import markdown
from weasyprint import HTML

ROOT = Path(__file__).resolve().parent
CHAPTER_DIR = ROOT / "chapters"
by_number = {}
for path in CHAPTER_DIR.glob("*.md"):
    m = re.match(r"^(\\d+)-", path.name)
    if m:
        n = int(m.group(1))
        if n in by_number:
            raise SystemExit(f"Duplicate chapter number {n}: {by_number[n].name}, {path.name}")
        by_number[n] = path
if not by_number:
    raise SystemExit("No chapters found")
expected = list(range(1, max(by_number) + 1))
missing = [n for n in expected if n not in by_number]
if missing:
    raise SystemExit(f"Missing chapter numbers: {missing}")
chapters = [by_number[n] for n in expected]
parts, toc = [], []
for n, path in enumerate(chapters, 1):
    source = path.read_text(encoding="utf-8")
    m = re.search(r"^##\\s+(.+)$", source, re.M)
    title = m.group(1).strip() if m else f"အခန်း {n}"
    anchor = f"chapter-{n:02d}"
    toc.append(f'<li><a href="#{anchor}">{html.escape(title)}</a></li>')
    parts.append(f'<section class="chapter" id="{anchor}">{markdown.markdown(source, extensions=["extra", "sane_lists"])}</section>')
document = '''<!doctype html><html lang="my"><head><meta charset="utf-8"><style>
@page { size:A5; margin:13mm 12mm 14mm; @bottom-center { content:counter(page); font-family:"Noto Sans Myanmar"; font-size:8pt; color:#777; } }
html,body { font-family:"Noto Sans Myanmar","Myanmar Text",sans-serif; }
body { font-size:9.5pt; line-height:1.65; color:#171717; text-align:justify; }
h1 { font-size:18pt; text-align:center; line-height:1.7; }
h2 { font-size:13pt; text-align:center; line-height:1.7; margin:0 0 18pt; }
p { margin:0 0 7pt; text-indent:1.2em; }
.cover { page-break-after:always; height:210mm; display:flex; flex-direction:column; justify-content:center; text-align:center; }
.cover .sub { font-size:12pt; margin-top:18pt; }
.toc { page-break-after:always; }
.toc ol { columns:2; column-gap:10mm; padding-left:1.5em; }
.toc li { break-inside:avoid; margin-bottom:5pt; font-size:8.5pt; }
.toc a { color:#222; text-decoration:none; }
.toc a::after { content:leader('.') target-counter(attr(href),page); }
.chapter { page-break-before:always; }
</style></head><body>
<div class="cover"><h1>နောက်ဆုံးမိုးသောက်ချိန်</h1><div class="sub">ရှင်သန်ရေး • ကမ္ဘာပျက်ပြီးနောက် လူသားတို့၏ခရီး</div><div class="sub">ဗဟုသုတနှင့် စွန့်စားခန်းပါဝင်သော မူရင်းမြန်မာဝတ္ထု</div></div>
<section class="toc"><h1>မာတိကာ</h1><ol>''' + ''.join(toc) + '''</ol></section>''' + '\\n'.join(parts) + '</body></html>'
out = ROOT / "dist" / "နောက်ဆုံးမိုးသောက်ချိန်.pdf"
out.parent.mkdir(parents=True, exist_ok=True)
HTML(string=document, base_url=str(ROOT)).write_pdf(out)
print(f"Included chapters: {len(chapters)}")
print(f"Created: {out} ({out.stat().st_size:,} bytes)")
