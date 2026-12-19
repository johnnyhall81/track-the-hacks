#!/usr/bin/env python3
"""Artwork for the TrackTheHacks.com Weekly LinkedIn Newsletter.

  python3 newsletter/make_art.py logo   OUT.png
  python3 newsletter/make_art.py header OUT.png --no 1 --week "Week to 20 December 2026" --headline "Most of the damage came through other people's doors"

logo:   1200x1200 square (LinkedIn shows it small; upload as the newsletter logo).
header: 1920x1080 edition cover. Keep the headline to about 10 words.
Uses the fonts in video/fonts and the colours in video/STYLE.md. Needs Playwright (Chromium preinstalled).
"""
import argparse, html, pathlib
from playwright.sync_api import sync_playwright

FONTS = (pathlib.Path(__file__).resolve().parent.parent / "video" / "fonts").as_uri()

def mark(size):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none">'
            '<path d="M8 11V7.6a4 4 0 018 0V11" stroke="#F4F6F9" stroke-width="2.4" stroke-linecap="round"/>'
            '<rect x="4.5" y="10.5" width="15" height="11" rx="3" fill="#FF3B30"/>'
            '<rect x="11" y="13.6" width="2" height="4.6" rx="1" fill="#0A0C10"/></svg>')

BASE = f"""
@font-face{{font-family:InterD;src:url({FONTS}/InterDisplay-Black.otf)}}
@font-face{{font-family:InterM;src:url({FONTS}/Inter-Medium.otf)}}
@font-face{{font-family:JBM;src:url({FONTS}/JetBrainsMono-Bold.ttf)}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#0A0C10;color:#F4F6F9;overflow:hidden;position:relative}}
.haze{{position:absolute;inset:0;background:
 radial-gradient(ellipse at 8% 0%,rgba(255,59,48,.30),transparent 55%),
 radial-gradient(ellipse at 100% 100%,rgba(77,163,255,.14),transparent 55%)}}
.grid{{position:absolute;inset:0;opacity:.06;background-image:
 linear-gradient(#F4F6F9 1px,transparent 1px),linear-gradient(90deg,#F4F6F9 1px,transparent 1px);background-size:60px 60px}}
.mono{{font-family:JBM;letter-spacing:.16em;text-transform:uppercase}}
"""

def logo_html():
    return f"""<html><head><style>{BASE}
body{{width:1200px;height:1200px;display:flex;flex-direction:column;align-items:center;justify-content:center}}
.name{{font-family:InterD;font-size:118px;letter-spacing:-.02em;margin-top:30px;line-height:1}}
.name span{{color:#FF3B30}}
.wk{{margin-top:34px;font-size:46px;color:#8D96A6}}
</style></head><body><div class="haze"></div><div class="grid"></div>
<div style="position:relative;display:flex;flex-direction:column;align-items:center">
{mark(460)}<div class="name">TRACK<span>THE</span>HACKS</div>
<div class="wk mono">.com · Weekly</div></div></body></html>"""

def header_html(no, week, headline):
    hl = html.escape(headline) if headline else ""
    return f"""<html><head><style>{BASE}
body{{width:1920px;height:1080px}}
.wrap{{position:absolute;left:150px;right:150px;top:150px;bottom:150px;display:flex;flex-direction:column;justify-content:space-between}}
.top{{display:flex;align-items:center;gap:28px}}
.brand{{font-family:InterD;font-size:64px;letter-spacing:-.01em}}
.brand span{{color:#FF3B30}}
.chip{{display:inline-block;background:#FF3B30;color:#0A0C10;font-size:30px;padding:12px 22px;border-radius:8px}}
.hl{{font-family:InterD;font-size:104px;line-height:1.04;letter-spacing:-.02em;max-width:1500px}}
.foot{{display:flex;justify-content:space-between;align-items:flex-end;color:#8D96A6;font-size:30px}}
.rule{{height:4px;width:160px;background:#FF3B30;margin-bottom:34px}}
</style></head><body><div class="haze"></div><div class="grid"></div>
<div class="wrap">
 <div class="top">{mark(110)}<div class="brand">TrackTheHacks<span>.com</span> Weekly</div></div>
 <div><div class="rule"></div><div class="hl">{hl}</div></div>
 <div class="foot"><div><span class="chip mono">No. {html.escape(str(no))}</span></div>
  <div class="mono">{html.escape(week)}</div></div>
</div></body></html>"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["logo", "header"])
    ap.add_argument("out")
    ap.add_argument("--no", default="1")
    ap.add_argument("--week", default="")
    ap.add_argument("--headline", default="")
    a = ap.parse_args()
    if a.kind == "logo":
        doc, w, h = logo_html(), 1200, 1200
    else:
        doc, w, h = header_html(a.no, a.week, a.headline), 1920, 1080
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": w, "height": h})
        tmp = pathlib.Path(a.out).resolve().with_suffix(".html")
        tmp.write_text(doc, encoding="utf-8")
        pg.goto(tmp.as_uri(), wait_until="load")
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        pg.screenshot(path=a.out)
        b.close()
    print(a.out)

if __name__ == "__main__":
    main()
