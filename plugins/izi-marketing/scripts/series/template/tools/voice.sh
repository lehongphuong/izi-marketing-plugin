#!/bin/sh
# tools/voice.sh [id …] — voice/lines.tsv → voice/<id>.wav with Gemini TTS (mkt/bin/video/tts.py), one locked voice per character.
#   lines.tsv: <line_id> TAB <char_id> TAB <voice> TAB <text with an inline [tag] at the start>   (no --style: tags go in the text)
#   "reuse:F-006/voice/tu8.wav" in the text column copies a line from an earlier episode (recap). Existing wavs are kept.
#   Model = series.tts.model. FALLBACK=1 adds --fallback-model <series.tts.fallback_model> ONLY when episode.json "air" is ≥ today + 2 days
#   (a buffer episode); lines read by the fallback model are listed in voice/models.json and must be read again before the 24 h window.
#   Writes voice/models.json ({id: model}). tts exit 4 (daily quota) → stops, prints TTS_QUOTA, exit 4.
#   At the end adds one COST row (tts, lines not served from the cache) to SERIES-NOTES.md via series.py cost add.
# Env: TTS (path to tts.py, default ../../bin/video/tts.py), SERIES_PY (default ../../bin/series/series.py).
HERE=$(cd "$(dirname "$0")/.." && pwd)
exec python3 - "$HERE" "$@" <<'PY'
import datetime, glob, json, os, shutil, subprocess, sys
here, want = sys.argv[1], set(sys.argv[2:])
mkt = os.path.normpath(os.path.join(here, "..", ".."))
tts = os.environ.get("TTS") or os.path.join(mkt, "bin", "video", "tts.py")
spy = os.environ.get("SERIES_PY") or os.path.join(mkt, "bin", "series", "series.py")
ep = json.load(open(os.path.join(here, "episode.json"), encoding="utf-8"))
ser = ep.get("series", {}); cfg = ser.get("tts", {})
model, fb_model, lang = cfg.get("model"), cfg.get("fallback_model"), ser.get("lang", "vi")
fallback = os.environ.get("FALLBACK") == "1"
if fallback:
    air = ep.get("air")
    ok = False
    if air:
        a = datetime.datetime.fromisoformat(air.replace("Z", "+00:00"))
        a = a if a.tzinfo else a.astimezone()
        ok = a.date() >= (datetime.datetime.now(a.tzinfo).date() + datetime.timedelta(days=2))
    if not ok:
        print("voice.sh: FALLBACK=1 ignored — the episode airs in less than 2 days (or has no air date): main model only", file=sys.stderr)
        fallback = False
vdir = os.path.join(here, "voice"); os.makedirs(vdir, exist_ok=True)
mp = os.path.join(vdir, "models.json")
models = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {}
fresh, done, rc = 0, 0, 0
for line in open(os.path.join(vdir, "lines.tsv"), encoding="utf-8"):
    if not line.strip() or line.lstrip().startswith("#"): continue
    p = line.rstrip("\n").split("\t")
    if len(p) < 4: print(f"voice.sh: bad line (need 4 TAB columns): {line.strip()[:60]}", file=sys.stderr); continue
    lid, char, voice, text = p[0].strip(), p[1].strip(), p[2].strip(), "\t".join(p[3:]).strip()
    if want and lid not in want: continue
    out = os.path.join(vdir, lid + ".wav")
    if os.path.exists(out) and os.path.getsize(out) > 0: continue
    if text.startswith("reuse:"):
        ref = text[6:].strip()                        # F-006/voice/tu8.wav
        fid, rest = ref.split("/", 1)
        cands = glob.glob(os.path.join(mkt, "videos", fid + "-*", rest)) + glob.glob(os.path.join(mkt, "videos", fid, rest))
        if not cands: print(f"voice.sh: {lid}: reuse source not found: {ref}", file=sys.stderr); rc = 1; continue
        shutil.copy(cands[0], out); src_models = os.path.join(os.path.dirname(cands[0]), "models.json")
        if os.path.exists(src_models):
            m0 = json.load(open(src_models, encoding="utf-8")).get(os.path.basename(rest)[:-4])
            if m0: models[lid] = m0
        print(f"{lid}: reuse {ref}"); done += 1; continue
    cmd = [sys.executable, tts, "--engine", "gemini", "--voice", voice, "--lang", lang, "--text", text, "--out", out]
    if model: cmd += ["--model", model]
    if fallback and fb_model: cmd += ["--fallback-model", fb_model]
    r = subprocess.run(cmd, cwd=mkt, capture_output=True, text=True)
    try: j = json.loads((r.stdout or "").strip().splitlines()[-1])
    except (ValueError, IndexError): j = {}
    if r.returncode == 4:
        u = subprocess.run([sys.executable, tts, "--usage", "--model", j.get("model") or model or ""], cwd=mkt, capture_output=True, text=True)
        try:
            uj = json.loads(u.stdout); mm = uj["models"].get(j.get("model") or model, {}); left = mm.get("limit", 0) - mm.get("used", 0)
            reset = datetime.datetime.fromisoformat(uj["reset_at"]).astimezone().strftime("%H:%M"); lim = mm.get("limit", "?")
        except Exception:
            left, lim, reset = 0, "?", "?"
        print(f"TTS_QUOTA: {j.get('model') or model} {left}/{lim} mở lại {reset}")
        rc = 4; break
    if r.returncode != 0:
        print(f"voice.sh: {lid}: tts exit {r.returncode}: {(r.stdout or r.stderr).strip()[-300:]}", file=sys.stderr); rc = rc or 1; continue
    models[lid] = j.get("model") or model
    if not j.get("cached"): fresh += 1
    done += 1
    print(f"{lid}: {j.get('model')} {j.get('duration')}s" + (" (fallback model)" if j.get("model_fallback") else "") + (" (cache)" if j.get("cached") else ""))
json.dump(models, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if fresh and os.path.exists(spy):
    notes = os.path.join(here, "SERIES-NOTES.md")
    used = sorted(set(m for k, m in models.items()))
    subprocess.run([sys.executable, spy, "cost", "--mkt", mkt, "add", "--notes", notes, "--kind", "tts", "--n", str(fresh),
                    "--what", f"lồng tiếng {fresh} câu ({', '.join(used)})"], check=False)
print(f"voice.sh: {done} lines ready, {fresh} new requests")
sys.exit(rc)
PY
