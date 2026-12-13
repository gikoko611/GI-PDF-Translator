# Final PDF build trigger: render the complete 20-chapter manuscript.
#!/usr/bin/env python3
from pathlib import Path
import re, html
import markdown
from weasyprint import HTML

ROOT = Path(__file__).resolve().parent
CHAPTER_DIR = ROOT / "chapters"
OUT = ROOT / "dist" / "အမှောင်၏_နောက်ဆုံးဘုရင်.pdf"

files = []
for path in CHAPTER_DIR.glob("*.md"):
    match = re.match(r"^(\d+)-", path.name)
    if match:
        files.append((int(match.group(1)), path))
files.sort(key=lambda item: item[0])

if len(files) != 20:
    raise SystemExit(f"Expected exactly 20 long chapters; found {len(files)}")
expected = list(range(1, 21))
actual = [number for number, _ in files]
if actual != expected:
    raise SystemExit(f"Chapter numbering must be 01-20; found {actual}")

toc, body = [], []
for number, path in files:
    source = path.read_text(encoding="utf-8")
    match = re.search(r"^#\s+(.+)$", source, re.M)
    title = match.group(1).strip() if match else f"အခန်း {number}"
    anchor = f"chapter-{number:02d}"
    toc.append(f'<li><a href="#{anchor}">{html.escape(title)}</a></li>')
    body.append(
        f'<section class="chapter" id="{anchor}">'
        + markdown.markdown(source, extensions=["extra", "sane_lists"])
        + "</section>"
    )

document = """<!doctype html>
<html lang="my"><head><meta charset="utf-8"><style>
@page { size: A5; margin: 14mm 13mm 15mm;
  @bottom-center { content: counter(page); font-family: "Noto Sans Myanmar"; font-size: 8pt; color: #8b8179; }
}
html, body { font-family: "Noto Sans Myanmar", "Myanmar Text", sans-serif; }
body { font-size: 10pt; line-height: 1.72; color: #211b1b; text-align: justify; }
.cover { page-break-after: always; height: 210mm; margin: -14mm -13mm -15mm; }
.cover img { width: 100%; height: 100%; object-fit: cover; display: block; }
.toc { page-break-after: always; }
.toc h1 { text-align: center; font-size: 19pt; margin: 12mm 0; }
.toc ol { columns: 2; column-gap: 9mm; padding-left: 1.6em; }
.toc li { break-inside: avoid; margin-bottom: 8pt; font-size: 9pt; }
.toc a { color: #34242b; text-decoration: none; }
.toc a::after { content: leader('.') target-counter(attr(href), page); }
.chapter { page-break-before: always; }
.chapter h1 { text-align: center; font-size: 17pt; line-height: 1.7; margin: 0 0 14pt; }
.chapter h2 { text-align: center; font-size: 14pt; line-height: 1.8; margin: 0 0 20pt; color: #49313b; }
p { margin: 0 0 8pt; text-indent: 1.25em; orphans: 2; widows: 2; }
</style></head><body>
<div class="cover"><img src="cover.svg" alt="အမှောင်၏ နောက်ဆုံးဘုရင် — Powered by အိုင်ကိုကို"></div>
<section class="toc"><h1>မာတိကာ</h1><ol>""" + "".join(toc) + """</ol></section>
""" + "\n".join(body) + """
</body></html>"""

OUT.parent.mkdir(parents=True, exist_ok=True)
HTML(string=document, base_url=str(ROOT)).write_pdf(OUT)
print(f"Included long chapters: {len(files)}")
print(f"Created: {OUT} ({OUT.stat().st_size:,} bytes)")
