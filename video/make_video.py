#!/usr/bin/env python3
"""Track the Hacks — render a narrated vertical (1080x1920) video from a script JSON.  (engine v2)

Usage:  python3 video/make_video.py SCRIPT.json OUT_DIR [--preview] [--debug-safezones] [--workers N]
Writes: OUT_DIR/<slug>.mp4, OUT_DIR/caption.txt, OUT_DIR/contact.png (end state of every scene), OUT_DIR/cover.png
Needs:  ffmpeg, Playwright + Chromium, Pillow, numpy, soundfile, kokoro-onnx (models download to ~/.cache/tth-tts).
The look is drawn by video/stage.html (HTML/CSS/SVG, deterministic per frame). Style rules: video/STYLE.md.
Script format: video/README.md. The previous Pillow renderer is kept as make_video_v1.py.
"""
import sys, os, json, math, re, subprocess, time, argparse
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.join(HERE, 'stage.html')
SR = 24000
GAP = 0.15            # gap between scenes (s)
TAIL = 0.8            # hold after the last word
MAX_SPEED = 1.2
MODEL_DIR = os.path.expanduser('~/.cache/tth-tts')
MODEL_URLS = {
    'kokoro-v1.0.onnx': 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx',
    'voices-v1.0.bin': 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin',
}
TYPES = {'hook', 'cards', 'stats', 'quote', 'message', 'map', 'cta'}

# ---------------- numbers: digits on screen, words in the voice ----------------
# Scripts write numbers as digits ("97", "8.5 million", "£102,900", "14–20 Dec"); captions show them as written,
# and spoken() turns them into words only for the text-to-speech, so the voice reads them correctly (British style).
_ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
_TENS = 'zero ten twenty thirty forty fifty sixty seventy eighty ninety'.split()
_SCALES = [(10**12, 'trillion'), (10**9, 'billion'), (10**6, 'million'), (1000, 'thousand')]
_MONTHS = {'Jan': 'January', 'Feb': 'February', 'Mar': 'March', 'Apr': 'April', 'Jun': 'June', 'Jul': 'July', 'Aug': 'August',
           'Sep': 'September', 'Sept': 'September', 'Oct': 'October', 'Nov': 'November', 'Dec': 'December'}
_ORD = {'one': 'first', 'two': 'second', 'three': 'third', 'five': 'fifth', 'eight': 'eighth', 'nine': 'ninth', 'twelve': 'twelfth'}

