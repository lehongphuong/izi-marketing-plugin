#!/usr/bin/env bash
# voice-test.sh — nghe thử giọng để chọn giọng thương hiệu: đọc 3 câu mẫu bằng MỌI engine đang có khoá (+ edge), mỗi engine 2 giọng.
# Dùng:  bash mkt/bin/video/voice-test.sh <vi|ko|en|ja|hi> <outdir>
# → <outdir>/<engine>-<giọng>.wav + <outdir>/index.html (bảng nghe thử: engine, giọng, thời lượng, lỗi nếu có). Luôn exit 0 nếu tạo được index.html.
# Giọng thử = 2 giọng đầu trong bảng VOICES của tts.py (sửa ở đó để thử giọng khác).
set -u
LANG_="${1:-}"; OUT="${2:-}"
[ -n "$LANG_" ] && [ -n "$OUT" ] || { sed -n '2,4p' "$0" >&2; exit 2; }
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$OUT"
case "$LANG_" in
  vi) S="Sáng nay mình tới quán sớm mười phút mà vẫn bị ghi trễ, bực ghê. Cuối tháng tính lương lại phải ngồi cộng tay từng ca. Giờ thì bấm một cái là xong, khỏe re." ;;
  ko) S="시험 2주 남았는데 단어가 하나도 안 외워져요. 하루에 딱 5분만 투자해 보세요. 생각보다 훨씬 쉽게 외워질 거예요." ;;
  ja) S="試験まであと二週間なのに、単語が全然覚えられない。一日たった五分だけ、これをやってみて。思ったよりずっと簡単に覚えられるよ。" ;;
  hi) S="परीक्षा में बस दो हफ्ते बचे हैं और शब्द याद ही नहीं हो रहे। रोज़ सिर्फ पाँच मिनट यह करके देखो। सच में आसान लगेगा।" ;;
  *)  S="I showed up ten minutes early and still got marked late. Then I had to add up every shift by hand. Now it's one tap and done." ;;
esac
STYLE="${VOICE_TEST_STYLE:-natural, warm, like talking to a friend}"
ROWS="$OUT/.rows.tsv"; : > "$ROWS"
python3 "$HERE/tts.py" --list --lang "$LANG_" > "$OUT/.engines.json" || { echo "voice-test: tts.py --list lỗi" >&2; exit 1; }
python3 - "$OUT/.engines.json" > "$OUT/.plan.tsv" <<'EOF'
import json, sys
j = json.load(open(sys.argv[1]))
for e, info in j.items():
    for v in (info["voices"][:2] if info["available"] else [""]):
        print(f"{e}\t{v}\t{'1' if info['available'] else '0'}\t{info['reason']}")
EOF
while IFS=$'\t' read -r eng voice avail reason; do
  if [ "$avail" != 1 ]; then printf '%s\t-\t-\t-\tbỏ qua: %s\n' "$eng" "$reason" >> "$ROWS"; continue; fi
  safe=$(printf '%s' "$voice" | tr -c 'A-Za-z0-9_.-' '_'); f="$eng-$safe.wav"
  echo "voice-test: $eng / $voice …" >&2
  res=$(python3 "$HERE/tts.py" --engine "$eng" --voice "$voice" --lang "$LANG_" --style "$STYLE" --text "$S" --out "$OUT/$f" 2>/dev/null)
  dur=$(printf '%s' "$res" | python3 -c 'import json,sys
try: j=json.loads(sys.stdin.read()); print(j.get("duration","") if "error" not in j else "")
except Exception: print("")')
  if [ -n "$dur" ] && [ -s "$OUT/$f" ]; then printf '%s\t%s\t%s\t%s\tok\n' "$eng" "$voice" "$f" "$dur" >> "$ROWS"
  else err=$(printf '%s' "$res" | python3 -c 'import json,sys
try: j=json.loads(sys.stdin.read()); print((j.get("error","")+" "+" ".join(j.get("errors",{}).values()))[:200])
except Exception: print("lỗi")'); rm -f "$OUT/$f"; printf '%s\t%s\t-\t-\tlỗi: %s\n' "$eng" "$voice" "$err" >> "$ROWS"; fi
done < "$OUT/.plan.tsv"
python3 - "$ROWS" "$OUT/index.html" "$LANG_" "$S" <<'EOF'
import html, sys, datetime
rows = [l.rstrip("\n").split("\t") for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
tr = []
for eng, voice, f, dur, st in rows:
    audio = f'<audio controls preload="none" src="{html.escape(f)}"></audio>' if f != "-" else ""
    tr.append(f"<tr><td>{html.escape(eng)}</td><td>{html.escape(voice)}</td><td>{html.escape(dur)}</td><td>{audio}</td><td>{html.escape(st)}</td></tr>")
page = f"""<!doctype html><meta charset="utf-8"><title>Nghe thử giọng ({sys.argv[3]})</title>
<style>body{{font:15px system-ui,sans-serif;margin:24px;max-width:1000px}}td,th{{border-bottom:1px solid #ddd;padding:6px 10px;text-align:left}}
table{{border-collapse:collapse}}.s{{background:#f5f5f5;padding:10px;border-radius:6px}}</style>
<h1>Nghe thử giọng — {html.escape(sys.argv[3])}</h1>
<p class="s">Câu mẫu: {html.escape(sys.argv[4])}</p>
<p>Chọn 1 giọng làm giọng thương hiệu (ghi engine + giọng vào STRATEGY). edge-tts là dự phòng — video dùng edge bị đánh cờ <code>edge_tts_fallback</code>.</p>
<table><tr><th>engine</th><th>giọng</th><th>giây</th><th>nghe</th><th>trạng thái</th></tr>
{''.join(tr)}</table><p><small>Tạo {datetime.datetime.now():%Y-%m-%d %H:%M} bằng voice-test.sh</small></p>"""
open(sys.argv[2], "w", encoding="utf-8").write(page)
EOF
rm -f "$OUT/.engines.json" "$OUT/.plan.tsv"
ok=$(grep -c $'\tok$' "$ROWS" || true); rm -f "$ROWS"
echo "voice-test: $ok file nghe thử → $OUT/index.html"
exit 0
