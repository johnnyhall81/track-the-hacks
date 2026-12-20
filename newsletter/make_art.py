#!/usr/bin/env python3
"""Artwork for the TrackTheHacks.com Weekly LinkedIn Newsletter.

  python3 newsletter/make_art.py logo   OUT.png
  python3 newsletter/make_art.py header OUT.png --no 1 --week "Week to 20 December 2026" --headline "Most of the damage came through other people's doors"

logo:   1200x1200 square (LinkedIn shows it small; upload as the newsletter logo).
header: 1920x1080 edition cover. Keep the headline to about 10 words.
  python3 newsletter/make_art.py chart OUT.png --week-end 2026-12-20 --threat Severe
chart:  1600x900 card of the site's "Week by week" chart (incidents per week, worldwide and UK) up to that Sunday,
        with the week's numbers called out; same layout every edition so readers learn to read it.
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

def weekly_counts(week_end):
    """Incidents per week, Monday to Sunday, exactly as the site's "Week by week" chart counts them
    (rows dated from 1 Jul 2026, weeks from the Monday before, complete weeks up to week_end)."""
    import csv, datetime as dt, re
    root = pathlib.Path(__file__).resolve().parent.parent
    start = dt.date(2026, 7, 1); first = start - dt.timedelta(days=start.weekday())
    end = dt.date.fromisoformat(week_end)
    weeks = []; w = first
    while w + dt.timedelta(days=6) <= end:
        weeks.append(w); w += dt.timedelta(days=7)
    uk_re = re.compile(r"\bUK\b|United Kingdom|Britain|British")
    allc = [0] * len(weeks); ukc = [0] * len(weeks)
    for r in csv.DictReader(open(root / "data" / "incidents.csv", newline="", encoding="utf-8")):
        try: d = dt.date.fromisoformat(r["date"])
        except ValueError: continue
        if d < start or d > end: continue
        i = (d - first).days // 7
        if 0 <= i < len(weeks):
            allc[i] += 1
            if uk_re.search(r["region"]): ukc[i] += 1
    return weeks, allc, ukc

def chart_html(week_end, threat):
    """1600x900 card of the site's "Week by week" chart (same colours: worldwide #1f5f8b, UK #c27a12),
    with this week's numbers called out, for the newsletter. Same layout every week so readers learn it."""
    weeks, allc, ukc = weekly_counts(week_end)
    W, H = 1600, 900; L, R, T, B = 150, 1460, 270, 770
    top = max(25, -(-max(allc + [5]) // 25) * 25)
    n = len(weeks)
    x = lambda i: L + (R - L) * i / max(1, n - 1)
    y = lambda v: B - (B - T) * v / top
    svg = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="position:absolute;left:0;top:0">']
    for k in range(6):
        v = top * k / 5
        svg.append(f'<line x1="{L}" x2="{R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#e3e6e9" stroke-width="2"/>'
                   f'<text x="{L-18}" y="{y(v)+9:.1f}" text-anchor="end" class="ax">{int(v)}</text>')
    lm = None
    for i, w in enumerate(weeks):
        m = (w + __import__("datetime").timedelta(days=3)).strftime("%b")
        if m != lm:
            lm = m; svg.append(f'<text x="{x(i):.1f}" y="{B+46}" text-anchor="middle" class="ax">{m}</text>')
    pa = " ".join(("M" if i == 0 else "L") + f"{x(i):.1f} {y(v):.1f}" for i, v in enumerate(allc))
    pu = " ".join(("M" if i == 0 else "L") + f"{x(i):.1f} {y(v):.1f}" for i, v in enumerate(ukc))
    svg.append(f'<path d="{pa} L{x(n-1):.1f} {y(0):.1f} L{x(0):.1f} {y(0):.1f} Z" fill="#1f5f8b" opacity=".08"/>')
    svg.append(f'<path d="{pa}" fill="none" stroke="#1f5f8b" stroke-width="6" stroke-linejoin="round"/>')
    svg.append(f'<path d="{pu}" fill="none" stroke="#c27a12" stroke-width="6" stroke-linejoin="round"/>')
    for i, v in enumerate(allc): svg.append(f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="7" fill="#1f5f8b"/>')
    for i, v in enumerate(ukc): svg.append(f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="6" fill="#c27a12"/>')
    xl = x(n - 1)
    svg.append(f'<circle cx="{xl:.1f}" cy="{y(allc[-1]):.1f}" r="13" fill="#1f5f8b" stroke="#fff" stroke-width="5"/>')
    svg.append(f'<circle cx="{xl:.1f}" cy="{y(ukc[-1]):.1f}" r="11" fill="#c27a12" stroke="#fff" stroke-width="5"/>')
    svg.append('</svg>')
    prev = allc[-2] if n > 1 else 0
    chg = (f"{'up' if allc[-1] >= prev else 'down'} from {prev} the week before") if n > 1 else ""
    wk = weeks[-1]; wk_lbl = f"{wk.day}–{(wk + __import__('datetime').timedelta(days=6)).strftime('%-d %b %Y')}"
    thr = html.escape(threat.upper()) if threat else ""
    return f"""<html><head><style>{BASE}
@font-face{{font-family:InterB;src:url({FONTS}/Inter-Bold.otf)}}
@font-face{{font-family:InterS;src:url({FONTS}/Inter-SemiBold.otf)}}
body{{width:{W}px;height:{H}px;background:#ffffff;color:#17212b;font-family:InterM}}
.ax{{font:26px InterM;fill:#5b6670}}
.head{{position:absolute;left:{L-60}px;right:70px;top:56px;display:flex;justify-content:space-between;align-items:flex-start}}
.t{{font-family:InterB;font-size:52px;letter-spacing:-.01em}}
.s{{font-size:26px;color:#5b6670;margin-top:8px}}
.leg{{display:flex;gap:30px;font-size:26px;color:#5b6670;margin-top:22px}}
.leg i{{display:inline-block;width:26px;height:8px;border-radius:4px;margin-right:10px;vertical-align:middle}}
.call{{text-align:right}}
.call .n{{font-family:InterB;font-size:80px;line-height:1;color:#1f5f8b}}
.call .n em{{font-style:normal;font-size:56px;margin-left:12px}}
.call .n span{{color:#c27a12;font-size:56px;margin-left:26px}}
.call .l{{font-size:24px;color:#5b6670;margin-top:8px}}
.thr{{display:inline-block;margin-top:14px;background:#17212b;color:#fff;font-family:JBM;font-size:20px;letter-spacing:.14em;padding:8px 14px;border-radius:6px}}
.thr b{{color:#FF3B30}}
.foot{{position:absolute;left:{L-60}px;right:70px;bottom:38px;display:flex;justify-content:space-between;font-size:24px;color:#8a949d}}
.foot .u{{font-family:InterS;color:#1f5f8b}}
</style></head><body>
{''.join(svg)}
<div class="head"><div><div class="t">Week by week</div>
 <div class="s">Incidents logged each week since July 2026</div>
 <div class="leg"><span><i style="background:#1f5f8b"></i>Worldwide</span><span><i style="background:#c27a12"></i>UK</span></div></div>
 <div class="call"><div class="n">{allc[-1]}<em>worldwide</em><span>{ukc[-1]} UK</span></div>
 <div class="l">week of {html.escape(wk_lbl)}{', ' + html.escape(chg) if chg else ''}</div>
 {f'<div class="thr">THREAT LEVEL <b>{thr}</b></div>' if thr else ''}</div></div>
<div class="foot"><span>Track the Hacks · every incident sourced</span><span class="u">Full dashboard: trackthehacks.com</span></div>
</body></html>"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["logo", "header", "chart"])
    ap.add_argument("out")
    ap.add_argument("--no", default="1")
    ap.add_argument("--week", default="")
    ap.add_argument("--headline", default="")
    ap.add_argument("--week-end", default="", help="chart: the Sunday the edition covers, YYYY-MM-DD")
    ap.add_argument("--threat", default="", help="chart: threat level shown on the card, e.g. Severe")
    a = ap.parse_args()
    if a.kind == "logo":
        doc, w, h = logo_html(), 1200, 1200
    elif a.kind == "chart":
        doc, w, h = chart_html(a.week_end, a.threat), 1600, 900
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
