#!/usr/bin/env bash
# pfm.sh — gọi Post for Me API (https://api.postforme.dev) bằng curl, cho agent publisher/analyst.
# Token: biến môi trường POST_FOR_ME_API_KEY, hoặc dòng POST_FOR_ME_API_KEY=... trong .env ở gốc dự án.
# Dùng:
#   bash mkt/bin/pfm.sh accounts                      # liệt kê tài khoản đã nối (id, platform, username, status)
#   bash mkt/bin/pfm.sh upload <file>                 # upload ảnh/video → in media_url (public) để dùng trong post
#   bash mkt/bin/pfm.sh post <post.json>              # tạo bài: body JSON theo CreateSocialPost (caption, social_accounts, media, scheduled_at, platform_configurations…)
#   bash mkt/bin/pfm.sh get <post_id>                 # trạng thái bài (draft|scheduled|processing|processed)
#   bash mkt/bin/pfm.sh results <post_id>             # kết quả đăng từng nền tảng (id bài gốc, URL, lỗi)
#   bash mkt/bin/pfm.sh list [query]                  # danh sách bài, vd `list status=scheduled`
#   bash mkt/bin/pfm.sh delete <post_id>              # xoá bài nháp/đã lên lịch
# Mọi response in nguyên JSON; lỗi HTTP ≥ 400 → exit 1 kèm body. Không bao giờ in token.
set -u
BASE=${POST_FOR_ME_BASE_URL:-https://api.postforme.dev}
ROOT=${CLAUDE_PROJECT_DIR:-$PWD}
if [ -z "${POST_FOR_ME_API_KEY:-}" ] && [ -f "$ROOT/.env" ]; then
  POST_FOR_ME_API_KEY=$(grep -E '^POST_FOR_ME_API_KEY=' "$ROOT/.env" | tail -1 | cut -d= -f2- | tr -d '"'"'"' \r')
fi
[ -n "${POST_FOR_ME_API_KEY:-}" ] || { echo "PFM: thiếu POST_FOR_ME_API_KEY (đặt trong .env ở gốc dự án hoặc export biến môi trường)" >&2; exit 2; }
H=(-H "Authorization: Bearer $POST_FOR_ME_API_KEY" -H "Content-Type: application/json" -sS)

call() { # method path [data]
  local m=$1 p=$2 d=${3:-} out code
  if [ -n "$d" ]; then out=$(curl "${H[@]}" -X "$m" "$BASE$p" --data "$d" -w '\n%{http_code}')
  else out=$(curl "${H[@]}" -X "$m" "$BASE$p" -w '\n%{http_code}'); fi
  code=${out##*$'\n'}; body=${out%$'\n'*}
  printf '%s\n' "$body"
  [ "$code" -lt 400 ] 2>/dev/null || { echo "PFM: HTTP $code" >&2; exit 1; }
}

cmd=${1:-}; shift || true
case "$cmd" in
  accounts) call GET "/v1/social-accounts?limit=100" ;;
  post) [ -f "${1:-}" ] || { echo "PFM: cần file JSON body" >&2; exit 2; }; call POST "/v1/social-posts" "@$1" ;;
  get) call GET "/v1/social-posts/${1:?post_id}" ;;
  results) call GET "/v1/social-post-results?social_post_id=${1:?post_id}" ;;
  list) call GET "/v1/social-posts?limit=50${1:+&$1}" ;;
  delete) call DELETE "/v1/social-posts/${1:?post_id}" ;;
  upload)
    f=${1:?file}; [ -f "$f" ] || { echo "PFM: không thấy file $f" >&2; exit 2; }
    j=$(call POST "/v1/media/create-upload-url") || exit 1
    up=$(printf '%s' "$j" | python3 -c 'import sys,json;d=json.load(sys.stdin);print(d["upload_url"])')
    mu=$(printf '%s' "$j" | python3 -c 'import sys,json;d=json.load(sys.stdin);print(d["media_url"])')
    ct=$(file -b --mime-type "$f" 2>/dev/null || echo application/octet-stream)
    curl -sS -f -X PUT -H "Content-Type: $ct" --upload-file "$f" "$up" >/dev/null || { echo "PFM: upload thất bại" >&2; exit 1; }
    echo "{\"media_url\":\"$mu\"}" ;;
  *) sed -n '2,12p' "$0"; exit 2 ;;
esac
