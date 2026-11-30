#!/usr/bin/env bash
# check-tools.sh — kiểm công cụ video cho agent `video`. In từng dòng `TÊN: ok|thiếu — cách cài`. Luôn exit 0.
ok() { printf '%s: ok %s\n' "$1" "$2"; }; miss() { printf '%s: THIẾU — %s\n' "$1" "$2"; }
if command -v ffmpeg >/dev/null; then ok ffmpeg "($(ffmpeg -version 2>/dev/null | head -1 | awk '{print $3}'))"; else miss ffmpeg "brew install ffmpeg (macOS) / apt install ffmpeg; lemo-opuscar cần ffmpeg ≥ 7"; fi
if command -v edge-tts >/dev/null || python3 -c 'import edge_tts' 2>/dev/null; then ok edge-tts ""; else miss edge-tts "pip3 install edge-tts (giọng đọc vi/en miễn phí)"; fi
if command -v node >/dev/null; then ok node "($(node -v))"; else miss node "cần Node ≥ 20 cho lemo-opuscar và post-for-me-mcp"; fi
if [ -d "$HOME/lemo-opuscar" ] || claude plugin list 2>/dev/null | grep -qi lemo-opuscar; then ok lemo-opuscar "(phim đinh: /lemo-opuscar:lemo-opuscar)"; else miss lemo-opuscar "claude plugin marketplace add lemomo-ai/lemo-opuscar && claude plugin install lemo-opuscar@lemolab"; fi
for f in "/System/Library/Fonts/Supplemental/Arial Unicode.ttf" /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf /usr/share/fonts/truetype/noto/NotoSans-Bold.ttf; do
  [ -f "$f" ] && { ok font "($f)"; break; }
done
exit 0
