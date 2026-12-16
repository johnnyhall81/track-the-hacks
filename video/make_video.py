#!/usr/bin/env python3
"""Track the Hacks: render a narrated vertical (1080x1920) news video from a script JSON.

Usage:  python3 video/make_video.py SCRIPT.json OUT_DIR
Needs:  ffmpeg, Pillow, numpy, soundfile, kokoro-onnx (pip), and the Kokoro model files
        (downloaded to ~/.cache/tth-tts on first use from the kokoro-onnx GitHub release).
Writes: OUT_DIR/<slug>.mp4 and OUT_DIR/caption.txt
See video/README.md for the script format.
"""
import sys, os, json, math, subprocess, shutil, urllib.request
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, 'fonts')
W, H, FPS = 1080, 1920, 30
PAD = 0.35
SR = 24000
MODEL_DIR = os.path.expanduser('~/.cache/tth-tts')
MODEL_URLS = {
    'kokoro-v1.0.onnx': 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx',
    'voices-v1.0.bin': 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin',
}

BLACK = os.path.join(FONTS, 'InterDisplay-Black.otf')
BOLD = os.path.join(FONTS, 'Inter-Bold.otf')
SEMI = os.path.join(FONTS, 'Inter-SemiBold.otf')
MED = os.path.join(FONTS, 'Inter-Medium.otf')
ANTON = os.path.join(FONTS, 'Anton-Regular.ttf')
MONO = os.path.join(FONTS, 'DejaVuSansMono-Bold.ttf')

BG = (10, 12, 16); WHITE = (245, 246, 248); GREY = (150, 156, 168); CARD = (22, 26, 33); LINE = (38, 44, 54)
COLORS = {'red': (255, 59, 48), 'amber': (255, 184, 0), 'green': (52, 199, 89), 'blue': (10, 132, 255),
          'white': WHITE, 'grey': GREY}
RED, AMBER = COLORS['red'], COLORS['amber']
def C(name, default='red'):
    return COLORS.get(name or default, COLORS[default])

