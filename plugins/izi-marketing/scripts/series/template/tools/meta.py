"""meta.py — render.json of an episode (last step of build.sh), plus two helpers for build.sh.

  $PY tools/meta.py                    measure episode.mp4 and write render.json
  python3 tools/meta.py --contact-times    the contact-sheet times (middle of every scene in beats.json), space-separated
  python3 tools/meta.py --shell            SIZE / FPS / readcheck parameters / POSTER_T as shell assignments (QUICK=1 → 540x960, 12 fps)

render.json: kind, id, series, n, lang, size, fps, duration, lufs (ffmpeg ebur128), has_audio, silent_lines (voice windows with RMS < −45 dBFS
in the delivered audio), readcheck (out/readcheck.txt), stt (out/stt_final.json), tts (voice/models.json + voice/lines.tsv), recap, cliff_t,
black, stamp_t, images (library / new = ep<n>_*), missing_glyphs (fontTools on fonts/<role>.ttf|.woff2 over the texts of beats.json),
ai_generated, flags. --shell and --contact-times use only the standard library.
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = json.load(open(os.path.join(HERE, 'episode.json'), encoding='utf-8'))
SER = EP.get('series', {})


def beats():
    return json.load(open(os.path.join(HERE, 'beats.json'), encoding='utf-8'))


def shell():
    q = os.environ.get('QUICK') == '1'
    w, h = SER.get('size', [1080, 1920])
    rc = SER.get('readcheck', {})
    if q: w, h = w // 2 - (w // 2) % 2, h // 2 - (h // 2) % 2
    fps = 12 if q else SER.get('fps', 24)
    try: poster = beats().get('poster')
    except (OSError, ValueError): poster = None
    print(f"SIZE={w}x{h}\nFPS={fps}\nLATIN={rc.get('latin_cps', 17)}\nCJK={rc.get('cjk_cps', 4.5)}\nPAD={rc.get('pad', .8)}\nRMIN={rc.get('min', 1.5)}")
    print(f"POSTER_T={poster if poster is not None else 1.0}")


def contact_times():
    print(' '.join(f"{(s['t0'] + s['t1']) / 2:.2f}" for s in beats()['scenes']))


def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate:format=duration', '-of', 'json', path],
                       capture_output=True, text=True)
    return json.loads(r.stdout or '{}')


def lufs(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-filter_complex', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True)
    m = re.findall(r'I:\s+(-?[\d.]+)\s+LUFS', r.stderr)
    return float(m[-1]) if m else None


def main():
    import numpy as np, soundfile as sf
    mp4 = os.path.join(HERE, 'episode.mp4')
    BJ = beats()
    n, e = int(EP.get('n', 1)), int(EP.get('e', 1) or 1)
    pj = probe(mp4) if os.path.exists(mp4) else {}
    vs = [s for s in pj.get('streams', []) if s.get('codec_type') == 'video']
    aus = [s for s in pj.get('streams', []) if s.get('codec_type') == 'audio']
    size = [int(vs[0]['width']), int(vs[0]['height'])] if vs else None
    fps = None
    if vs:
        a, b = (vs[0].get('r_frame_rate') or '0/1').split('/'); fps = round(int(a) / max(1, int(b)), 3)
    dur = float((pj.get('format') or {}).get('duration') or 0)
    flags, silent, has_audio, loud = [], [], bool(aus), None
    # audio: loudness + RMS of every voice window
    if aus:
        loud = lufs(mp4)
        wav = os.path.join(HERE, 'out', 'meta48k.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-ac', '1', '-ar', '48000', wav], check=True)
        x, sr = sf.read(wav)
        peak = float(np.abs(x).max()) if len(x) else 0.0
        if peak < 10 ** (-60 / 20): has_audio = False
        spp = os.path.join(HERE, 'voice', 'spans.json'); SP = json.load(open(spp, encoding='utf-8')) if os.path.exists(spp) else {}
        for v in BJ.get('voice', []):
            f = os.path.join(HERE, 'voice', v['id'] + '.wav')
            if v['id'] in SP: ln = SP[v['id']]['t1'] - SP[v['id']]['t0']
            elif os.path.exists(f): ln = sf.info(f).duration
            else: ln = 0.6
            a, b = int(v['t'] * sr), int((v['t'] + max(.2, ln)) * sr)
            seg = x[a:b]
            rms = float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0
            if not os.path.exists(f) or rms < 10 ** (-45 / 20): silent.append(v['id'])
    if not has_audio: flags.append('no_audio')
    if silent: flags.append('silent_line')
    # readcheck
    rp = os.path.join(HERE, 'out', 'readcheck.txt')
    if os.path.exists(rp):
        txt = open(rp, encoding='utf-8').read()
        readcheck = 'fail' if re.search(r'^BAD ', txt, re.M) else 'ok'
    else:
        readcheck = 'not_run'
    if readcheck != 'ok': flags.append('readcheck_fail')
    # STT (skipped by QUICK=1)
    sj = os.path.join(HERE, 'out', 'stt_final.json')
    if os.path.exists(sj):
        st = json.load(open(sj, encoding='utf-8'))
        stt = {'checked': True, 'lines': len(st), 'missed': [k for k, v in st.items() if v.get('missed')]}
        if stt['missed']: flags.append('stt_miss')
    else:
        stt = {'checked': False, 'lines': len(BJ.get('voice', [])), 'missed': []}
    # TTS: voice/models.json ({id: model}) + lines.tsv (char → voice)
    tcfg = SER.get('tts', {})
    mp = os.path.join(HERE, 'voice', 'models.json')
    models = json.load(open(mp, encoding='utf-8')) if os.path.exists(mp) else {}
    voices = {}
    lp = os.path.join(HERE, 'voice', 'lines.tsv')
    if os.path.exists(lp):
        for line in open(lp, encoding='utf-8'):
            p = line.rstrip('\n').split('\t')
            if len(p) >= 4 and not line.startswith('#'): voices[p[1].strip()] = p[2].strip()
    count = {}
    for m in models.values(): count[m] = count.get(m, 0) + 1
    fb = sorted(k for k, m in models.items() if tcfg.get('model') and m != tcfg.get('model'))
    engine = 'edge' if any('edge' in str(m).lower() or 'neural' in str(m).lower() for m in models.values()) else ('gemini' if models else None)
    if fb: flags.append('tts_fallback')
    if engine == 'edge': flags.append('edge_tts')
    # images
    lib_imgs, new_imgs = [], []
    ip = os.path.join(HERE, 'tools', 'images.txt')
    if os.path.exists(ip):
        for line in open(ip, encoding='utf-8'):
            p = line.split('#')[0].split()
            if len(p) < 2: continue
            raw = os.path.basename(p[1]).rsplit('.', 1)[0] if '/' in p[1] else p[1]
            (new_imgs if raw.startswith(f'ep{n}_') else lib_imgs).append(raw)
    lib_imgs, new_imgs = list(dict.fromkeys(lib_imgs)), list(dict.fromkeys(new_imgs))
    if len(new_imgs) > int((SER.get('image') or {}).get('max_new_per_episode', 3)): flags.append('new_images>3')
    # glyph coverage: texts of beats.json by font role
    role = {'balloon': 'balloon', 'box': 'balloon', 'stamp': 'balloon', 'next': 'balloon', 'label': 'label', 'sign': 'label', 'shout': 'heavy'}
    missing, unchecked = [], []
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        TTFont = None
    cmaps = {}
    for l in BJ.get('lines', []):
        r = role.get(l.get('kind'))
        if not r: continue
        if r not in cmaps:
            cmaps[r] = None
            for ext in ('ttf', 'woff2'):
                fp = os.path.join(HERE, 'fonts', f'{r}.{ext}')
                if TTFont and os.path.exists(fp):
                    try: cmaps[r] = set(TTFont(fp).getBestCmap().keys()); break
                    except Exception: continue
            if cmaps[r] is None: unchecked.append(r)
        if cmaps[r] is None: continue
        for ch in l.get('text', '').replace('|', ''):
            if ch.isspace(): continue
            if ord(ch) not in cmaps[r] and {'char': ch, 'font': r} not in missing: missing.append({'char': ch, 'font': r})
    if missing: flags.append('missing_glyph')
    maxs = float((SER.get('episode') or {}).get('max_s', 60))
    if dur > maxs: flags.append('over_60s')
    recap, black, stamp_t = BJ.get('recap'), BJ.get('black'), BJ.get('stamp_t')
    if n >= 2 and e != 1 and not recap: flags.append('no_recap')
    if not black: flags.append('no_black')
    if stamp_t is None: flags.append('no_stamp')
    R = {'kind': 'episode', 'id': EP.get('id'), 'series': SER.get('title', ''), 'n': n, 'lang': SER.get('lang', 'vi'),
         'size': size, 'fps': fps, 'duration': round(dur, 3), 'lufs': loud, 'has_audio': has_audio,
         'silent_lines': silent, 'readcheck': readcheck, 'stt': stt,
         'tts': {'engine': engine, 'model': tcfg.get('model'), 'models': count, 'fallback_lines': fb, 'voices': voices},
         'recap': recap, 'cliff_t': BJ.get('cliff_t'), 'black': black, 'stamp_t': stamp_t,
         'images': {'library': lib_imgs, 'new': new_imgs}, 'missing_glyphs': missing,
         'ai_generated': True, 'flags': flags}
    if unchecked: R['fonts_unchecked'] = unchecked
    if os.environ.get('QUICK') == '1': R['quick'] = True
    json.dump(R, open(os.path.join(HERE, 'render.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('render.json', R['size'], R['duration'], 's', 'lufs', loud, 'flags', flags)


if __name__ == '__main__':
    if '--shell' in sys.argv: shell()
    elif '--contact-times' in sys.argv: contact_times()
    else: main()
