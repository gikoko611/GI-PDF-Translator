#!/usr/bin/env python3
from pathlib import Path
import re
import html
import markdown
from weasyprint import HTML

ROOT = Path(__file__).resolve().parent
CHAPTER_DIR = ROOT / "chapters"

# A few earlier drafts share chapter numbers. Keep the final continuity versions.
PREFERRED = {
    7: "07-ဓာတ်ပုံထဲက-ခြောက်ယောက်မြောက်သူ.md",
    20: "20-သေတ္တာထဲက-အစ်ကို.md",
    21: "21-နာမည်မရှိသော-အစ်ကို.md",
    22: "22-အမည်စာရင်း၏-မျှော်စင်.md",
}

by_number = {}
for path in CHAPTER_DIR.glob("*.md"):
    match = re.match(r"^(\d+)-", path.name)
    if match:
        by_number.setdefault(int(match.group(1)), []).append(path)

missing = [n for n in range(1, 93) if n not in by_number]
if missing:
    raise SystemExit(f"Missing chapter numbers: {missing}")

chapters = []
for number in range(1, 93):
    candidates = by_number[number]
    preferred_name = PREFERRED.get(number)
    chosen = next((p for p in candidates if p.name == preferred_name), None) if preferred_name else None
    if chosen is None:
        if len(candidates) != 1:
            raise SystemExit(f"Ambiguous chapter {number}: {[p.name for p in candidates]}")
        chosen = candidates[0]
    chapters.append(chosen)

parts = []
toc = []
for number, path in enumerate(chapters, 1):
    source = path.read_text(encoding="utf-8")
    match = re.search(r"^##\s+(.+)$", source, re.MULTILINE)
    title = match.group(1).strip() if match else f"အခန်း {number}"
    anchor = f"chapter-{number:02d}"
    toc.append(f'<li><a href="#{anchor}">{html.escape(title)}</a></li>')
    rendered = markdown.markdown(source, extensions=["extra", "sane_lists"])
    parts.append(f'<section class="chapter" id="{anchor}">{rendered}</section>')

document = """<!doctype html>
<html lang="my"><head><meta charset="utf-8">
<style>
@page { size: A5; margin: 12mm 11mm 13mm;
  @bottom-center { content: counter(page); font-family: "Noto Sans Myanmar"; font-size: 8pt; color: #777; } }
html, body { font-family: "Noto Sans Myanmar", "Myanmar Text", sans-serif; }
body { font-size: 9.3pt; line-height: 1.55; color: #171717; text-align: justify; }
h1 { font-size: 15pt; text-align: center; margin: 0 0 18pt; line-height: 1.6; }
h2 { font-size: 12.5pt; text-align: center; margin: 0 0 16pt; }
p { margin: 0 0 5.5pt; text-indent: 1em; }
.chapter { page-break-before: always; }
.cover { page-break-after: always; height: 210mm; display: flex; flex-direction: column; justify-content: center; text-align: center; }
.cover h1 { font-size: 22pt; }
.subtitle { font-size: 12pt; margin-top: 16pt; }
.toc { page-break-after: always; }
.toc ol { columns: 2; column-gap: 12mm; padding-left: 1.5em; }
.toc li { break-inside: avoid; margin: 0 0 4pt; font-size: 9pt; }
.toc a { color: #222; text-decoration: none; }
.toc a::after { content: leader(".") target-counter(attr(href), page); }
</style></head><body>
<div class="cover"><h1>ရိုးမတောင်၏ မဟာပရလောက</h1>
<div class="subtitle">တောတွင်းစွန့်စားခန်း • ဂမ္ဘီရလျှို့ဝှက်သည်းဖို</div>
<div class="subtitle">မူရင်းမြန်မာဝတ္ထု</div>
<div class="subtitle">အခန်းပေါင်း ၉၂ ခန်း</div></div>
<section class="toc"><h1>မာတိကာ</h1><ol>""" + "".join(toc) + """</ol></section>
""" + "\n".join(parts) + "</body></html>"

out = ROOT / "dist" / "ရိုးမတောင်၏-မဟာပရလောက.pdf"
out.parent.mkdir(parents=True, exist_ok=True)
HTML(string=document, base_url=str(ROOT)).write_pdf(out)
print(f"Included chapters: {len(chapters)}")
print(f"Created: {out} ({out.stat().st_size:,} bytes)")
