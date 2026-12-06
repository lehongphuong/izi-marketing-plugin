"""mix.py — score + foley + voice of one episode, all synthesized with numpy/scipy (no samples, no third-party audio).
Instruments: ukulele (Karplus–Strong), glockenspiel, pad, soft bass, shaker. Foley types (events.json, from window.EV in film.js):
drip thunder rain tick tear bell glass shutter heart harp brush whoosh hit stamp shine paper (unknown types are reported and skipped).
Uses $LIB/core/audio/sfx.py of Lemo-Opuscar (filters, noise, compressor, limiter). Adapted from the Manga Panels demo's mix (MIT, see CREDITS).

Timeline: beats.json (bpm, cuts, scenes, silence, black, stamp_t, voice). Default music plan (edit MUSIC below):
  pad under the recap · groove from the first scene to the cliffhanger · nothing in beats.json "silence" windows · tension drone in the
  cliffhanger · HARD CUT to silence at 'black' · one glock note + pad under the stamp · fade out.
Voice: voice/<id>.wav placed at each beats.json voice "t", trimmed to speech (voice/spans.json from tools/spans.py, optional), compressed;
"room": true adds a small room; music ducked ~10 dB and ambience ~5 dB under speech. Writes out/mix.wav (mux.sh normalises to −14 LUFS)."""
import os, sys, json
import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.environ.get('LIB', os.path.expanduser('~/lemo-opuscar')), 'core', 'audio'))
from sfx import SR, t_, env_exp, bp, lp, hp, noise, norm, add, compress, limit

BJ = json.load(open(os.path.join(HERE, 'beats.json'), encoding='utf-8'))
EVJ = json.load(open(os.path.join(HERE, 'events.json'), encoding='utf-8')) if os.path.exists(os.path.join(HERE, 'events.json')) else {'ev': []}
B = 60 / BJ.get('bpm', 90); DUR = BJ['dur']; CT = BJ['cuts']
SCN = {s['id']: s for s in BJ.get('scenes', [])}
N = int((DUR + .5) * SR)
mus = np.zeros((N, 2)); fx = np.zeros((N, 2)); amb = np.zeros((N, 2))
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)
rng = np.random.default_rng(int(os.environ.get('MIX_SEED', '7')))

# ── the episode's music (edit) ──
MUSIC = {
    'prog': ['Am', 'F', 'C', 'G'],        # groove chords, one per bar
    'groove_v': .75,                       # groove level
    'theme': True,                         # glock theme over the first bars of the groove
    'tension': True,                       # low drone in the cliffhanger scene (muted where beats.json "silence" says)
}


def A(buf, x, t, g=1., p=0.): add(buf, x, t, g, p)
def room(x, rt=.45, wet=.3, seed=1):
    r = np.random.default_rng(seed); ir = r.standard_normal(int(rt * SR)) * np.exp(-t_(rt) / (rt / 6.9)); ir = lp(ir, 5000); ir[0] = 0
    y = fftconvolve(x, ir)[:len(x) + int(rt * SR)]; y = norm(y, np.abs(x).max() or 1)
    o = np.zeros(len(y)); o[:len(x)] += x * (1 - wet); o += y * wet; return o
def env_at(n, pts):
    tt = np.arange(n) / SR; ts, gs = zip(*pts); return np.interp(tt, ts, gs)

# ── instruments ──
def pluck(f, d=1.2, bright=.5):
    n = int(d * SR); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); buf = lp(buf, 2000 + 5000 * bright, 1)
    out = np.zeros(n); k = 0
    for i in range(n):
        out[i] = buf[k]; nk = (k + 1) % p; buf[k] = .497 * (buf[k] + buf[nk]); k = nk
    return lp(out, 6000) * np.minimum(1, (d - t_(d)) / .05)
_PL = {}
def pl(n, d=1.0, v=1.):
    key = (n, round(d, 2))
    if key not in _PL: _PL[key] = norm(pluck(mtof(n), d))
    return _PL[key] * v
def glock(n, d=1.4, v=1.):
    tt = t_(d); f = mtof(n)
    x = np.sin(2 * np.pi * f * tt) * np.exp(-tt / .5) + .35 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt / .12) + .15 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt / .05)
    return x * np.minimum(1, tt / .002) * v
def sbass(n, d, v=1.):
    tt = t_(d); f = mtof(n); x = np.sin(2 * np.pi * f * tt) + .25 * np.sin(4 * np.pi * f * tt)
    return x * np.minimum(1, tt / .01) * np.exp(-tt / (d * .8 + .1)) * np.minimum(1, (d - tt) / .03) * v
