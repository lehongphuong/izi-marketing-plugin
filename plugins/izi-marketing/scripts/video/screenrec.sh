#!/usr/bin/env bash
# screenrec.sh — quay màn hình app thật trên simulator iOS / máy Android (emulator hoặc thật) để làm cảnh "khoảnh khắc ăn tiền".
# Dùng:
#   bash mkt/bin/video/screenrec.sh start ios|android <out.mp4>   # chạy nền, ghi pid vào <out>.pid — thao tác app (mobile-mcp) trong lúc quay
#   bash mkt/bin/video/screenrec.sh stop <out.mp4>                # dừng gọn (SIGINT), kéo file về (android), chuyển 30fps → <out.mp4>
#   bash mkt/bin/video/screenrec.sh frame <out.mp4> <giây> <out.png>
# iOS: xcrun simctl io <thiết bị> recordVideo --codec=h264 --force (thiết bị = env SIM_DEVICE, mặc định booted).
# Android: adb shell screenrecord --bit-rate 8000000 (≤180s/lần; chọn máy bằng env ANDROID_SERIAL).
# Sau khi dừng: H.264 yuv420p 30fps, giữ nguyên tỉ lệ (chỉ làm chẵn kích thước), bỏ âm thanh. stop in một dòng JSON.
# Exit: 0 ok · 1 lỗi · 2 sai tham số · 3 thiếu công cụ/thiết bị.
set -u
die() { echo "screenrec: $2" >&2; exit "$1"; }
usage() { sed -n '2,6p' "$0" >&2; exit 2; }
[ $# -ge 2 ] || usage
cmd="$1"

finish() {  # finish <raw> <out> — chuyển 30fps, giữ tỉ lệ
  local raw="$1" out="$2"
  [ -s "$raw" ] || die 1 "không có file quay ($raw)"
  ffmpeg -y -hide_banner -loglevel error -i "$raw" -vf "fps=30,scale=trunc(iw/2)*2:trunc(ih/2)*2,setsar=1" -an \
    -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -movflags +faststart "$out" || die 1 "ffmpeg không chuyển được $raw"
  rm -f "$raw"
  ffprobe -v error -select_streams v:0 -show_entries stream=width,height:format=duration -of json "$out" | python3 -c '
import json,sys; j=json.load(sys.stdin); s=j["streams"][0]
print(json.dumps({"out":sys.argv[1],"w":s["width"],"h":s["height"],"duration":round(float(j["format"]["duration"]),2)}))' "$out"
}

case "$cmd" in
  start)
    [ $# -eq 3 ] || usage
    plat="$2"; out="$3"; pidf="$out.pid"; raw="$out.raw.mp4"
    mkdir -p "$(dirname "$out")"
    [ -f "$pidf" ] && kill -0 "$(sed -n 1p "$pidf")" 2>/dev/null && die 1 "đang quay rồi ($pidf) — chạy stop trước"
    rm -f "$raw"
    case "$plat" in
      ios)
        command -v xcrun >/dev/null || die 3 "thiếu xcrun (cần Xcode)"
        dev="${SIM_DEVICE:-booted}"
        if [ "$dev" = booted ]; then xcrun simctl list devices booted 2>/dev/null | grep -q Booted || die 3 "chưa có simulator nào đang chạy (xcrun simctl boot <udid>)"; fi
        set -m  # tiến trình nền không bị bỏ qua SIGINT (để stop dừng gọn, file không hỏng)
        nohup xcrun simctl io "$dev" recordVideo --codec=h264 --force "$raw" >"$out.log" 2>&1 &
        pid=$!; printf '%s\nios\n%s\n' "$pid" "$raw" > "$pidf" ;;
      android)
        command -v adb >/dev/null || die 3 "thiếu adb (Android platform-tools)"
        adb get-state >/dev/null 2>&1 || die 3 "không thấy máy Android (adb devices; nhiều máy thì đặt ANDROID_SERIAL)"
        remote="/sdcard/izi-rec-$$.mp4"
        set -m
        nohup adb shell screenrecord --bit-rate 8000000 --time-limit 180 "$remote" >"$out.log" 2>&1 &
        pid=$!; printf '%s\nandroid\n%s\n%s\n' "$pid" "$raw" "$remote" > "$pidf" ;;
      *) usage ;;
    esac
    sleep 1
    kill -0 "$pid" 2>/dev/null || { cat "$out.log" >&2; rm -f "$pidf"; die 1 "không bắt đầu quay được"; }
    echo "screenrec: đang quay $plat → $out (pid $pid). Dừng: bash $0 stop $out" ;;
  stop)
    out="$2"; pidf="$out.pid"
    [ -f "$pidf" ] || die 2 "không thấy $pidf (chưa start?)"
    pid=$(sed -n 1p "$pidf"); plat=$(sed -n 2p "$pidf"); raw=$(sed -n 3p "$pidf"); remote=$(sed -n 4p "$pidf")
    if [ "$plat" = android ]; then
      adb shell pkill -INT screenrecord >/dev/null 2>&1 || adb shell killall -INT screenrecord >/dev/null 2>&1 || true
    else
      kill -INT "$pid" 2>/dev/null || true
    fi
    for _ in $(seq 1 40); do kill -0 "$pid" 2>/dev/null || break; sleep 0.25; done
    kill -0 "$pid" 2>/dev/null && { kill -TERM "$pid" 2>/dev/null; sleep 1; }
    if [ "$plat" = android ]; then
      sleep 1  # đợi máy ghi xong moov atom
      adb pull "$remote" "$raw" >/dev/null 2>&1 || die 1 "adb pull $remote lỗi"
      adb shell rm -f "$remote" >/dev/null 2>&1 || true
    fi
    rm -f "$pidf" "$out.log"
    finish "$raw" "$out" ;;
  frame)
    [ $# -eq 4 ] || usage
    [ -s "$2" ] || die 2 "không thấy $2"
    ffmpeg -y -hide_banner -loglevel error -ss "$3" -i "$2" -frames:v 1 "$4" || die 1 "không trích được khung ở $3s"
    [ -s "$4" ] || die 1 "không trích được khung ở $3s (quá thời lượng?)"
    echo "$4" ;;
  *) usage ;;
esac