def _under1000(n):
    h, r = divmod(n, 100); out = []
    if h: out.append(_ONES[h] + ' hundred')
    if r:
        if h: out.append('and')
        out.append(_ONES[r] if r < 20 else _TENS[r // 10] + ('-' + _ONES[r % 10] if r % 10 else ''))
    return ' '.join(out)

def num_words(n):
    if n < 1000: return _under1000(n) if n else 'zero'
    out = []
    for v, name in _SCALES:
        if n >= v:
            q, n = divmod(n, v); out.append(num_words(q) + ' ' + name)
    if n: out.append(('and ' if n < 100 else '') + _under1000(n))
    return ' '.join(out)

def _ordinal(n):
    w = num_words(n); last = re.split(r'([ -])', w)
    t = last[-1]
    last[-1] = _ORD.get(t, (t[:-1] + 'ieth') if t.endswith('y') else t + 'th')
    return ''.join(last)

def _num(s):
    s = s.replace(',', '')
    if '.' in s:
        a, b = s.split('.', 1)
        return num_words(int(a or 0)) + ' point ' + ' '.join(_ONES[int(d)] for d in b)
    n = int(s)
    if 2010 <= n <= 2099 and len(s) == 4:   # years: 2026 -> twenty twenty-six
        return 'twenty ' + num_words(n - 2000)
    return num_words(n)

_CUR = {'£': 'pounds', '$': 'dollars', '€': 'euros'}
_SUF = {'k': 'thousand', 'm': 'million', 'bn': 'billion', 'tn': 'trillion'}
_NUM = r'\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?'

def spoken(text):
    t = text
    mon = '|'.join(_MONTHS)
    t = re.sub(r'\b(\d{1,2})\s*[–-]\s*(\d{1,2})\s+(' + mon + r')\b\.?',                                     # 14–20 Dec
               lambda m: _ordinal(int(m.group(1))) + ' to ' + _ordinal(int(m.group(2))) + ' ' + _MONTHS[m.group(3)], t)
    t = re.sub(r'\b(\d{1,2})\s+(' + mon + r')\b\.?', lambda m: _ordinal(int(m.group(1))) + ' ' + _MONTHS[m.group(2)], t)
    t = re.sub(r'\b(\d+)(st|nd|rd|th)\b', lambda m: _ordinal(int(m.group(1))), t)
    t = re.sub(r'([£$€])(' + _NUM + r')(bn|tn|m|k)?\b(\s+(?:million|billion|trillion|thousand))?',
               lambda m: _num(m.group(2)) + (' ' + _SUF[m.group(3)] if m.group(3) else '') + (m.group(4) or '') + ' ' + _CUR[m.group(1)], t)
    t = re.sub(r'\b(' + _NUM + r')(bn|tn|m|k)\b', lambda m: _num(m.group(1)) + ' ' + _SUF[m.group(2)], t)
    t = re.sub(r'(' + _NUM + r')\s*%', lambda m: _num(m.group(1)) + ' percent', t)
    t = re.sub(r'(?<![\w.])(' + _NUM + r')(?![\w])', lambda m: _num(m.group(1)), t)
    return t
KIND = {  # accent colour, default hook chip, music tempo
    'daily': ('red', 'TODAY IN HACKS', 100), 'weekly': ('red', 'WEEK IN HACKS', 96),
    'explainer': ('blue', 'DATA BREACH', 86), 'scam': ('amber', 'SCAM ALERT', 92), 'breaking': ('red', 'BREAKING', 118)}
LEVELS = ['guarded', 'elevated', 'high', 'severe']

# ---------------- text timing ----------------
def word_times(text, dur):
    words = text.split()
    wts = [len(spoken(w)) + 2 + (5 if w[-1] in '.?!' else 3 if w[-1] in ',;:' else 0) for w in words]  # time digits by their spoken length
    tot = sum(wts) or 1; t = 0; out = []
    for w, x in zip(words, wts):
        out.append([w, round(t / tot * dur, 3)]); t += x
    return out

def pages(words):
    out, cur = [], []
    for i, (w, _) in enumerate(words):
        cur.append(i)
        if len(cur) >= 3 or (w[-1] in '.,?!;:' and len(cur) >= 2) or (w[-1] in '.?!'):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def cue(words, keyword, default):
    if keyword:
        k = keyword.lower().strip()
        for w, t in words:
            if k in w.lower(): return t
    return default

# ---------------- UK dot map ----------------
GB = [(-5.7,50.05),(-5.2,49.96),(-4.1,50.35),(-3.64,50.22),(-3.4,50.6),(-2.45,50.6),(-1.3,50.75),(-0.1,50.8),(1.35,51.1),
      (1.45,51.38),(0.6,51.5),(1.15,51.78),(1.75,52.48),(1.3,52.93),(0.3,52.85),(0.35,53.1),(0.15,53.6),(-0.08,54.12),
      (-0.6,54.48),(-1.2,54.7),(-1.6,55.6),(-2.0,55.8),(-2.5,56.0),(-2.6,56.28),(-2.45,56.7),(-2.05,57.15),(-1.78,57.5),
      (-2.0,57.69),(-3.3,57.72),(-4.2,57.5),(-3.8,57.85),(-3.05,58.45),(-3.03,58.64),(-3.37,58.67),(-5.0,58.62),
      (-5.3,58.2),(-5.7,57.6),(-5.6,57.0),(-6.2,56.7),(-5.5,56.4),(-5.6,55.4),(-5.8,55.3),(-5.1,55.6),(-4.9,55.9),
      (-4.6,55.5),(-5.0,55.0),(-5.1,54.65),(-4.4,54.75),(-3.6,54.95),(-3.2,54.9),(-3.5,54.5),(-3.2,54.1),(-3.0,53.7),
      (-3.1,53.35),(-4.0,53.3),(-4.6,53.3),(-4.75,52.8),(-4.1,52.6),(-4.1,52.3),(-4.7,52.1),(-5.3,51.85),(-5.0,51.6),
      (-4.2,51.55),(-3.2,51.4),(-2.7,51.55),(-3.0,51.25),(-4.2,51.2),(-4.55,50.95),(-5.0,50.55),(-5.5,50.2)]
IE = [(-7.37,55.38),(-6.0,55.2),(-5.45,54.6),(-5.85,54.1),(-6.1,53.6),(-6.0,53.0),(-6.35,52.2),(-7.0,52.1),(-8.2,51.75),
      (-9.8,51.45),(-10.3,51.9),(-9.9,52.3),(-9.7,52.55),(-9.4,53.1),(-10.1,53.4),(-9.9,54.2),(-8.6,54.3),(-8.8,54.8),(-8.3,55.2)]

def _inside(pt, poly):
    x, y = pt; c = False
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c

def ukmap(w=480, h=740, step=14):
    lon0, lon1, lat0, lat1 = -10.6, 2.0, 49.8, 58.9
    k = math.cos(math.radians(54.5)); s = min(w / ((lon1 - lon0) * k), h / (lat1 - lat0))
    out = []
    for py in range(0, h, step):
        for px in range(0, w, step):
            lon = lon0 + px / s / k; lat = lat1 - py / s
            uk = _inside((lon, lat), GB); ie = not uk and _inside((lon, lat), IE)
            if ie and lat > 54.05 and lon > -8.1 and not (lon < -7.25 and lat > 54.55): uk, ie = True, False
            if uk or ie:
                out.append(f'<circle cx="{px}" cy="{py}" r="{step*.3:.1f}" fill="{"#FF3B30" if uk else "#8D96A6"}" opacity="{.85 if uk else .18}"/>')
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">{"".join(out)}</svg>'

# ---------------- voice ----------------
def ensure_models():
    os.makedirs(MODEL_DIR, exist_ok=True)
    for name, url in MODEL_URLS.items():
        p = os.path.join(MODEL_DIR, name)
        if not os.path.exists(p) or os.path.getsize(p) < 1_000_000:
            subprocess.run(['curl', '-sSL', '--retry', '3', '-o', p + '.part', url], check=True); os.replace(p + '.part', p)
    return [os.path.join(MODEL_DIR, n) for n in MODEL_URLS]

def tts(script, build):
    from kokoro_onnx import Kokoro
    import soundfile as sf
    k = Kokoro(*ensure_models())
    voice = script.get('voice', 'bf_lily'); speed = float(script.get('speed', 1.08))
    max_s = float(script.get('max_seconds', 59))
    while True:
        durs = []
        for i, sc in enumerate(script['scenes']):
            a, sr = k.create(spoken(sc['say']), voice=voice, speed=speed, lang='en-gb')
            sf.write(f'{build}/vo_{i}.wav', a, sr); durs.append(len(a) / sr)
        total = sum(d + GAP for d in durs) + TAIL
        if total <= max_s or speed >= MAX_SPEED: break
        speed = min(MAX_SPEED, speed * total / max_s + 0.01)
    if total > max_s: print(f'WARNING: {total:.1f}s is over max_seconds {max_s:.0f} at the speed cap {MAX_SPEED}: cut words from "say"')
    return durs, speed

# ---------------- timeline ----------------
def prepare(script, durs, preview=False, debug=False):
    kind = script.get('kind', 'daily')
    accent, chip, _ = KIND.get(kind, KIND['daily'])
    t = 0.0; scenes = []
    for i, (sc, d) in enumerate(zip(script['scenes'], durs)):
        s = dict(sc); words = word_times(s['say'], d)
        s['_words'] = words; s['_pages'] = pages(words); s['_start'] = round(t, 3)
        hold = QUESTION_HOLD if (s['type'] == 'cta' and s.get('question')) else 0.0  # end question held to read twice
        s['_len'] = round(d + GAP + hold + (TAIL if i == len(durs) - 1 else 0), 3); t += s['_len']
        n = len(s.get('cards', []))
        for k, c in enumerate(s.get('cards', [])):
            c['_t'] = cue(words, c.get('cue'), d * (0.12 + 0.72 * k / max(1, n)))
        for k, st in enumerate(s.get('stats', [])):
            st['_t'] = cue(words, st.get('cue'), d * 0.5 * k)
        for k, f in enumerate(s.get('flags', [])):
            f['_t'] = cue(words, f.get('cue'), d * (0.35 + 0.5 * k / max(1, len(s['flags']))))
        for k, w in enumerate(s.get('world', [])):
            w['_t'] = cue(words, w.get('cue'), d * (0.45 + 0.1 * k))
        s['_hl_t'] = [cue(words, None, 0.5 + 0.45 * k) for k in range(len(s.get('highlights', [])))]
        if s['type'] == 'hook':
            lvl = s.get('meter_level')
            if lvl is None and 'threat level' in str(s.get('badge', '')).lower():
                lvl = next((j for j, n in enumerate(LEVELS) if n in s['badge'].lower()), None)
            if isinstance(lvl, str): lvl = LEVELS.index(lvl.lower())
            s['meter_level'] = lvl
            s['_badge_t'] = cue(words, s.get('badge_cue'), 0.3) if lvl is None else 0.25
            lab = s.get('label', '')
            if lab.endswith('?') and ' ' in lab:  # last words in amber
                a, b = lab.rsplit(' ', 1); s['label_html'] = f'{a}<br><span style="color:#FFB020">{b}</span>'
        if s['type'] == 'cta':
            s['_button_t'] = cue(words, s.get('button_cue', 'Follow'), d * 0.5)
        scenes.append(s)
    return {'scenes': scenes, 'total': round(t, 3), 'accent': script.get('accent', accent), 'hook_chip': chip,
            'date_label': script.get('date_label', ''), 'ukmap': ukmap(), 'debug': debug}

# ---------------- frames ----------------
def _render_range(args):
    data, f0, f1, fps, scale, out = args
    from playwright.sync_api import sync_playwright
    w, h = int(1080 * scale), int(1920 * scale)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(fps), '-c:v', 'mjpeg', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-pix_fmt', 'yuv420p', '-r', str(fps), out], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-gpu', '--force-color-profile=srgb'])
        pg = b.new_page(viewport={'width': 1080, 'height': 1920}, device_scale_factor=scale)
        pg.goto('file://' + STAGE); pg.evaluate('document.fonts.ready'); pg.evaluate('d => build(d)', data)
        for f in range(f0, f1):
            pg.evaluate('([t,f]) => renderAt(t,f)', [f / fps, f])
            enc.stdin.write(pg.screenshot(type='jpeg', quality=92, clip={'x': 0, 'y': 0, 'width': 1080, 'height': 1920}))
        b.close()
    enc.stdin.close()
    if enc.wait() != 0: raise RuntimeError('ffmpeg failed on ' + out)
    return out

