#!/usr/bin/env bash
# check-tools.sh — kiểm công cụ video cho agent `video`. In từng dòng `TÊN: ok|THIẾU — cách cài`. Luôn exit 0.
# Dùng: bash mkt/bin/video/check-tools.sh [mkt/assets]   — khoá chỉ in tên + có/chưa, KHÔNG in giá trị.
ok() { printf '%s: ok %s\n' "$1" "$2"; }; miss() { printf '%s: THIẾU — %s\n' "$1" "$2"; }; opt() { printf '%s: chưa (tuỳ chọn) — %s\n' "$1" "$2"; }
ASSETS="${1:-mkt/assets}"
if command -v ffmpeg >/dev/null; then ok ffmpeg "($(ffmpeg -version 2>/dev/null | head -1 | awk '{print $3}'))"; else miss ffmpeg "brew install ffmpeg (macOS) / apt install ffmpeg; lemo-opuscar cần ffmpeg ≥ 7"; fi
if command -v ffmpeg >/dev/null; then
  f=$(ffmpeg -hide_banner -filters 2>/dev/null)
  m=""; for x in overlay sidechaincompress loudnorm silenceremove atempo gblur; do echo "$f" | grep -q " $x " || m="$m $x"; done
  [ -z "$m" ] && ok ffmpeg-filters "(overlay, sidechaincompress, loudnorm… — make-reel không cần drawtext)" || miss ffmpeg-filters "thiếu:$m — cài ffmpeg đầy đủ"
fi
if python3 -c 'import PIL' 2>/dev/null; then ok Pillow "($(python3 -c 'import PIL;print(PIL.__version__)'))"; else miss Pillow "pip3 install Pillow (make-reel.py vẽ phụ đề bằng Pillow)"; fi
if command -v edge-tts >/dev/null || python3 -c 'import edge_tts' 2>/dev/null; then ok edge-tts "(chỉ dự phòng — video dùng edge bị cờ edge_tts_fallback)"; else miss edge-tts "pip3 install edge-tts (giọng dự phòng miễn phí)"; fi
if python3 -c 'import faster_whisper' 2>/dev/null; then ok whisper "(faster-whisper — mốc phụ đề theo từng từ)"; elif python3 -c 'import mlx_whisper' 2>/dev/null; then ok whisper "(mlx-whisper)"; else opt whisper "pip3 install faster-whisper (mốc phụ đề chính xác hơn; không có thì chia theo ký tự)"; fi
fonts=$(ls "$ASSETS/fonts" 2>/dev/null | grep -Ei '\.(ttf|otf|ttc)$' | tr '\n' ' ')
if [ -n "$fonts" ]; then ok fonts "($ASSETS/fonts: $fonts)"; else miss fonts "bash mkt/bin/video/fetch-assets.sh $ASSETS (Be Vietnam Pro, Noto Sans KR/JP, Inter — OFL)"; fi
for f in "/System/Library/Fonts/Supplemental/Arial Unicode.ttf" /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf /usr/share/fonts/truetype/noto/NotoSans-Bold.ttf; do
  [ -f "$f" ] && { ok font-hệ-thống "($f — dự phòng có dấu tiếng Việt)"; break; }
done
[ -f /System/Library/Fonts/AppleSDGothicNeo.ttc ] && ok font-hàn "(AppleSDGothicNeo.ttc — dự phòng tiếng Hàn)"
if command -v xcrun >/dev/null && xcrun simctl help >/dev/null 2>&1; then
  b=$(xcrun simctl list devices booted 2>/dev/null | grep -c Booted || true); ok "xcrun simctl" "(quay màn hình iOS; simulator đang chạy: $b)"
else opt "xcrun simctl" "cài Xcode để quay màn hình simulator iOS (screenrec.sh)"; fi
if command -v adb >/dev/null; then n=$(adb devices 2>/dev/null | awk 'NR>1 && $2=="device"' | wc -l | tr -d ' '); ok adb "(quay màn hình Android; máy đang nối: $n)"
else opt adb "brew install android-platform-tools (quay màn hình Android)"; fi
if command -v node >/dev/null; then printf 'node: %s\n' "$(node -v)"; else miss node "cần Node ≥ 20 cho lemo-opuscar (phim) và post-for-me-mcp"; fi
# lemo-opuscar: thư viện dựng phim (render, readcheck, mux, sfx). LIB = env hoặc ~/lemo-opuscar.
LIBD="${LIB:-$HOME/lemo-opuscar}"
if [ -f "$LIBD/core/render/video.mjs" ]; then printf 'lemo-opuscar: %s ok\n' "$LIBD"
else printf 'lemo-opuscar: chưa (sh <skill lemo-opuscar>/scripts/setup.sh deps voice; chưa có skill: claude plugin marketplace add lemomo-ai/lemo-opuscar)\n'; fi
if [ -x "$LIBD/.venv/bin/python" ]; then
  m=""; for x in numpy scipy soundfile faster_whisper; do "$LIBD/.venv/bin/python" -c "import $x" 2>/dev/null || m="$m $x"; done
  if [ -z "$m" ]; then printf 'lemo .venv: numpy scipy soundfile faster_whisper ok\n'; else printf 'lemo .venv: thiếu%s (sh <skill lemo-opuscar>/scripts/setup.sh deps voice)\n' "$m"; fi
else printf 'lemo .venv: thiếu numpy scipy soundfile faster_whisper (chưa có %s/.venv — sh <skill lemo-opuscar>/scripts/setup.sh deps voice)\n' "$LIBD"; fi
# Khoá: env hoặc .env ở thư mục hiện tại/cha gần nhất — chỉ in có/chưa.
envfile=""; d="$PWD"; while :; do [ -f "$d/.env" ] && { envfile="$d/.env"; break; }; [ "$d" = / ] && break; d=$(dirname "$d"); done
for k in GEMINI_API_KEY GOOGLE_TTS_API_KEY FPT_TTS_API_KEY ELEVENLABS_API_KEY PEXELS_API_KEY PIXABAY_API_KEY; do
  if [ -n "${!k:-}" ]; then printf 'khoá %s: có (env)\n' "$k"
  elif [ -n "$envfile" ] && grep -Eq "^[[:space:]]*(export[[:space:]]+)?$k=[^[:space:]]" "$envfile"; then printf 'khoá %s: có (.env)\n' "$k"
  else printf 'khoá %s: chưa\n' "$k"; fi
done
# model TTS cố định (không phải khoá; chỉ in có/chưa cho thống nhất). Phim chọn model theo SERIES.json, tts.py --model.
if [ -n "${GEMINI_TTS_MODEL:-}" ] || { [ -n "$envfile" ] && grep -Eq "^[[:space:]]*(export[[:space:]]+)?GEMINI_TTS_MODEL=[^[:space:]]" "$envfile"; }; then
  printf 'GEMINI_TTS_MODEL: có\n'; else printf 'GEMINI_TTS_MODEL: chưa\n'; fi
exit 0
