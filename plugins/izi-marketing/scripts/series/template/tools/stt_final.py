"""STT on the delivered film: for every voice line, transcribe the window [t-0.1, t+len+0.35] of episode.mp4's audio (faster-whisper).
Writes out/stt_final.txt (script vs heard, for the eye) and out/stt_final.json ({id: {script, heard, ratio, missed}}; meta.py reads it).
A line is "missed" when the heard text matches the script below MISS_RATIO (default 0.5, character similarity after normalising)."""
import os, re, json, subprocess, difflib, unicodedata
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = json.load(open(os.path.join(HERE, 'episode.json'), encoding='utf-8')); LANG = EP.get('series', {}).get('lang', 'vi')
BJ = json.load(open(os.path.join(HERE, 'beats.json'), encoding='utf-8'))
spp = os.path.join(HERE, 'voice', 'spans.json'); SP = json.load(open(spp, encoding='utf-8')) if os.path.exists(spp) else {}
wav = os.path.join(HERE, 'out', 'final16k.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(HERE, 'episode.mp4'), '-ac', '1', '-ar', '16000', wav], check=True)
x, sr = sf.read(wav); m = WhisperModel(os.environ.get('WM', 'mobiuslabsgmbh/faster-whisper-large-v3-turbo'), device='cpu', compute_type='int8')
txt = {l['id']: l['text'].replace('|', ' ') for l in BJ['lines']}
norm = lambda s: re.sub(r'[\W_]+', '', unicodedata.normalize('NFC', s).casefold())
MISS = float(os.environ.get('MISS_RATIO', '.5'))
rows, res = [], {}
for v in BJ['voice']:
    f = os.path.join(HERE, 'voice', v['id'] + '.wav')
    if v['id'] in SP: ln = SP[v['id']]['t1'] - SP[v['id']]['t0']
    elif os.path.exists(f): ln = sf.info(f).duration
    else: ln = 1.0
    a = int(max(0, v['t'] - .1) * sr); b = int((v['t'] + ln + .35) * sr)
    seg = np.concatenate([np.zeros(sr // 2), x[a:b], np.zeros(sr // 2)]).astype(np.float32)
    heard = ' '.join(z.text.strip() for z in m.transcribe(seg, language=LANG)[0])
    ratio = difflib.SequenceMatcher(None, norm(txt.get(v['id'], '')), norm(heard)).ratio()
    res[v['id']] = {'script': txt.get(v['id'], ''), 'heard': heard, 'ratio': round(ratio, 3), 'missed': ratio < MISS}
    rows.append(f"{v['id']:8s} {v['t']:6.2f}  {'MISS' if ratio < MISS else 'ok  '} {ratio:.2f}  script: {txt.get(v['id'], '')}\n{'':24s}heard:  {heard}")
open(os.path.join(HERE, 'out', 'stt_final.txt'), 'w', encoding='utf-8').write('\n'.join(rows) + '\n')
json.dump(res, open(os.path.join(HERE, 'out', 'stt_final.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n'.join(rows))
