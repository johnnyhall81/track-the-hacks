#!/usr/bin/env python3
"""Render a Track the Hacks Instagram image post (single card or carousel) from a JSON spec.

usage: python3 social/make_post.py social/posts/<file>.json <outdir>
Writes <outdir>/<slug>-1.png ... (1080x1350), <outdir>/caption.txt and <outdir>/contact.png.
"""
import json, os, sys, urllib.parse
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
if spec['kind'] == 'card':
    pages = [dict(spec['card'], mode='card', date_label=spec.get('date_label', ''), seed=0)]
else:
    n = len(spec['slides'])
    assert 2 <= n <= 10, 'a carousel needs 2-10 slides'
    pages = [dict(s, mode='slide', page=f'{i+1}/{n}', seed=i) for i, s in enumerate(spec['slides'])]
files = []
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1350})
    for i, d in enumerate(pages):
        url = 'file://' + os.path.join(HERE, 'card.html') + '#' + urllib.parse.quote(json.dumps(d))
        pg.goto('about:blank'); pg.goto(url); pg.wait_for_function("document.title==='ready'"); pg.wait_for_timeout(400)
        over = pg.evaluate("(()=>{const w=document.getElementById('w');return w.scrollHeight>w.clientHeight+2})()")
        if over: print(f'WARNING: page {i+1} text overflows; shorten it')
        f = os.path.join(out, f"{spec['slug']}-{i+1}.png"); pg.screenshot(path=f); files.append(f)
    b.close()
ims = [Image.open(f).resize((540, 675)) for f in files]
sheet = Image.new('RGB', (550 * len(ims) - 10, 675), '#222')
for i, im in enumerate(ims): sheet.paste(im, (i * 550, 0))
sheet.save(os.path.join(out, 'contact.png'))
open(os.path.join(out, 'caption.txt'), 'w').write(spec['caption'] + '\n\n' + ' '.join(spec['hashtags']) + '\n')
print('\n'.join(files))
