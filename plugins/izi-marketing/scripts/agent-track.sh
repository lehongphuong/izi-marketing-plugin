#!/usr/bin/env bash
# izi-marketing agent-track — một script cho 3 hook, tách theo hook_event_name:
#   UserPromptSubmit : prompt là lệnh /mkt, /mkt-setup (kể cả dạng <command-name>/izi-marketing:mkt…)
#                      → ghi session_id vào mkt/.pm-sessions (sổ phiên điều phối).
#   SubagentStart    : tạo mkt/.agents/<agent_id> (agent_type, session_id, thời điểm) — chỉ khi đã có mkt/.
#   SubagentStop     : xoá mkt/.agents/<agent_id>.
# keep-going.sh đọc hai sổ này để biết phiên nào là điều phối và còn agent nền hay không.
# Không bao giờ làm hỏng Claude Code: im lặng, luôn exit 0. Tương thích bash 3.2.

IN=$(cat 2>/dev/null) || IN=""
[ -n "$IN" ] || exit 0
re_ev='"hook_event_name"[[:space:]]*:[[:space:]]*"([A-Za-z]+)"'
re_cwd='"cwd"[[:space:]]*:[[:space:]]*"([^"]*)"'
EV=""; [[ $IN =~ $re_ev ]] && EV=${BASH_REMATCH[1]}
JCWD=""; [[ $IN =~ $re_cwd ]] && JCWD=${BASH_REMATCH[1]}
case "$EV" in UserPromptSubmit|SubagentStart|SubagentStop) ;; *) exit 0 ;; esac

ROOT=""
for b in "$CLAUDE_PROJECT_DIR" "$JCWD" "$PWD"; do
  p=$b; i=0
  while [ -n "$p" ] && [ "$i" -lt 8 ]; do
    if [ -d "$p/mkt" ]; then ROOT=$p; break 2; fi
    q=${p%/*}; [ -n "$q" ] || q=/
    [ "$q" = "$p" ] && break
    p=$q; i=$((i+1))
  done
done
FALLBACK=${CLAUDE_PROJECT_DIR:-${JCWD:-$PWD}}
command -v python3 >/dev/null 2>&1 || exit 0
AT_IN="$IN" AT_ROOT="$ROOT" AT_FALLBACK="$FALLBACK" python3 -I -S - <<'PY' 2>/dev/null
import sys, os, re, json, time
MKT_RE = re.compile(r"(^|\s)/(mkt|mkt-setup)(\s|$)")
TAG_RE = re.compile(r"<command-name>\s*/?(izi-marketing:)?(mkt|mkt-setup)\b")
def main():
    try: d = json.loads(os.environ.get("AT_IN") or "{}")
    except Exception: return
    if not isinstance(d, dict): return
    ev = d.get("hook_event_name") or ""
    sid = re.sub(r"\s", "", str(d.get("session_id") or ""))
    aid = d.get("agent_id")
    root = os.environ.get("AT_ROOT") or ""
    if ev == "UserPromptSubmit":
        if aid or not sid: return
        pr = d.get("prompt"); pr = pr if isinstance(pr, str) else ""
        if not (MKT_RE.search(pr) or TAG_RE.search(pr)): return
        base = root or os.environ.get("AT_FALLBACK") or ""
        if not base: return
        mk = os.path.join(base, "mkt")
        try:
            os.makedirs(mk, exist_ok=True)
            p = os.path.join(mk, ".pm-sessions")
            have = set()
            if os.path.isfile(p):
                with open(p, encoding="utf-8", errors="replace") as f: have = set(l.strip() for l in f)
            if sid not in have:
                with open(p, "a", encoding="utf-8") as f: f.write(sid + "\n")
        except Exception: pass
        return
    if not root or not isinstance(aid, str): return
    name = re.sub(r"[^A-Za-z0-9_.-]", "_", aid)[:120].lstrip(".")
    if not name: return
    p = os.path.join(root, "mkt", ".agents", name)
    if ev == "SubagentStart":
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write("agent_type=%s\nsession_id=%s\nstarted=%d\n" % (
                    re.sub(r"\s", " ", str(d.get("agent_type") or "")), sid, int(time.time())))
        except Exception: pass
    elif ev == "SubagentStop":
        try: os.remove(p)
        except Exception: pass
try: main()
except Exception: pass
PY
exit 0