def pad(notes, d, v=1., att=.4, rel=.6):
    tt = t_(d); x = sum(np.sin(2 * np.pi * mtof(n) * tt + np.sin(2 * np.pi * .3 * tt) * .5) for n in notes) / len(notes)
    return lp(x, 1600) * np.minimum(1, tt / att) * np.minimum(1, np.maximum(0, d - tt) / rel) * v
def shaker(v=1.): d = .09; tt = t_(d); return norm(hp(noise(d), 6000) * np.sin(np.pi * tt / d) ** 2) * v

CH = {'C': (36, [60, 64, 67, 72]), 'Am': (33, [57, 60, 64, 69]), 'F': (41, [57, 60, 65, 69]), 'G': (43, [55, 59, 62, 67]),
      'Em': (40, [55, 59, 64, 67]), 'Dm': (38, [57, 62, 65, 69]), 'E': (40, [56, 59, 64, 68]), 'D': (38, [57, 62, 66, 69])}
def strum(t, ch, v=.5, down=True, gap=.014):
    root, notes = CH[ch]
    for i, n in enumerate(notes if down else notes[::-1]): A(mus, pl(n, 1.1), t + i * gap, v * (.8 if i else 1), -.15 + .1 * i)
def groove(t0, t1, prog, v=1., bass=True, shake=True):
    pat = [(0, 1, 1), (2, 1, .8), (3, 0, .6), (5, 0, .6), (6, 1, .8), (7, 0, .6)]
    bar = B * 4; k = 0; t = t0
    while t < t1 - .05:
        ch = prog[k % len(prog)]
        for e, dn, g in pat:
            te = t + e * B / 2
            if te < t1 - .05: strum(te, ch, .3 * g * v, bool(dn))
        if bass:
            for b in (0, 2):
                if t + b * B < t1 - .05: A(mus, sbass(CH[ch][0], B * 1.5), t + b * B, .45 * v)
        if shake:
            for e in range(8):
                te = t + e * B / 2
                if te < t1 - .05: A(mus, shaker(.5 if e % 2 else .3), te, .12 * v)
        k += 1; t += bar
THEME = [(0, 76, .5), (.5, 79, .5), (1, 84, 1), (2, 81, .5), (2.5, 79, .5), (3, 76, 1), (4, 77, .5), (4.5, 76, .5), (5, 74, 1), (6, 72, 1.5)]
def theme(t0, v=.12, until=None, transpose=0):
    for b, n, d in THEME:
        if until is not None and t0 + b * B >= until: break
        A(mus, glock(n + transpose, max(.5, B * d * 1.6)), t0 + b * B, v, .2)

# ── default music plan ──
black0 = (BJ.get('black') or [CT.get('black', DUR), DUR])[0]
stamp0 = BJ.get('stamp_t', CT.get('stamp', DUR))
cliff0 = BJ.get('cliff_t', black0)
first = next((s['t0'] for s in BJ.get('scenes', []) if s['id'] not in ('recap',)), 0.0)
if 'recap' in SCN: A(mus, pad([45, 52, 57], SCN['recap']['t1'] + .2), 0, .1)
if cliff0 - first > .5:
    groove(first + .05, cliff0, MUSIC['prog'], v=MUSIC['groove_v'])
    if MUSIC['theme']: theme(first + B, .11, until=cliff0)
if MUSIC['tension'] and black0 - cliff0 > .2: A(mus, pad([33, 40], black0 - cliff0 + .3, att=.15, rel=.2), cliff0, .12)
gate = np.ones(N)
for a, b in BJ.get('silence', []): gate[int(a * SR):int(b * SR)] = 0
mus *= gate[:, None]
st = np.zeros((N, 2))
add(st, glock(84, 2.0), stamp0 + .1, .12, .1); add(st, pad([48, 55, 60], max(.3, DUR - stamp0 + .2), att=.1), stamp0, .07)

# ── foley library ──
def brush(v=1., d=.22):
    tt = t_(d); return norm(bp(noise(d), 1800, 9000) * np.sin(np.pi * tt / d) ** 1.5 + hp(noise(d), 6000) * env_exp(d, .03) * .4) * v
def whoosh(v=1., d=.35):
    tt = t_(d); f = np.linspace(500, 3500, len(tt)); x = bp(noise(d), 300, 7000) * np.sin(np.pi * tt / d) ** 2
    return norm(x * (.6 + .4 * np.sin(2 * np.pi * np.cumsum(f) / SR * .01))) * v
