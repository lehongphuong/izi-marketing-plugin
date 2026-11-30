#!/usr/bin/env bash
# izi-marketing secret-guard — PreToolUse (Bash/Write/Edit/MultiEdit):
#   chặn ghi token/API key vào file trong mkt/ (token chỉ được nằm ở .env, gitignore) và chặn `git add`/commit .env.
# Chỉ in JSON deny khi chặn, còn lại im lặng, luôn exit 0.
IN=$(cat 2>/dev/null) || IN=""
[ -n "$IN" ] || exit 0
command -v python3 >/dev/null 2>&1 || exit 0
SG_IN="$IN" python3 -I -S - <<'PY' 2>/dev/null
import sys, os, json, re
SECRET = re.compile(r"(POST_FOR_ME_API_KEY|ZALO_(OA_)?ACCESS_TOKEN|META_ACCESS_TOKEN|EAA[A-Za-z0-9]{40,}|sk-[A-Za-z0-9]{20,}|pfm_[A-Za-z0-9]{16,})\s*[=:]\s*['\"]?[A-Za-z0-9_\-]{12,}")
def deny(msg):
    out = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
           "permissionDecisionReason": msg}}
    sys.stdout.write(json.dumps(out, ensure_ascii=False)); sys.stdout.flush()
try: d = json.loads(os.environ.get("SG_IN") or "{}")
except Exception: sys.exit(0)
tool = str(d.get("tool_name") or ""); ti = d.get("tool_input") if isinstance(d.get("tool_input"), dict) else {}
if tool in ("Write", "Edit", "MultiEdit"):
    fp = str(ti.get("file_path") or "")
    body = " ".join(str(ti.get(k) or "") for k in ("content", "new_string"))
    for e in ti.get("edits") or []:
        if isinstance(e, dict): body += " " + str(e.get("new_string") or "")
    if "/mkt/" in fp or fp.startswith("mkt/"):
        if SECRET.search(body):
            deny("Không ghi token/API key vào mkt/. Token để trong .env (đã gitignore); mkt/CHANNELS.md chỉ ghi id tài khoản và tên biến môi trường.")
elif tool == "Bash":
    cmd = str(ti.get("command") or "")
    if re.search(r"git\s+add\b[^|;&]*(^|[\s/])\.env(\.\w+)?(\s|$)", cmd):
        deny("Không `git add` file .env (chứa token). Kiểm .gitignore có dòng .env rồi add file khác.")
    elif re.search(r"(echo|printf|tee)\b.*(POST_FOR_ME_API_KEY|ACCESS_TOKEN)\s*=.*>>?\s*mkt/", cmd):
        deny("Không ghi token vào mkt/. Token để trong .env.")
PY
exit 0
