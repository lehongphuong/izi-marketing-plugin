"""voice/*.wav → voice/spans.json: speech start / end of each line from word timestamps (faster-whisper) + transcript.
Language from episode.json; model from env WM (default mobiuslabsgmbh/faster-whisper-large-v3-turbo). Run with $LIB/.venv/bin/python."""
import json, glob, os, sys
from faster_whisper import WhisperModel
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANG = json.load(open(os.path.join(HERE, 'episode.json'), encoding='utf-8')).get('series', {}).get('lang', 'vi')
m = WhisperModel(os.environ.get('WM', 'mobiuslabsgmbh/faster-whisper-large-v3-turbo'), device='cpu', compute_type='int8')
sp = os.path.join(HERE, 'voice', 'spans.json')
out = json.load(open(sp, encoding='utf-8')) if os.path.exists(sp) else {}
only = set(sys.argv[1:])
for f in sorted(glob.glob(os.path.join(HERE, 'voice', '*.wav'))):
    k = os.path.basename(f)[:-4]
    if only and k not in only: continue
    segs = list(m.transcribe(f, language=LANG, word_timestamps=True)[0])
    w = [x for s in segs for x in (s.words or [])]
    if not w: print(k, 'no speech heard'); continue
    out[k] = {'t0': round(float(w[0].start), 3), 't1': round(float(w[-1].end), 3), 'text': ' '.join(s.text.strip() for s in segs)}
    print(k, out[k])
json.dump(out, open(sp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