def stills(data, out_dir):
    """contact.png (end state of each scene) and cover.png (the hook, settled)."""
    from playwright.sync_api import sync_playwright
    from PIL import Image
    import io
    shots = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        pg.goto('file://' + STAGE); pg.evaluate('document.fonts.ready'); pg.evaluate('d => build(d)', data)
        for s in data['scenes']:
            pg.evaluate('([t,f]) => renderAt(t,f)', [s['_start'] + s['_len'] - (TAIL if s is data['scenes'][-1] else 0) - 0.1, 0])
            shots.append(Image.open(io.BytesIO(pg.screenshot(type='png'))).convert('RGB'))
        s0 = data['scenes'][0]
        pg.evaluate('([t,f]) => renderAt(t,f)', [min(1.2, s0['_len'] - 0.2), 0])
        pg.screenshot(path=os.path.join(out_dir, 'cover.png'))
        b.close()
    cols = min(5, len(shots)); rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (270 * cols, 480 * rows))
    for k, im in enumerate(shots): sheet.paste(im.resize((270, 480)), ((k % cols) * 270, (k // cols) * 480))
    sheet.save(os.path.join(out_dir, 'contact.png'))

# ---------------- sound ----------------
def _env(n, a, d):
    import numpy as np
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

def bell(f, dur=1.2, amp=0.25):
    import numpy as np
    n = int(dur * SR); t = np.arange(n) / SR
    return amp * _env(n, 0.004, dur / 4) * (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2.01 * f * t) + 0.12 * np.sin(2 * np.pi * 3.98 * f * t))

def score(data, kind, n):
    """Original score: sub pulse, ticks, a minor pad and a 4-note motif (A C E D). Lifts on action scenes; resolves at the end."""
    import numpy as np
    rng = np.random.default_rng(7)
    bpm = KIND.get(kind, KIND['daily'])[2]; beat = 60 / bpm
    t = np.arange(n) / SR; T = n / SR
    out = np.zeros(n)
    # sub pulse on each beat (breaking: on every half beat)
    step = beat / (2 if kind == 'breaking' else 1)
    ph = t % step
    out += 0.55 * np.sin(2 * np.pi * (48 + 40 * np.exp(-ph / 0.025)) * ph) * np.exp(-ph / 0.16)
    # off-beat ticks
    ph2 = (t + beat / 2) % beat
    out += rng.standard_normal(n) * np.exp(-ph2 / 0.008) * 0.12
    # pad: Am - F - Dm - E (tension), 2 bars each
    prog = [(110, 130.81, 164.81), (87.31, 110, 130.81), (73.42, 87.31, 110), (82.41, 103.83, 123.47)]
    idx = ((t // (beat * 8)).astype(int)) % 4
    pad = np.zeros(n)
    for k, ch in enumerate(prog):
        m = idx == k
        for f in ch: pad[m] += np.sin(2 * np.pi * f * t[m]) + 0.25 * np.sin(2 * np.pi * 2 * f * t[m] + 0.3)
    warm = 0.10 if kind == 'explainer' else 0.08
    out += pad * warm * (0.8 + 0.2 * np.sin(2 * np.pi * t / (beat * 4)))
    # lift: arpeggio on action / end scenes
    motif = [440.0, 523.25, 659.25, 587.33]
    for s in data['scenes']:
        lift = s['type'] == 'cta' or (s['type'] == 'cards' and s.get('color') in ('blue', 'green'))
        if not lift: continue
        a, b = s['_start'], s['_start'] + s['_len']; k = 0; x = a
        while x < b - 0.1:
            seg = bell(motif[k % 4] * 2, 0.5, 0.05); i0 = int(x * SR); out[i0:i0 + len(seg)] += seg[:max(0, n - i0)]
            x += beat / 2; k += 1
    # motif at the top
    for k, f in enumerate(motif):
        seg = bell(f, 1.4, 0.16); i0 = int((0.05 + k * beat / 2) * SR); out[i0:i0 + len(seg)] += seg[:max(0, n - i0)]
    out /= max(1e-6, np.max(np.abs(out)))
    fade_in = np.clip(t / 0.05, 0, 1)
    end = data['total'] - TAIL + 0.15   # the sting replaces a fade-out: cut the bed hard after the last word
    gate = np.where(t < end, 1.0, np.exp(-(t - end) / 0.08))
    return out * fade_in * gate * 0.30

def sfx(data, n):
    import numpy as np
    rng = np.random.default_rng(3); out = np.zeros(n)
    def put(x, at, g=1.0):
        i0 = int(at * SR)
        if 0 <= i0 < n: out[i0:i0 + len(x)] += g * x[:n - i0]
    m = int(0.25 * SR); tt = np.arange(m) / SR
    thud = (np.sin(2 * np.pi * (70 + 90 * np.exp(-tt / 0.02)) * tt) * np.exp(-tt / 0.07) + rng.standard_normal(m) * np.exp(-tt / 0.004) * 0.3) * 0.5
    m2 = int(0.45 * SR); t2 = np.arange(m2) / SR
    noise = rng.standard_normal(m2); whoosh = np.convolve(noise, np.ones(30) / 30, 'same') * np.sin(np.pi * t2 / t2[-1]) ** 2 * 0.5
    m3 = int(0.7 * SR); t3 = np.arange(m3) / SR
    sweep = np.sin(2 * np.pi * (220 * t3 + 380 * t3 ** 2)) * np.sin(np.pi * t3 / t3[-1]) * 0.12
    m4 = int(0.08 * SR); click = rng.standard_normal(m4) * np.exp(-np.arange(m4) / SR / 0.006) * 0.8
    for i, s in enumerate(data['scenes']):
        a = s['_start']
        if i > 0: put(whoosh, a - 0.12, 0.8)
        for c in s.get('cards', []) + s.get('flags', []) + s.get('world', []) + s.get('stats', []): put(thud, a + c['_t'], 0.9)
        if s['type'] == 'message':
            put(thud, a + 0.05, 1.0)
            for x in s['_hl_t']: put(thud, a + x, 0.5)
        if s['type'] == 'hook' and s.get('meter_level') is not None: put(sweep, a + s['_badge_t'])
        if s['type'] == 'hook' and s.get('badge') and s.get('meter_level') is None: put(thud, a + s['_badge_t'], 1.2)
        if s['type'] == 'cta':
            put(click, a + 0.28, 1.0); put(bell(880, 0.6, 0.2), a + 0.30); put(bell(1318.5, 0.9, 0.2), a + 0.42)
            put(thud, a + s['_button_t'], 0.8)
    # end sting: motif fast + low hit
    end = data['total'] - TAIL + 0.1
    for k, f in enumerate([440.0, 523.25, 659.25, 880.0]): put(bell(f, 1.0, 0.18), end + k * 0.07)
    put(thud * 2.0, end + 0.28, 1.0)
    return out

def mix_audio(script, data, durs, build):
    import numpy as np, soundfile as sf
    n = int((data['total'] + 0.3) * SR)
    vo = np.zeros(n)
    for i, s in enumerate(data['scenes']):
        a, _ = sf.read(f'{build}/vo_{i}.wav'); i0 = int(s['_start'] * SR); vo[i0:i0 + len(a)] += a[:n - i0]
    sf.write(f'{build}/voice.wav', vo, SR)
    # duck the music under the voice (about -9 dB)
    env = np.convolve(np.abs(vo), np.ones(int(0.08 * SR)) / int(0.08 * SR), 'same')
    env = np.convolve((env > 0.01).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
    bed = score(data, script.get('kind', 'daily'), n) * (1 - 0.65 * np.clip(env, 0, 1)) + sfx(data, n) * 0.55
    sf.write(f'{build}/bed.wav', bed, SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{build}/voice.wav', '-i', f'{build}/bed.wav', '-filter_complex',
                    '[0:a]highpass=f=70,deesser=i=0.4,acompressor=threshold=0.08:ratio=3:attack=5:release=80:makeup=2[v];'
                    '[v][1:a]amix=inputs=2:weights=1 0.9:normalize=0,aresample=48000,loudnorm=I=-14:TP=-1.5:LRA=11[a]',
                    '-map', '[a]', '-ar', '48000', f'{build}/mix.wav'], check=True)

# ---------------- pacing checks (27 Dec 2026: TikTok average watch is ~5 s, so the hook must hand over by ~3 s) ----------------
HOOK_MAX_S = 3.0      # the first scene must end by here, so the first 'what happened' card lands while people are still watching
MAX_CARDS = 3         # one moving target at a time: at most 3 cards per scene
QUESTION_HOLD = 1.5   # extra seconds the cta question stays on screen after the voice ends

def check_pacing(script, data):
    h = data['scenes'][0]
    if h['_len'] > HOOK_MAX_S:
        print(f'WARNING: hook scene is {h["_len"]:.1f}s, over {HOOK_MAX_S:.0f}s: cut its "say" to about 6 words (brand + what happened)')
    for i, s in enumerate(data['scenes']):
        if len(s.get('cards', [])) > MAX_CARDS:
            print(f'WARNING: scene {i+1} has {len(s["cards"])} cards, over {MAX_CARDS}: split it or merge cards')
    end = data['scenes'][-1]
    if end['type'] == 'cta' and not end.get('question'):
        print('WARNING: cta has no "question": put the reply question on the end card')

# ---------------- main ----------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('script'); ap.add_argument('out_dir')
    ap.add_argument('--preview', action='store_true', help='half-size, 15 fps, for quick checks')
    ap.add_argument('--debug-safezones', action='store_true')
    ap.add_argument('--workers', type=int, default=max(2, os.cpu_count() or 2))
    a = ap.parse_args()
    t0 = time.time()
    script = json.load(open(a.script))
    for sc in script['scenes']:
        assert sc['type'] in TYPES, f"unknown scene type {sc['type']}"; assert sc.get('say'), 'every scene needs say'
    os.makedirs(a.out_dir, exist_ok=True); build = os.path.join(a.out_dir, 'build'); os.makedirs(build, exist_ok=True)
    durs, speed = tts(script, build)
    data = prepare(script, durs, a.preview, a.debug_safezones)
    check_pacing(script, data)
    print(f'voiceover {data["total"]:.1f}s at speed {speed:.2f}')
    fps, scale = (15, 0.5) if a.preview else (30, 1.0)
    nf = int(math.ceil(data['total'] * fps)); W = max(1, a.workers)
    cuts = [round(nf * k / W) for k in range(W + 1)]
    jobs = [(data, cuts[k], cuts[k + 1], fps, scale, f'{build}/part_{k}.mp4') for k in range(W)]
    with ProcessPoolExecutor(W) as ex: parts = list(ex.map(_render_range, jobs))
    print(f'frames {nf} in {time.time()-t0:.0f}s')
    with open(f'{build}/list.txt', 'w') as f:
        for p in parts: f.write(f"file '{os.path.basename(p)}'\n")
    mix_audio(script, data, durs, build)
    slug = script.get('slug', 'track-the-hacks'); out = os.path.join(a.out_dir, slug + '.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{build}/list.txt', '-i', f'{build}/mix.wav',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    cap = script.get('caption', '').strip()
    if script.get('hashtags'): cap += '\n\n' + ' '.join(script['hashtags'])
    open(os.path.join(a.out_dir, 'caption.txt'), 'w').write(cap + '\n')
    stills(data, a.out_dir)
    # Cover frame for Instagram/TikTok grids: the last frame of the hook scene, where the hook is settled and the
    # burnt-in captions are hidden (stage.html clears them in the hook's last 0.13 s, the pause after its last word). Pass it to Buffer as
    # assets[].video.metadata.thumbnailOffset so the grid shows "97 hacks logged" rather than half a caption.
    L0 = data['scenes'][0]['_len']
    cover_ms = int((L0 - 0.065) * 1000)   # middle of the hook's caption-free window (its last 0.13 s, see stage.html)
    json.dump({'cover_ms': cover_ms, 'total_s': data['total']}, open(os.path.join(a.out_dir, 'meta.json'), 'w'))
    print(f'cover frame for thumbnailOffset: {cover_ms} ms')
    mb = os.path.getsize(out) / 1e6
    print(out, f'{data["total"]:.1f}s, {mb:.1f} MB, rendered in {time.time()-t0:.0f}s')
    if mb > 50: print('WARNING: over 50 MB')

if __name__ == '__main__':
    main()
