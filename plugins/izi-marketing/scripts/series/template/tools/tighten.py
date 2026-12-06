"""Shorten long pauses inside a TTS take (Gemini leaves ~0.5 s between short sentences): every quiet gap longer than max is cut to keep,
with 15 ms crossfades. The original is kept in voice/takes/<id>_orig.wav.  Usage: $PY tools/tighten.py id[:max[:keep]] …"""
import sys, os, shutil, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(HERE, 'voice', 'takes'), exist_ok=True)
for arg in sys.argv[1:]:
    p = arg.split(':'); vid = p[0]; mx = float(p[1]) if len(p) > 1 else .22; keep = float(p[2]) if len(p) > 2 else .14
    f = os.path.join(HERE, 'voice', vid + '.wav'); o = os.path.join(HERE, 'voice', 'takes', vid + '_orig.wav')
    if not os.path.exists(o): shutil.copy(f, o)
    x, sr = sf.read(o); x = x if x.ndim == 1 else x.mean(1)
    hop = int(.01 * sr); e = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x), hop)])
    q = e < max(.012, e.max() * .04)
    out = []; i = 0; n = len(e); last = 0
    while i < n:
        if q[i]:
            j = i
            while j < n and q[j]: j += 1
            if (j - i) * .01 > mx and i > 0 and j < n:          # internal gap only
                a = i * hop + int(keep / 2 * sr); b = j * hop - int(keep / 2 * sr)
                out.append(x[last:a]); last = b
            i = j
        else: i += 1
    out.append(x[last:])
    fd = int(.015 * sr); y = out[0]
    for s in out[1:]:
        r = np.linspace(1, 0, fd); y = np.concatenate([y[:-fd], y[-fd:] * r + s[:fd] * (1 - r), s[fd:]])
    sf.write(f, y, sr); print(vid, f"{len(x)/sr:.2f}s -> {len(y)/sr:.2f}s")
