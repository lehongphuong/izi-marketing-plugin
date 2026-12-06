"""STT check of single takes: prints each wav's transcript, speech span and duration. Usage: $PY tools/stt.py a.wav b.wav …
Language from episode.json; model from env WM (default mobiuslabsgmbh/faster-whisper-large-v3-turbo)."""
import json, os, sys
import soundfile as sf
from faster_whisper import WhisperModel
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try: LANG = json.load(open(os.path.join(HERE, 'episode.json'), encoding='utf-8')).get('series', {}).get('lang', 'vi')
except OSError: LANG = os.environ.get('STT_LANG', 'vi')
m = WhisperModel(os.environ.get('WM', 'mobiuslabsgmbh/faster-whisper-large-v3-turbo'), device='cpu', compute_type='int8')
for f in sys.argv[1:]:
    segs, _ = m.transcribe(f, language=LANG, word_timestamps=True, vad_filter=False)
    segs = list(segs); x, sr = sf.read(f)
    txt = ' '.join(s.text.strip() for s in segs)
    t0 = segs[0].start if segs else 0; t1 = segs[-1].end if segs else 0
    print(f"{f}\t{len(x)/sr:.2f}s\tspeech {t0:.2f}-{t1:.2f}\t{txt}")