def hit(v=1.):
    d = .5; tt = t_(d)
    x = np.sin(2 * np.pi * np.cumsum(60 + 140 * np.exp(-tt / .02)) / SR) * env_exp(d, .12) + bp(noise(d), 200, 4000) * env_exp(d, .03) * .8
    return norm(np.tanh(x * 2)) * v
def harp(v=1.):
    d = 1.2; x = np.zeros(int(d * SR))
    for k, f in enumerate((440, 523, 659, 880, 1047)):
        s0 = int(k * .07 * SR); y = np.sin(2 * np.pi * f * t_(d - k * .07)) * np.exp(-t_(d - k * .07) / .35); x[s0:s0 + len(y)] += y
    return norm(x) * v
def shine(v=1.): d = .9; tt = t_(d); return norm(sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt / (.35 / k)) for k, f in enumerate((2960, 4430, 6210, 7900), 1))) * v
def paper(v=1.):
    d = .6; tt = t_(d); x = bp(noise(d), 700, 6000) * (.4 + .6 * np.sin(2 * np.pi * (6 + 9 * tt) * tt) ** 2) * np.sin(np.pi * tt / d) ** 1.2
    return norm(x) * v
def stamp(v=1.):
    d = .45; tt = t_(d)
    x = np.sin(2 * np.pi * np.cumsum(70 + 110 * np.exp(-tt / .015)) / SR) * env_exp(d, .08) + bp(noise(d), 500, 3000) * env_exp(d, .02) * .7
    return norm(np.tanh(x * 2.2)) * v
def thunder(v=1.):
    d = 3.2; tt = t_(d)
    crack = bp(noise(d), 300, 9000) * np.exp(-tt / .06) * 1.3
    roll = lp(noise(d), 160, 3) * (np.minimum(1, tt / .15) * np.exp(-tt / 1.1)) * (1 + .6 * np.sin(2 * np.pi * 3 * tt) * np.exp(-tt / .8))
    return norm(np.tanh((crack + roll * 6) * 1.2)) * v
def rain(v=1., d=3.0):
    r = np.random.default_rng(11); n = int(d * SR)
    x = bp(r.standard_normal(n), 400, 9000) * .6 + lp(r.standard_normal(n), 500) * .9
    drops = np.zeros(n)
    for _ in range(int(d * 140)):
        i = r.integers(0, max(1, n - 800)); f = r.uniform(1500, 5000); tt = np.arange(600) / SR
        drops[i:i + 600] += np.sin(2 * np.pi * f * tt) * np.exp(-tt / .004) * r.uniform(.1, .5)
    e = np.minimum(1, np.arange(n) / (.3 * SR)) * np.minimum(1, (n - np.arange(n)) / (.5 * SR))
    return norm((x + drops * .6) * e) * v
def drip(v=1., f0=1700):
    d = .5; tt = t_(d); f = f0 * (1 + 1.2 * np.exp(-tt / .012))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / .035) + hp(noise(d), 3000) * np.exp(-tt / .003) * .4
    return norm(room(x, .4, .35, 3)[:len(x)]) * v
def tick(v=1.):
    d = .05; tt = t_(d); return norm(hp(noise(d), 4000) * np.exp(-tt / .0012) + np.sin(2 * np.pi * 3600 * tt) * np.exp(-tt / .004) * .5) * v
def tear(v=1.):
    d = .85; tt = t_(d); cr = rng.random(len(tt)) ** 7
    x = bp(noise(d), 900, 7000) * (cr * 1.4 + .12) * np.sin(np.pi * np.clip(tt / d, 0, 1)) ** .6
    return norm(room(x, .5, .25, 5)[:len(x)]) * v
def bell(v=1.):
    d = 1.8; tt = t_(d); f = 220
    x = sum(a * np.sin(2 * np.pi * f * k * tt) * np.exp(-tt / tau) for k, a, tau in ((1, 1, .9), (2.0, .4, .5), (2.76, .3, .3), (5.4, .12, .15)))
    return norm(x * np.minimum(1, tt / .003)) * v
def shutter(v=1.):
    d = 1.0; tt = t_(d); am = (np.sin(2 * np.pi * 17 * tt) > 0).astype(float) * .7 + .3
    x = bp(noise(d), 250, 3500) * am * np.exp(-tt / .35)
    for f in (420, 760, 1310, 2100): x += np.sin(2 * np.pi * f * tt + rng.random()) * am * np.exp(-tt / .25) * .25
    return norm(np.tanh(x * 2)) * v
