#!/usr/bin/env python3
from pathlib import Path
import re
import html
import markdown
from weasyprint import HTML, CSS

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
DIST.mkdir(exist_ok=True)
files = sorted(
    ROOT.glob("season-*/*episode-*.md"),
    key=lambda p: (
        int(re.search(r"season-(\d+)", str(p)).group(1)),
        int(re.search(r"episode-(\d+)", p.name).group(1))
    )
)
if len(files) != 300:
    raise SystemExit(f"Expected 300 episode files, found {len(files)}")

parts, toc = [], []
for path in files:
    season = int(re.search(r"season-(\d+)", str(path)).group(1))
    ep = int(re.search(r"episode-(\d+)", path.name).group(1))
    raw = path.read_text(encoding="utf-8")
    lines = raw.splitlines()
    headings = [(i, line) for i, line in enumerate(lines) if line.startswith("#")]
    if not headings:
        raise SystemExit(f"Missing title: {path}")
    title_idx, title_line = headings[0]
    if title_line.lower().startswith("# episode") and ":" in title_line:
        title = title_line.split(":", 1)[1].strip()
    elif title_line.startswith("# ရာသီ") and len(headings) > 1 and headings[1][1].startswith("## "):
        title_idx, title_line = headings[1]
        title = re.sub(r"^#+\\s*", "", title_line).strip()
    else:
        title = re.sub(r"^#+\\s*", "", title_line).strip()
    if not title:
        raise SystemExit(f"Missing title: {path}")
    anchor = f"s{season:02d}e{ep:02d}"
    toc.append(f'<li><a href="#{anchor}">Season {season} · Episode {ep}: {html.escape(title)}</a></li>')
    body = "\n".join(line for i, line in enumerate(lines) if i != title_idx)
    body_html = markdown.markdown(body, extensions=["extra", "sane_lists"])
    parts.append(f'<section class="episode" id="{anchor}"><h1>Season {season} · Episode {ep}</h1><h2>{html.escape(title)}</h2>{body_html}</section>')

document = f"""<!doctype html><html lang="my"><head><meta charset="utf-8"><title>နတ်ဘုရားတို့၏ နောက်ဆုံးသွေး</title></head><body>
<section class="cover"><div class="kicker">G.I KO KO PRESENTS</div><h1>နတ်ဘုရားတို့၏ နောက်ဆုံးသွေး</h1><h2>THE LAST BLOOD OF THE GODS</h2><p>မူရင်းမြန်မာ Mythic Action-Fantasy ဝတ္ထုရှည်</p><p>15 Seasons · 300 Episodes</p><div class="mark">G.I</div></section>
<section class="contents"><h1>မာတိကာ</h1><ol>{''.join(toc)}</ol></section>
{''.join(parts)}
</body></html>"""
css = CSS(string="""
@font-face { font-family: 'NotoMyanmar'; src: local('Noto Sans Myanmar'); }
@page { size: A5; margin: 18mm 16mm 20mm 18mm;
 @bottom-center { content: counter(page); font-family: 'NotoMyanmar'; font-size: 8pt; color: #777; } }
@page:first { @bottom-center { content: ''; } }
body { font-family: 'NotoMyanmar', sans-serif; font-size: 10.5pt; line-height: 1.72; color: #211d19; }
.cover { page-break-after: always; height: 170mm; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; color:#332514; }
.cover h1 { font-size:27pt; margin:18mm 0 5mm; }
.cover h2 { font-size:14pt; letter-spacing:1px; }
.cover p { font-size:11pt; }
.kicker { letter-spacing:3px; font-size:10pt; color:#9a7738; }
.mark { margin-top:18mm; font-size:42pt; font-weight:bold; color:#b28a43; }
.contents { page-break-after:always; }
.contents h1 { font-size:20pt; }
.contents li { font-size:8.5pt; line-height:1.5; margin:1.2mm 0; }
a { color:#55452d; text-decoration:none; }
.episode { page-break-before:always; }
.episode h1 { font-size:11pt; color:#98743b; border-bottom:0.5pt solid #c6ae7b; padding-bottom:3mm; }
.episode h2 { font-size:18pt; margin:8mm 0 10mm; line-height:1.5; }
p { text-align:justify; margin:0 0 3.5mm; }
""")
out = DIST / "The-Last-Blood-of-the-Gods-Myanmar.pdf"
HTML(string=document, base_url=str(ROOT)).write_pdf(out, stylesheets=[css], presentational_hints=True)
print(f"PDF={out}")
print(f"EPISODES={len(files)}")
print(f"BYTES={out.stat().st_size}")
