#!/bin/sh
# build.sh — one command for one episode (Manga Panels, dubbed). Run from anywhere: sh mkt/videos/F-xxx-<slug>/build.sh
#   beats.py → prep_all.sh (library drawings → screentone img/) → fonts.sh → events → mix.py → picture → mux (−14 LUFS)
#   → readcheck (series.readcheck; fail → exit 1) → cues + srt → x264 delivery → poster → contact sheet → STT on the final audio → meta.py
# Delivered (fixed names): episode.mp4, poster.jpg, contact.jpg, subtitles.srt, render.json; work files in out/.
# Env: LIB = lemo-opuscar library (default ~/lemo-opuscar) · WORKERS = render workers (default 3) · QUICK=1 → 540×960, 12 fps, no STT (tests)
#      RENDER_SLOTS (lemo-opuscar) limits full-film renders running at once · FONTS_OFFLINE=1 skips font downloads.
# Exit: 0 ok · 1 a step failed (readcheck included) · 3 lemo-opuscar missing.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$HOME/lemo-opuscar}; export LIB
if [ ! -f "$LIB/core/render/video.mjs" ] || [ ! -x "$LIB/.venv/bin/python" ]; then
  echo "lemo-opuscar not found at $LIB (need core/render/video.mjs and .venv/bin/python)." >&2
  echo "Install: sh <skill lemo-opuscar>/scripts/setup.sh && sh <skill lemo-opuscar>/scripts/setup.sh deps voice   (or set LIB=<library folder>)" >&2
  exit 3
fi
PY="$LIB/.venv/bin/python"; export PY
WORKERS=${WORKERS:-3}
mkdir -p "$HERE/out" "$HERE/img" "$HERE/stills" "$HERE/fonts"
python3 "$HERE/tools/beats.py" >/dev/null
eval "$(python3 "$HERE/tools/meta.py" --shell)"
echo "build: $(basename "$HERE") ${SIZE} ${FPS} fps$([ "${QUICK:-0}" = 1 ] && echo ' (QUICK)')"
sh "$HERE/tools/prep_all.sh"
sh "$HERE/tools/fonts.sh" >/dev/null
cd "$LIB"
node core/render/events.mjs "$HERE" --size "$SIZE" >/dev/null
"$PY" "$HERE/mix.py" >/dev/null
node core/render/video.mjs "$HERE" --fps "$FPS" --workers "$WORKERS" --size "$SIZE" --out "$HERE/out/video.mp4"
# LEMO_COLOR=bt709: standard limited-range yuv420p / bt709 (what TikTok, Reels and Shorts expect) instead of full-range yuvj420p
LEMO_COLOR=${LEMO_COLOR:-bt709} sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/out/master.mp4" "$FPS" 1
if node core/render/readcheck.mjs "$HERE" --size "$SIZE" --latin-cps "$LATIN" --cjk-cps "$CJK" --pad "$PAD" --min "$RMIN" > "$HERE/out/readcheck.txt"; then
  echo "readcheck ok"
else
  grep -E '^BAD|NOT CHECKED' "$HERE/out/readcheck.txt" | tail -20 >&2; echo "readcheck failed (out/readcheck.txt)" >&2; exit 1
fi
"$PY" "$HERE/tools/cues.py" >/dev/null && "$PY" core/render/srt.py "$HERE/out/cues.json" "$HERE/subtitles.srt"
# delivery copy: x264 CRF 30 (screentone survives), AAC copied from the master (48 kHz, −14 LUFS). The master stays in out/.
ffmpeg -v error -y -i "$HERE/out/master.mp4" -c:v libx264 -preset slow -crf 30 -pix_fmt yuv420p -movflags +faststart -c:a copy "$HERE/episode.mp4"
# poster: the evidence frame (beats.py POSTER), never the punchline
ffmpeg -v error -y -ss "$POSTER_T" -i "$HERE/episode.mp4" -frames:v 1 -q:v 2 "$HERE/poster.jpg"
# contact sheet: one frame per scene (middle of each scene in beats.json), 7 columns × 300 px
rm -f "$HERE"/stills/c_*.jpg
# shellcheck disable=SC2046
node core/render/still.mjs "$HERE" $(python3 "$HERE/tools/meta.py" --contact-times) --prefix c_ --size "$SIZE" >/dev/null
"$PY" core/render/sheet.py "$HERE/contact.jpg" $(ls "$HERE"/stills/c_*.jpg | sort -t_ -k2 -n) --cols 7 --w 300
if [ "${QUICK:-0}" != 1 ]; then "$PY" "$HERE/tools/stt_final.py" >/dev/null; else rm -f "$HERE/out/stt_final.json"; fi
"$PY" "$HERE/tools/meta.py"
echo "done: $HERE/episode.mp4"