def glass(v=1.):
    d = 1.4; tt = t_(d); x = bp(noise(d), 1500, 12000) * np.exp(-tt / .04) * 1.2
    for _ in range(40):
        i = int(rng.uniform(0, .5) ** 2 * SR); f = rng.uniform(2500, 9000); n = int(.25 * SR); t2 = np.arange(n) / SR
        if i + n < len(x): x[i:i + n] += np.sin(2 * np.pi * f * t2) * np.exp(-t2 / rng.uniform(.01, .06)) * rng.uniform(.2, .8)
    return norm(x) * v
def heart(v=1.):
    d = 1.0; x = np.zeros(int(d * SR))
    for t0, g in ((0, 1), (.24, .7)):
        tt = t_(.3); y = np.sin(2 * np.pi * np.cumsum(45 + 25 * np.exp(-tt / .03)) / SR) * np.exp(-tt / .09) * g; i = int(t0 * SR); x[i:i + len(y)] += y
    return norm(lp(x, 300)) * v
FX = {'brush': brush, 'whoosh': whoosh, 'hit': hit, 'harp': harp, 'shine': shine, 'paper': paper, 'stamp': stamp, 'thunder': thunder,
      'rain': rain, 'drip': drip, 'tick': tick, 'tear': tear, 'bell': bell, 'shutter': shutter, 'glass': glass, 'heart': heart}
GAIN = {'brush': .35, 'whoosh': .4, 'hit': .7, 'harp': .3, 'shine': .3, 'paper': .5, 'stamp': .8, 'thunder': 1.0, 'rain': .35, 'drip': .6,
        'tick': .45, 'tear': .8, 'bell': .45, 'shutter': .85, 'glass': .9, 'heart': .9}
for e in EVJ.get('ev', []):
    f = FX.get(e['type'])
    if f is None: print('mix: unknown event', e['type']); continue
    x = f(1., e['d']) if e['type'] == 'rain' and e.get('d') else f(1.)
    A(amb if e['type'] == 'rain' else fx, x, e['t'], e.get('g', 1) * GAIN.get(e['type'], .5), e.get('pan', 0))

# ── voice ──
vo = np.zeros((N, 2)); duck = np.ones(N)
spp = os.path.join(HERE, 'voice', 'spans.json')
SPANS = json.load(open(spp, encoding='utf-8')) if os.path.exists(spp) else {}
for v in BJ.get('voice', []):
    f = os.path.join(HERE, 'voice', v['id'] + '.wav')
    if not os.path.exists(f): print('mix: missing voice', v['id']); continue
    x, sr = sf.read(f); x = x if x.ndim == 1 else x.mean(1)
    if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
    sp = SPANS.get(v['id'])
    if sp: x = x[max(0, int((sp['t0'] - .05) * SR)):int((sp['t1'] + .14) * SR)]
    if not len(x): continue
    x = compress(norm(x, .9), .25, 3.5); x = norm(x, .9)
    if v.get('room'): x = norm(room(x, .55, .28, 9), .9)
    i0 = int(v['t'] * SR); n = min(len(x), N - i0)
    if n <= 0: continue
    vo[i0:i0 + n] += np.stack([x[:n], x[:n]], 1)
    r = int(.12 * SR); g = np.ones(N); g[i0:i0 + n] = .3
    g[max(0, i0 - r):i0] = np.linspace(1, .3, i0 - max(0, i0 - r)); e = min(N, i0 + n + r); g[i0 + n:e] = np.linspace(.3, 1, e - i0 - n)
    duck = np.minimum(duck, g)
    print('voice', v['id'], f"{v['t']:.2f}-{v['t'] + n / SR:.2f}")
music = mus * duck[:, None] + st
amb = amb * (.55 + .45 * duck)[:, None]
mix = music * .8 + fx * .9 + amb + vo * 1.6
mix = np.stack([compress(mix[:, k], .3, 3.) for k in range(2)], 1)
blk = np.ones(N); blk[int(black0 * SR):int(stamp0 * SR)] = 0          # the hard cut to silence (black), then the stamp
mix *= blk[:, None]
f0, f1 = BJ.get('fade_out', [DUR - .5, DUR]); fd = np.ones(N); a, b = int(f0 * SR), int(f1 * SR); fd[a:b] = np.linspace(1, 0, b - a) ** 1.4; fd[b:] = 0
mix = mix * fd[:, None] * 1.2
mix = np.stack([limit(mix[:, k], .92) for k in range(2)], 1)
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
sf.write(os.path.join(HERE, 'out', 'mix.wav'), mix[:int(DUR * SR)].astype(np.float32), SR)
print('mix ok', DUR)
