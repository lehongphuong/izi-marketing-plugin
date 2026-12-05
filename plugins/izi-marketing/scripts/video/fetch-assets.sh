#!/usr/bin/env bash
# fetch-assets.sh — tải font OFL (Be Vietnam Pro, Noto Sans KR/JP, Inter) từ repo google/fonts về <assets>/fonts/ cho phụ đề make-reel.py.
# Dùng:  bash mkt/bin/video/fetch-assets.sh [mkt/assets]
# - Có rồi thì bỏ qua. Ghi <assets>/fonts/LICENSES.md (+ OFL-<họ>.txt). Lỗi mạng chỉ in cảnh báo, luôn exit 0.
# - Noto Sans KR/JP và Inter trong google/fonts là font biến thể ([wght]); make-reel.py tự đặt độ đậm theo tên
#   (vd "NotoSansKR-ExtraBold" → trục wght=800).
set -u
ASSETS="${1:-mkt/assets}"; FONTS="$ASSETS/fonts"; mkdir -p "$FONTS"
RAW="https://raw.githubusercontent.com/google/fonts/main"
# họ | thư mục trong google/fonts | các file
LIST="
Be Vietnam Pro|ofl/bevietnampro|BeVietnamPro-ExtraBold.ttf BeVietnamPro-Bold.ttf
Noto Sans KR|ofl/notosanskr|NotoSansKR[wght].ttf
Noto Sans JP|ofl/notosansjp|NotoSansJP[wght].ttf
Inter|ofl/inter|Inter[opsz,wght].ttf
"
ok=0; skip=0; fail=0
enc() { python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$1"; }
get() {  # get <url> <đích> — tải vào file tạm rồi đổi tên, không để file dở
  local tmp="$2.part"
  if curl -fsSL --retry 2 --connect-timeout 15 --max-time 300 -o "$tmp" "$1" && [ -s "$tmp" ]; then mv "$tmp" "$2"; return 0; fi
  rm -f "$tmp"; return 1
}
while IFS='|' read -r fam dir files; do
  [ -z "$fam" ] && continue
  slug=$(basename "$dir")
  for f in $files; do
    if [ -s "$FONTS/$f" ]; then skip=$((skip+1)); continue; fi
    if get "$RAW/$dir/$(enc "$f")" "$FONTS/$f"; then echo "font: tải $f"; ok=$((ok+1)); else echo "font: CẢNH BÁO không tải được $f (mạng?) — make-reel.py sẽ dùng font hệ thống"; fail=$((fail+1)); fi
  done
  [ -s "$FONTS/OFL-$slug.txt" ] || get "$RAW/$dir/OFL.txt" "$FONTS/OFL-$slug.txt" || true
done <<< "$LIST"

LIC="$FONTS/LICENSES.md"
{
  echo "# Font — giấy phép"
  echo
  echo "Tải bằng \`fetch-assets.sh\` từ https://github.com/google/fonts (nhánh main). Tất cả theo SIL Open Font License 1.1 —"
  echo "dùng thương mại, nhúng vào video/ảnh được; không bán lại riêng file font. Toàn văn giấy phép: \`OFL-<họ>.txt\` cùng thư mục."
  echo
  echo "| file | họ font | nguồn | giấy phép |"
  echo "|---|---|---|---|"
  while IFS='|' read -r fam dir files; do
    [ -z "$fam" ] && continue
    for f in $files; do [ -s "$FONTS/$f" ] && echo "| $f | $fam | https://github.com/google/fonts/tree/main/$dir | SIL OFL 1.1 |"; done
  done <<< "$LIST"
} > "$LIC"
echo "fetch-assets: tải $ok, có sẵn $skip, lỗi $fail → $FONTS (giấy phép: $LIC)"
exit 0