_fc = {}
def F(path, size):
    k = (path, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def back(x):
    x = max(0.0, min(1.0, x)); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def word_times(text, dur):
    words = text.split()
    wts = [len(w) + 2 + (5 if w[-1] in '.?!' else 3 if w[-1] in ',;:' else 0) for w in words]
    tot = sum(wts); t = 0; out = []
    for w, x in zip(words, wts):
        out.append((w, t / tot * dur)); t += x
    return out

def cue(text, dur, keyword, default):
    if not keyword: return default
    for w, t in word_times(text, dur):
        if keyword.lower() in w.lower(): return t
    return default

def fit(d, text, path, size, maxw):
    while d.textlength(text, font=F(path, size)) > maxw and size > 20: size -= 2
    return F(path, size)

def wrap(d, text, font, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

# ---------------- drawing ----------------
def background(t):
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    off = (t * 18) % 90
    for x in range(0, W + 90, 90): d.line([(x, 0), (x, H)], fill=(17, 20, 26), width=1)
    for y in range(-90, H + 90, 90): d.line([(0, y + off), (W, y + off)], fill=(17, 20, 26), width=1)
    glow = Image.new('RGB', (W // 4, H // 4), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cx = W // 8 + math.sin(t * 0.5) * 60; cy = H // 8 + math.cos(t * 0.35) * 80
    gd.ellipse([cx - 160, cy - 160, cx + 160, cy + 160], fill=(70, 10, 10))
    glow = glow.filter(ImageFilter.GaussianBlur(40)).resize((W, H))
    return ImageChops.add(im, glow)

def chrome(im, gt, total, datelabel):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 10], fill=(30, 34, 42))
    d.rectangle([0, 0, int(W * min(1, gt / total)), 10], fill=RED)
    pulse = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(gt * 6)); r = 13
    d.ellipse([70, 112 - r, 70 + 2 * r, 112 + r], fill=tuple(int(c * pulse) for c in RED))
    d.text((112, 112), 'TRACK THE HACKS', font=F(BLACK, 44), fill=WHITE, anchor='lm')
    d.text((W - 70, 112), datelabel.upper(), font=fit(d, datelabel.upper(), MONO, 26, 380), fill=GREY, anchor='rm')
    d.line([(70, 160), (W - 70, 160)], fill=LINE, width=2)

def chip(d, text, col):
    f = fit(d, text.upper(), MONO, 32, W - 200)
    w = d.textlength(text.upper(), font=f)
    d.rounded_rectangle([70, 220, 70 + w + 44, 278], radius=10, fill=col)
    d.text((92, 249), text.upper(), font=f, fill=(10, 10, 12), anchor='lm')

def card(im, y, big, label, sub, t0, t, col, h):
    p = ease((t - t0) / 0.35)
    if p <= 0: return
    layer = Image.new('RGBA', (W - 140, h + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([0, 0, W - 141, h], radius=22, fill=CARD + (255,), outline=LINE + (255,), width=2)
    d.rectangle([0, 0, 10, h], fill=col + (255,))
    lx = 44
    if big:
        bf = fit(d, big, ANTON, 104, 260)
        d.text((40, h // 2), big, font=bf, fill=col + (255,), anchor='lm')
        lx = 40 + max(200, int(d.textlength(big, font=bf))) + 34
    maxw = W - 140 - lx - 30
    lf = F(BOLD, 44)
    lines = wrap(d, label, lf, maxw)
    if len(lines) > 2: lf = F(BOLD, 38); lines = wrap(d, label, lf, maxw)
    sl = wrap(d, sub, F(MED, 32), maxw) if sub else []
    lh = lf.size + 10
    tot = len(lines) * lh + len(sl) * 42
    yy = h // 2 - tot // 2
    for ln in lines: d.text((lx, yy), ln, font=lf, fill=WHITE + (255,)); yy += lh
    for ln in sl: d.text((lx, yy + 4), ln, font=F(MED, 32), fill=GREY + (255,)); yy += 42
    layer.putalpha(layer.getchannel('A').point(lambda v: int(v * p)))
    im.paste(layer, (int(70 + (1 - p) * 500), y), layer)

def big_text(d, xy, text, size, col, p, anchor='mm', maxw=W - 140):
    if p <= 0: return
    f = fit(d, text, ANTON, size, maxw)
    s = f.size * (0.6 + 0.4 * back(p))
    d.text(xy, text, font=F(ANTON, s), fill=col, anchor=anchor)

def captions(im, text, dur, t):
    wt = word_times(text, dur)
    pages, cur = [], []
    for i, (w, s) in enumerate(wt):
        cur.append(i)
        if len(cur) >= 4 or (w[-1] in '.,?!;:' and len(cur) >= 2): pages.append(cur); cur = []
    if cur: pages.append(cur)
    act = max([i for i, (w, s) in enumerate(wt) if s <= t] or [0])
    page = next(p for p in pages if act in p)
    d = ImageDraw.Draw(im)
    f = F(BLACK, 68); sp = 22; maxw = W - 200
    lines = [[]]; lw = 0
    for i in page:
        w = d.textlength(wt[i][0].upper(), font=f)
        if lw + w > maxw and lines[-1]: lines.append([]); lw = 0
        lines[-1].append(i); lw += w + sp
    y = 1390 - (len(lines) - 1) * 44
    for ln in lines:
        tw = sum(d.textlength(wt[i][0].upper(), font=f) for i in ln) + sp * (len(ln) - 1)
        x = (W - tw) / 2
        for i in ln:
            w = wt[i][0].upper()
            d.text((x, y), w, font=f, fill=AMBER if i == act else WHITE, anchor='lm', stroke_width=8, stroke_fill=(0, 0, 0))
            x += d.textlength(w, font=f) + sp
        y += 88

# --------------- scene types ---------------
def headline(d, sc, t):
    """Optional headline: {'big': '20', 'text': 'BREACHES', 'sub': '...'} or {'line1','line2','line2_color'}"""
    hd = sc.get('headline') or {}
    if 'big' in hd:
        big_text(d, (70, 300), hd['big'], 300, WHITE, t / 0.35, anchor='la', maxw=420)
        nx = 70 + d.textlength(hd['big'], font=fit(d, hd['big'], ANTON, 300, 420)) + 40
        if t > 0.2:
            d.text((nx, 470), hd.get('text', '').upper(), font=fit(d, hd.get('text', '').upper(), BLACK, 92, W - 70 - nx), fill=WHITE, anchor='lm')
            if hd.get('sub'): d.text((nx + 4, 560), hd['sub'], font=F(MED, 40), fill=GREY, anchor='lm')
        return 700
    if 'line1' in hd:
        d.text((70, 370), hd['line1'].upper(), font=fit(d, hd['line1'].upper(), BLACK, 110, W - 140), fill=WHITE, anchor='lm')
        if hd.get('line2') and t > 0.25:
            d.text((70, 490), hd['line2'].upper(), font=fit(d, hd['line2'].upper(), BLACK, 110, W - 140), fill=C(hd.get('line2_color'), 'red'), anchor='lm')
        return 640 if hd.get('line2') else 520
    return 330

def s_hook(im, sc, t, dur):
    d = ImageDraw.Draw(im)
    num = str(sc['number'])
    if num.isdigit():
        n = int(num); shown = str(int(round(n * ease(t / 1.3))))
    else: shown = num
    big_text(d, (W // 2, 640), shown, 420, WHITE, min(1, t / 0.4))
    if t > 0.3: d.text((W // 2, 900), sc['label'].upper(), font=fit(d, sc['label'].upper(), BLACK, 56, W - 140), fill=GREY, anchor='mm')
    if sc.get('badge'):
        t1 = cue(sc['say'], dur, sc.get('badge_cue'), dur * 0.5)
        q = (t - t1 + 0.15) / 0.3
        if q > 0:
            s = 1 + 0.5 * (1 - back(q))
            txt = sc['badge'].upper(); f = fit(d, txt, BLACK, int(64 * s), int(W * 0.8))
            bw = int(d.textlength(txt, font=f) + 90 * s); bh = int(130 * s)
            d.rounded_rectangle([W // 2 - bw // 2, 1050 - bh // 2, W // 2 + bw // 2, 1050 + bh // 2], radius=18, fill=C(sc.get('badge_color'), 'red'))
            d.text((W // 2, 1050), txt, font=f, fill=WHITE, anchor='mm')

def s_cards(im, sc, t, dur):
    d = ImageDraw.Draw(im)
    col = C(sc.get('color'), 'red')
    chip(d, sc.get('chip', ''), col)
    y = headline(d, sc, t)
    cards = sc.get('cards', [])
    hasbig = any(c.get('big') for c in cards)
    avail = 1280 - y
    gap = 20
    h = min(200 if hasbig else 180, (avail - gap * (len(cards) - 1)) // max(1, len(cards)))
    n = len(cards)
    for k, c in enumerate(cards):
        t0 = cue(sc['say'], dur, c.get('cue'), dur * (0.15 + 0.7 * k / max(1, n))) - 0.2
        card(im, y + k * (h + gap), c.get('big'), c['label'], c.get('sub'), t0, t, C(c.get('color'), sc.get('color') or 'red'), h)

def s_stats(im, sc, t, dur):
    d = ImageDraw.Draw(im)
    chip(d, sc.get('chip', ''), C(sc.get('color'), 'red'))
    stats = sc['stats'][:2]
    ys = [560, 990] if len(stats) == 2 else [760]
    for k, (st, y) in enumerate(zip(stats, ys)):
        t0 = cue(sc['say'], dur, st.get('cue'), dur * 0.5 * k)
        p = (t - t0 + 0.3) / 0.35
        big_text(d, (W // 2, y), st['value'], 300 if k == 0 else 250, C(st.get('color'), 'white' if k == 0 else 'red'), p)
        if p > 0.5: d.text((W // 2, y + 190 if k == 0 else y + 170), st['label'], font=fit(d, st['label'], SEMI, 42, W - 160), fill=GREY, anchor='mm')
    if sc.get('source') and t > dur * 0.6:
        d.text((W // 2, 1235), 'Source: ' + sc['source'], font=F(MONO, 26), fill=GREY, anchor='mm')

def s_quote(im, sc, t, dur):
    d = ImageDraw.Draw(im)
    chip(d, sc.get('chip', 'THE WARNING'), C(sc.get('color'), 'red'))
    p = ease(t / 0.5)
    lay = Image.new('RGBA', (W - 140, 900), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    f = F(BLACK, 76)
    lines = wrap(ld, sc['text'], f, W - 260)
    if len(lines) > 5: f = F(BLACK, 62); lines = wrap(ld, sc['text'], f, W - 260)
    hh = 250 + len(lines) * (f.size + 16) + 150
    ld.rounded_rectangle([0, 0, W - 141, hh], radius=28, fill=CARD + (255,), outline=C(sc.get('color'), 'red') + (255,), width=3)
    ld.text((50, 40), '“', font=F(ANTON, 220), fill=C(sc.get('color'), 'red') + (255,))
    y = 250
    for ln in lines: ld.text((50, y), ln, font=f, fill=WHITE + (255,)); y += f.size + 16
    ld.text((50, y + 30), sc['attribution'], font=fit(ld, sc['attribution'], SEMI, 34, W - 240), fill=GREY + (255,))
    if sc.get('note'): ld.text((50, y + 76), sc['note'], font=F(MED, 30), fill=GREY + (255,))
    lay.putalpha(lay.getchannel('A').point(lambda v: int(v * p)))
    im.paste(lay, (70, int(330 + (1 - p) * 60)), lay)

def s_cta(im, sc, t, dur):
    d = ImageDraw.Draw(im)
    d.text((W // 2, 470), sc.get('title', 'FULL TRACKER').upper(), font=fit(d, sc.get('title', 'FULL TRACKER').upper(), BLACK, 120, W - 140), fill=WHITE, anchor='mm')
    url = sc.get('url', 'johnnyhall81.github.io/track-the-hacks')
    d.rounded_rectangle([90, 580, W - 90, 700], radius=18, fill=CARD, outline=RED, width=3)
    d.text((W // 2, 640), url, font=fit(d, url, SEMI, 46, W - 240), fill=WHITE, anchor='mm')
    q = (t - cue(sc['say'], dur, sc.get('button_cue', 'Follow'), dur * 0.5) + 0.1) / 0.3
    if q > 0:
        s = 0.8 + 0.2 * back(q); txt = sc.get('button', 'FOLLOW FOR DAILY UPDATES').upper()
        f = fit(d, txt, BLACK, int(42 * s), int(640 * s))
        bw, bh = int(d.textlength(txt, font=f) + 100 * s), int(140 * s)
        d.rounded_rectangle([W // 2 - bw // 2, 900 - bh // 2, W // 2 + bw // 2, 900 + bh // 2], radius=70, fill=RED)
        d.text((W // 2, 900), txt, font=f, fill=WHITE, anchor='mm')
    note = sc.get('note', 'Sources: news reports and official statements, linked at the tracker')
    d.text((W // 2, 1110), note, font=fit(d, note, MED, 28, W - 140), fill=GREY, anchor='mm')

TYPES = {'hook': s_hook, 'cards': s_cards, 'stats': s_stats, 'quote': s_quote, 'cta': s_cta}

# --------------- pipeline ---------------
def ensure_models():
    os.makedirs(MODEL_DIR, exist_ok=True)
    for name, url in MODEL_URLS.items():
        p = os.path.join(MODEL_DIR, name)
        if not os.path.exists(p) or os.path.getsize(p) < 1_000_000:
            subprocess.run(['curl', '-sSL', '--retry', '3', '-o', p + '.part', url], check=True)
            os.replace(p + '.part', p)
    return [os.path.join(MODEL_DIR, n) for n in MODEL_URLS]

def tts(script, build):
    from kokoro_onnx import Kokoro
    import soundfile as sf
    m, v = ensure_models()
    k = Kokoro(m, v)
    voice = script.get('voice', 'bf_emma'); speed = float(script.get('speed', 1.12))
    max_s = float(script.get('max_seconds', 59))
    for attempt in range(4):
        durs = []
        for i, sc in enumerate(script['scenes']):
            s, sr = k.create(sc['say'], voice=voice, speed=speed, lang='en-gb')
            sf.write(f'{build}/vo_{i}.wav', s, sr); durs.append(len(s) / sr)
        total = sum(d + PAD for d in durs)
        if total <= max_s or speed >= 1.3: break
        speed = min(1.3, speed * total / max_s + 0.01)
    return durs, total, speed

def render_scene(args):
    i, sc, dur, g0, total, datelabel, build = args
    n = int(round((dur + PAD) * FPS))
    tmp = f'{build}/scene_{i:02d}.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp], stdin=subprocess.PIPE)
    for f in range(n):
        t = f / FPS
        p.stdin.write(draw_frame(sc, t, dur, g0 + t, total, datelabel, first=(i == 0)).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise RuntimeError(f'ffmpeg failed on scene {i}')
    os.replace(tmp, f'{build}/scene_{i:02d}.mp4')
    return n

def draw_frame(sc, t, dur, gt, total, datelabel, first=False):
    im = background(gt)
    TYPES[sc['type']](im, sc, t, dur)
    chrome(im, gt, total, datelabel)
    if t < dur + 0.1: captions(im, sc['say'], dur, t)
    if t < 0.12 and not first:
        im = Image.blend(im, Image.new('RGB', (W, H), (255, 255, 255)), (1 - t / 0.12) * 0.35)
    return im

def music(n, seed=1):
    import numpy as np
    t = np.arange(n) / SR; T = n / SR
    bpm = 112; beat = 60 / bpm
    ph = t % beat
    kick = np.sin(2 * np.pi * (45 + 60 * np.exp(-ph / 0.03)) * ph) * np.exp(-ph / 0.18)
    ph2 = (t + beat / 2) % beat
    tick = np.random.default_rng(seed).standard_normal(n) * np.exp(-ph2 / 0.012) * 0.25
    prog = [(110, 130.81, 164.81), (87.31, 110, 130.81), (98, 123.47, 146.83), (82.41, 103.83, 123.47)]
    idx = ((t // (beat * 8)).astype(int)) % 4
    pad = np.zeros(n)
    for k, ch in enumerate(prog):
        m = idx == k
        for f in ch: pad[m] += np.sin(2 * np.pi * f * t[m]) + 0.3 * np.sin(2 * np.pi * 2 * f * t[m])
    pad *= 0.12 * (0.75 + 0.25 * np.sin(2 * np.pi * t / beat))
    mus = 0.55 * kick + tick + pad
    mus /= np.max(np.abs(mus))
    fade = np.clip(np.minimum(t / 0.8, (T - t) / 1.2), 0, 1)
    return mus * fade * 0.16

def mix_audio(script, durs, build):
    import numpy as np, soundfile as sf
    parts = []
    for i, d in enumerate(durs):
        a, sr = sf.read(f'{build}/vo_{i}.wav')
        L = int(int(round((d + PAD) * FPS)) / FPS * SR)
        seg = np.zeros(L); seg[:min(L, len(a))] = a[:L]; parts.append(seg)
    vo = np.concatenate(parts)
    mix = vo + music(len(vo))
    mix /= max(1.0, np.max(np.abs(mix)) / 0.95)
    sf.write(f'{build}/mix.wav', mix, SR)

def main(script_path, out_dir):
    script = json.load(open(script_path))
    for sc in script['scenes']:
        assert sc['type'] in TYPES, sc['type']; assert sc.get('say'), 'every scene needs say'
    os.makedirs(out_dir, exist_ok=True)
    build = os.path.join(out_dir, 'build'); os.makedirs(build, exist_ok=True)
    durs, total, speed = tts(script, build)
    print(f'voiceover {total:.1f}s at speed {speed:.2f}')
    jobs, g = [], 0
    for i, (sc, d) in enumerate(zip(script['scenes'], durs)):
        jobs.append((i, sc, d, g, total, script.get('date_label', ''), build)); g += d + PAD
    with ProcessPoolExecutor(max_workers=min(len(jobs), os.cpu_count() or 2)) as ex:
        list(ex.map(render_scene, jobs))
    mix_audio(script, durs, build)
    with open(f'{build}/list.txt', 'w') as f:
        for i in range(len(jobs)): f.write(f"file 'scene_{i:02d}.mp4'\n")
    slug = script.get('slug', 'track-the-hacks')
    out = os.path.join(out_dir, slug + '.mp4'); tmp = os.path.join(out_dir, slug + '.tmp.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{build}/list.txt', '-c', 'copy', f'{build}/video.mp4'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{build}/video.mp4', '-i', f'{build}/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out)
    cap = script.get('caption', '').strip()
    if script.get('hashtags'): cap += '\n\n' + ' '.join(script['hashtags'])
    open(os.path.join(out_dir, 'caption.txt'), 'w').write(cap + '\n')
    # contact sheet of the busiest moments for a visual check
    frames = []
    g = 0
    for i, (sc, d) in enumerate(zip(script['scenes'], durs)):
        frames.append(draw_frame(sc, d - 0.05, d, g + d - 0.05, total, script.get('date_label', '')).resize((270, 480))); g += d + PAD
    cols = min(5, len(frames)); rows = (len(frames) + cols - 1) // cols
    sheet = Image.new('RGB', (270 * cols, 480 * rows))
    for k, fr in enumerate(frames): sheet.paste(fr, ((k % cols) * 270, (k // cols) * 480))
    sheet.save(os.path.join(out_dir, 'contact.png'))
    print(out, f'{total:.1f}s')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
