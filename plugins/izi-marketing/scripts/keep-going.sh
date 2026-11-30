#!/usr/bin/env bash
# izi-marketing keep-going — Stop hook: không cho phiên điều phối /mkt dừng khi chuyến tuần chưa xong.
# Claude Code gọi script này mỗi khi Claude định kết thúc lượt. In {"decision":"block","reason":"…"} = phải làm tiếp.
# Cho dừng khi:
#   - không có mkt/STATE.md;
#   - STATUS: DONE | NEED_HUMAN | PAUSED | WAITING (WAITING = chuyến đã lên lịch hết, chờ tới tick/tuần sau);
#   - MODE: tick (một lượt ngắn cho cron — xong việc đến hạn là dừng);
#   - có mkt/.pm-sessions mà session_id không nằm trong đó (phiên phụ của người dùng);
#   - còn sub agent của phiên này đang chạy (file trong mkt/.agents/ do agent-track.sh ghi, < 3 giờ).
# Còn lại → block. Bộ đếm MKT_MAX_CONTINUES (mặc định 150) chỉ tăng khi thật sự block.
# STATE > 16KB và có state-trim.sh cạnh script → chạy im lặng. Luôn exit 0.

IN=$(cat 2>/dev/null) || IN=""
DIR=$(cd "$(dirname "$0")" 2>/dev/null && pwd)
MAX_CONTINUES=${MKT_MAX_CONTINUES:-150}
case "$MAX_CONTINUES" in ''|*[!0-9]*) MAX_CONTINUES=150 ;; esac

re_cwd='"cwd"[[:space:]]*:[[:space:]]*"([^"]*)"'
JCWD=""; [[ $IN =~ $re_cwd ]] && JCWD=${BASH_REMATCH[1]}

ROOT=""
for b in "$CLAUDE_PROJECT_DIR" "$JCWD" "$PWD"; do
  p=$b; i=0
  while [ -n "$p" ] && [ "$i" -lt 8 ]; do
    if [ -f "$p/mkt/STATE.md" ]; then ROOT=$p; break 2; fi
    q=${p%/*}; [ -n "$q" ] || q=/
    [ "$q" = "$p" ] && break
    p=$q; i=$((i+1))
  done
done
[ -n "$ROOT" ] || exit 0
STATE="$ROOT/mkt/STATE.md"
COUNTER="$ROOT/mkt/.mkt-continues"

trim() {
  [ -f "$DIR/state-trim.sh" ] || return 0
  local sz; sz=$(( $(wc -c < "$STATE" 2>/dev/null) + 0 ))
  [ "$sz" -gt 16384 ] || return 0
  (cd "$ROOT" && bash "$DIR/state-trim.sh") </dev/null >/dev/null 2>&1 || true
}

if grep -qE '^STATUS:[[:space:]]*(DONE|NEED_HUMAN|PAUSED|WAITING)' "$STATE" 2>/dev/null; then
  rm -f "$COUNTER"; trim; exit 0
fi
if grep -qE '^MODE:[[:space:]]*tick' "$STATE" 2>/dev/null; then
  rm -f "$COUNTER"; trim; exit 0
fi

DEC=""
if command -v python3 >/dev/null 2>&1; then
  DEC=$(printf '%s' "$IN" | KG_MKT="$ROOT/mkt" python3 -I -S -c '
import sys, os, json, time
def decide():
    try: d = json.loads(sys.stdin.read())
    except Exception: return "block"
    if not isinstance(d, dict): return "block"
    mk = os.environ.get("KG_MKT") or ""
    if not mk: return "block"
    sid = "".join(str(d.get("session_id") or "").split())
    sp = os.path.join(mk, ".pm-sessions")
    if sid and os.path.isfile(sp):
        try:
            with open(sp, encoding="utf-8", errors="replace") as f: have = set(l.strip() for l in f)
            if sid not in have: return "allow:other-session"
        except Exception: pass
    ad = os.path.join(mk, ".agents")
    try: names = os.listdir(ad)
    except Exception: names = []
    now, live = time.time(), False
    for n in names:
        p = os.path.join(ad, n)
        try:
            if not os.path.isfile(p): continue
            if now - os.path.getmtime(p) > 3 * 3600:
                os.remove(p); continue
            fs = ""
            with open(p, encoding="utf-8", errors="replace") as f:
                for l in f:
                    if l.startswith("session_id="): fs = l.split("=", 1)[1].strip()
            if not fs or not sid or fs == sid: live = True
        except Exception: continue
    return "allow:agents" if live else "block"
try: print(decide())
except Exception: print("block")
' 2>/dev/null)
fi
case "$DEC" in allow*) trim; exit 0 ;; esac

n=0; [ -f "$COUNTER" ] && n=$(cat "$COUNTER" 2>/dev/null)
case "$n" in ''|*[!0-9]*) n=0 ;; esac
n=$((n+1)); echo "$n" > "$COUNTER" 2>/dev/null
trim
if [ "$n" -gt "$MAX_CONTINUES" ]; then
  echo "{\"decision\":\"block\",\"reason\":\"Đã tiếp tục $n lần. Ghi STATUS: NEED_HUMAN vào mkt/STATE.md kèm lý do, in tóm tắt tiến độ, rồi dừng.\"}"
  exit 0
fi
cat <<'EOF'
{"decision":"block","reason":"Chuyến content /mkt chưa xong và không còn agent nền nào chạy. Giao việc kế tiếp theo skill mkt (điểm danh vai rảnh, chỉ đọc phần đầu STATE: `sed -n '1,/^## Nhật ký/p' mkt/STATE.md`). Chuyến đã lên lịch hết và chỉ còn chờ số liệu → ghi STATUS: WAITING rồi dừng. Phải hỏi người dùng → STATUS: NEED_HUMAN kèm Lý do/Cần làm. Người dùng bảo dừng → STATUS: PAUSED."}
EOF
exit 0
