#!/usr/bin/env bash
# tests/run.sh — kiểm engine video (make-reel, tts, broll, screenrec, voice-test, check-tools, fetch-assets) KHÔNG cần mạng, KHÔNG cần khoá.
# Dùng: bash plugins/izi-marketing/scripts/video/tests/run.sh   → in PASS/FAIL từng mục, cuối cùng `PASS n/n`; có FAIL → exit 1.
# - Nguồn giả bằng ffmpeg (testsrc/sine), API giả lập bằng tests/mock_api.py trên 127.0.0.1 (khoá giả test-*-key).
# - Mọi file tạo ra nằm trong thư mục tạm, tự xoá khi xong (đặt KEEP=1 để giữ lại xem).
# - Mục cần mạng thật (edge-tts) chỉ chạy khi có mạng, không thì SKIP (không tính vào n).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; V="$(dirname "$HERE")"
T="$(mktemp -d "${TMPDIR:-/tmp}/izi-reel-test.XXXXXX")"
MOCK_PID=""
cleanup() { [ -n "$MOCK_PID" ] && { kill "$MOCK_PID" 2>/dev/null; wait "$MOCK_PID" 2>/dev/null; }; if [ "${KEEP:-}" = 1 ]; then echo "giữ thư mục test: $T"; else rm -rf "$T"; fi; }
trap cleanup EXIT
# Cách ly: không khoá thật, cache riêng, chạy trong thư mục tạm (không đọc .env của dự án), edge tắt trừ mục mạng.
for k in GEMINI_API_KEY GOOGLE_TTS_API_KEY FPT_TTS_API_KEY ELEVENLABS_API_KEY PEXELS_API_KEY PIXABAY_API_KEY GEMINI_TTS_MODEL GEMINI_TTS_DAILY_LIMIT \
         ELEVENLABS_MODEL ELEVENLABS_VOICE_ID IZI_GEMINI_BASE IZI_CHIRP_BASE IZI_FPT_BASE IZI_ELEVEN_BASE IZI_PEXELS_BASE IZI_PIXABAY_BASE IZI_FONTS_DIR; do unset "$k"; done
export IZI_CACHE_DIR="$T/cache" IZI_TTS_DISABLE=edge PYTHONPYCACHEPREFIX="$T/pycache"   # không để __pycache__ trong thư mục script
cd "$T" || exit 1
pass=0; fail=0; skip=0; n=0
ok()   { pass=$((pass+1)); n=$((n+1)); echo "PASS $n. $1"; }
bad()  { fail=$((fail+1)); n=$((n+1)); echo "FAIL $n. $1"; [ -f "$T/last.log" ] && sed 's/^/     | /' "$T/last.log" | tail -8; }
skp()  { skip=$((skip+1)); echo "SKIP    $1"; }
t()    { local name="$1"; shift; if "$@" >"$T/last.log" 2>&1; then ok "$name"; else bad "$name"; fi; }   # t <tên> <lệnh…>
py()   { python3 -c "$1" "${@:2}"; }                                                                     # py '<assert…>' args
probe(){ ffprobe -v error -show_entries "stream=codec_type,codec_name,width,height,pix_fmt,sample_rate:format=duration" -of json "$1"; }

echo "== chuẩn bị nguồn giả trong $T"
ffmpeg -hide_banner -loglevel error -y -f lavfi -i testsrc2=size=1080x1920:rate=30 -t 5 -pix_fmt yuv420p portrait.mp4
ffmpeg -hide_banner -loglevel error -y -f lavfi -i testsrc=size=1920x1080:rate=25 -f lavfi -i sine=f=440 -t 4 -pix_fmt yuv420p -shortest landscape.mp4
ffmpeg -hide_banner -loglevel error -y -f lavfi -i "testsrc2=size=1170x2532" -frames:v 1 screen.png
ffmpeg -hide_banner -loglevel error -y -f lavfi -i "sine=f=220:d=40" -f lavfi -i "sine=f=330:d=40" -filter_complex amerge -ac 2 -b:a 128k music.mp3
ffmpeg -hide_banner -loglevel error -y -f lavfi -i "sine=f=300:d=1.2" -ac 1 -b:a 64k voice.mp3
[ -s portrait.mp4 ] && [ -s landscape.mp4 ] && [ -s screen.png ] && [ -s music.mp3 ] || { echo "không tạo được nguồn giả (ffmpeg?)"; exit 1; }

cat > reel.json <<'EOF'
{"lang": "vi", "size": [1080, 1920], "fps": 30,
 "voice": {"engine": "auto", "voice": "", "style": "tự nhiên", "rate": 1.0},
 "music": {"file": "music.mp3", "volume_db": -20, "duck": true},
 "captions": {"mode": "words", "max_words": 3, "pos": "center", "font": "BeVietnamPro-ExtraBold", "size": 84, "color": "#FFFFFF", "highlight": "#FFD400", "stroke": 8},
 "max_shot": 2.0,
 "scenes": [
  {"src": "portrait.mp4", "in": 0.5, "out": 4.5, "say": "Bảy giờ năm chín, chạy vào quán, thở không ra hơi.", "text": "Tới sớm vẫn bị ghi trễ?", "fit": "cover", "zoom": "in", "speed": 1.0},
  {"src": "screen.png", "say": "Cuối tháng lương tự ra, khỏi ngồi cộng tay.", "zoom": "out"},
  {"card": {"bg": "#111111", "text": "Bạn bị trừ lương oan bao giờ chưa?"}, "dur": 1.6},
  {"src": "landscape.mp4", "say": "Bấm một cái, xong. Khỏe re.", "fit": "blur"}
 ],
 "hooks": [{"text": "Chủ quán ơi, coi cái này", "say": "Chủ quán ơi, coi cái này."}]}
EOF
# Thời lượng mong đợi, tính độc lập theo SPEC: max(lời 14 ký tự/s + 0,15, dur, 0,8) mỗi cảnh.
EXP=$(py 'import json,sys
r=json.load(open(sys.argv[1])); print(round(sum(max(len(s.get("say",""))/14.0+0.15 if s.get("say") else 0, float(s.get("dur") or 0), 0.8) for s in r["scenes"]),3))' reel.json)
echo "   thời lượng mong đợi ≈ ${EXP}s"

echo "== cú pháp"
t "py_compile mọi .py" python3 -m py_compile "$V"/*.py "$HERE"/*.py
t "bash -n mọi .sh" bash -c 'for f in "$0"/*.sh "$1"/*.sh; do bash -n "$f" || exit 1; done' "$V" "$HERE"

echo "== make-reel --dry-run"
python3 "$V/make-reel.py" reel.json dry/out.mp4 --dry-run --hook-variants >dry.txt 2>"$T/last.log"; rc=$?
if [ $rc -eq 0 ] && grep -q "KẾ HOẠCH" dry.txt && [ ! -e dry/out.mp4 ] && [ ! -e dry/render.json ]; then ok "--dry-run in kế hoạch, không tạo mp4"; else cp dry.txt "$T/last.log" 2>/dev/null; bad "--dry-run (rc=$rc)"; fi
t "--dry-run có flags + duration_est hợp lý" py 'import json,sys
j=json.loads(open("dry.txt").read().strip().splitlines()[-1]); assert j["dry_run"] and abs(j["duration_est"]-float(sys.argv[1]))<0.3, j
assert j["max_shot_len"]<=2.05 and "no_music" not in j["flags"], j' "$EXP"

echo "== giọng theo cảnh/vai (chuyện 2 nhân vật) — --dry-run, không mạng"
cat > reel-2vai.json <<'EOF2'
{"lang": "vi", "voice": {"engine": "auto", "style": "tự nhiên"},
 "scenes": [
  {"src": "screen.png", "say": "Sao hôm qua em về sớm vậy?", "text": "Chị chủ quán", "voice": {"role": "chi"}},
  {"card": {"text": "Em chấm công rồi"}, "say": "Em chấm công rồi mà chị.", "voice": {"role": "em", "rate": 1.05}},
  {"card": {"text": "Ai đúng?"}, "say": "Vậy ai đúng đây?", "voice": {"role": "chi"}}],
 "hooks": [{"text": "Chị ơi nghe em nói", "say": "Chị ơi, nghe em nói đã."}]}
EOF2
py 'import json; r=json.load(open("reel-2vai.json")); r.pop("hooks")
r["voices"]={"chi": {"gemini": "Kore", "chirp": "vi-VN-Chirp3-HD-Leda", "style": "hơi gắt"}, "em": {"gemini": "Charon"}}
json.dump(r,open("reel-2vai-map.json","w"),ensure_ascii=False)'
sv='import json,sys; j=json.loads(open(sys.argv[1]).read().strip().splitlines()[-1]); want=json.loads(sys.argv[2])
assert j["engine"]==want.pop("engine") and j["roles"]==want and len(set(j["roles"].values()))==len(want), j
assert [x["voice"] for x in j["scene_voices"]]==[want["chi"], want["em"], want["chi"]], j["scene_voices"]'
GEMINI_API_KEY=test-gemini-key python3 "$V/make-reel.py" reel-2vai.json d2/out.mp4 --dry-run >d2a.txt 2>"$T/last.log"
t "--dry-run 2 vai không map: gemini → chi=Aoede (mặc định), em=Puck (xen kẽ nam), in giọng từng cảnh" bash -c 'python3 -c "$0" d2a.txt "{\"engine\":\"gemini\",\"chi\":\"Aoede\",\"em\":\"Puck\"}" && grep -q "giọng \[em\]: gemini/Puck .*rate 1.05" d2a.txt' "$sv"
GEMINI_API_KEY=test-gemini-key python3 "$V/make-reel.py" reel-2vai-map.json d2/out.mp4 --dry-run >d2b.txt 2>"$T/last.log"
t "--dry-run 2 vai có reel.voices: gemini → Kore/Charon, style của vai" bash -c 'python3 -c "$0" d2b.txt "{\"engine\":\"gemini\",\"chi\":\"Kore\",\"em\":\"Charon\"}" && grep -q "giọng \[chi\]: gemini/Kore · style «hơi gắt»" d2b.txt' "$sv"
IZI_TTS_DISABLE=edge,gemini FPT_TTS_API_KEY=test-fpt-key python3 "$V/make-reel.py" reel-2vai-map.json d2/out.mp4 --dry-run >d2c.txt 2>"$T/last.log"
t "--dry-run lùi sang fpt, map thiếu fpt → giọng mặc định xen kẽ nữ/nam (banmai/leminh)" python3 -c "$sv" d2c.txt '{"engine":"fpt","chi":"banmai","em":"leminh"}'
python3 "$V/make-reel.py" reel.json d0/out.mp4 --dry-run >d0.txt 2>"$T/last.log"
t "tương thích ngược --dry-run: reel không voice theo cảnh → một vai narrator" py 'import json; j=json.loads(open("d0.txt").read().strip().splitlines()[-1])
assert list(j["roles"])==["narrator"] and {x["role"] for x in j["scene_voices"]}=={"narrator"} and len(j["scene_voices"])==3, j'
py 'import json; r=json.load(open("reel.json")); r["scenes"][1]["voice"]=["sai"]; json.dump(r,open("reel-badvoice.json","w"),ensure_ascii=False)'
python3 "$V/make-reel.py" reel-badvoice.json bv/out.mp4 --dry-run >"$T/last.log" 2>&1; rc=$?
[ $rc -eq 2 ] && grep -q "cảnh 2: 'voice'" "$T/last.log" && ok "scene.voice sai kiểu → exit 2" || bad "scene.voice sai kiểu → exit 2 (rc=$rc)"

echo "== make-reel --no-tts --hook-variants (4 cảnh + nhạc)"
t0=$(date +%s)
t "make-reel chạy xong (exit 0)" python3 "$V/make-reel.py" reel.json o/out.mp4 --no-tts --hook-variants
echo "   ($(( $(date +%s) - t0 ))s)"
probe o/out.mp4 > o.json 2>/dev/null || echo '{}' > o.json
t "1080×1920 H.264 yuv420p" py 'import json; j=json.load(open("o.json")); v=[s for s in j["streams"] if s["codec_type"]=="video"][0]
assert (v["width"],v["height"],v["codec_name"],v["pix_fmt"])==(1080,1920,"h264","yuv420p"), v'
t "có audio AAC 48kHz" py 'import json; j=json.load(open("o.json")); a=[s for s in j["streams"] if s["codec_type"]=="audio"][0]
assert a["codec_name"]=="aac" and a["sample_rate"]=="48000", a'
t "thời lượng đúng ±0,3s" py 'import json,sys; j=json.load(open("o.json")); d=float(j["format"]["duration"]); assert abs(d-float(sys.argv[1]))<=0.3, (d, sys.argv[1])' "$EXP"
t "contact.png tồn tại, rộng 1620" py 'from PIL import Image; im=Image.open("o/contact.png"); assert im.width==1620, im.size'
t "render.json: max_shot_len ≤ 2.05, cảnh dài tự tách cú" py 'import json; r=json.load(open("o/render.json"))
assert r["max_shot_len"]<=2.05, r["max_shot_len"]; assert [s["src_type"] for s in r["scenes"]]==["video","image","card","video"], r["scenes"]
assert r["scenes"][0]["shots"]>=2 and r["scenes"][1]["shots"]>=2, r["scenes"]'
t "render.json đủ trường SPEC" py 'import json; r=json.load(open("o/render.json"))
for k in ("duration","scenes","max_shot_len","static_ratio","card_ratio","tts","music","captions_mode","flags"): assert k in r, k
assert set(r["tts"])>={"engine","voices","fallback"} and r["music"]["file"]=="music.mp3" and r["captions_mode"]=="words"
assert set(r["flags"])<= {"edge_tts_fallback","no_music","static_ratio>0.3","card_ratio>0.25","shot>2.5s","no_real_footage","over_45s"}'
t "có nhạc → không cờ no_music" py 'import json; r=json.load(open("o/render.json")); assert "no_music" not in r["flags"], r["flags"]'
t "frame 0 có hook (hook_frame0)" py 'import json; r=json.load(open("o/render.json")); assert r["hook_frame0"] is True'
t "out.srt + out.txt có lời" py 'import io; s=io.open("o/out.srt",encoding="utf-8").read(); x=io.open("o/out.txt",encoding="utf-8").read()
assert "00:00:00,000 -->" in s and "Bảy giờ" in s and "Cuối tháng" in x'
t "--hook-variants sinh out-h2.mp4 hợp lệ" py 'import json,subprocess
j=json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","stream=width,height,codec_type","-of","json","o/out-h2.mp4"],capture_output=True,text=True).stdout)
assert {s["codec_type"] for s in j["streams"]}=={"video","audio"} and j["streams"][0]["width"]==1080
r=json.load(open("o/render.json")); assert r["variants"][0]["file"]=="out-h2.mp4" and "error" not in r["variants"][0]'
t "ảnh tĩnh có chuyển động (khung đầu ≠ khung cuối cú 1 cảnh ảnh)" py 'import json,subprocess
from PIL import Image, ImageChops
r=json.load(open("o/render.json")); s0=r["scenes"][0]["dur"]; d=r["scenes"][1]["dur"]/r["scenes"][1]["shots"]
for i,t in enumerate((s0+0.05, s0+d-0.1)):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",str(t),"-i","o/out.mp4","-frames:v","1",f"m{i}.png"],check=True)
a=Image.open("m0.png").convert("L").crop((0,1500,1080,1900)); b=Image.open("m1.png").convert("L").crop((0,1500,1080,1900))
assert ImageChops.difference(a,b).getbbox() is not None'

echo "== chữ text to/giữa khung, biến thể hook có hình riêng, xuống dòng cân (0.4.2)"
t "tương thích ngược: reel cũ → text_style title/top, hook_frame0_big=false, biến thể dùng hình cảnh 1" py 'import json; r=json.load(open("o/render.json"))
assert r["hook_frame0_big"] is False and r["scenes"][0]["text_style"]=="title" and r["scenes"][0]["text_pos"]=="top", r["scenes"][0]
assert r["scenes"][1]["text_style"] is None and r["variants"][0]["src"]=="portrait.mp4" and r["variants"][0]["text_style"]=="title", r["variants"]'
ffmpeg -hide_banner -loglevel error -y -f lavfi -i "color=c=0x224466:size=1080x1920" -frames:v 1 solid.png
ffmpeg -hide_banner -loglevel error -y -f lavfi -i "color=c=0x664422:size=1080x1920" -frames:v 1 solid2.png
cat > reel-big.json <<'EOF3'
{"lang": "vi", "captions": {"hook_style": "big", "size": 84},
 "scenes": [
  {"src": "solid.png", "say": "Tới sớm mà vẫn bị ghi trễ?", "text": "Tới sớm 7 phút vẫn bị ghi trễ?"},
  {"src": "solid.png", "say": "Đáp án là gì?", "text": "3", "text_style": "big", "text_size": 360},
  {"card": {"text": "Câu này chọn A hay B? Bình luận đáp án của bạn nhé"}, "dur": 1.2, "text": "Tiêu đề", "text_pos": "bottom"}],
 "hooks": [{"text": "Chủ quán ơi, coi cái này", "say": "Chủ quán ơi, coi cái này.", "src": "solid2.png", "zoom": "in", "text_pos": "bottom"},
           {"text": "Chỉ đổi chữ", "text_style": "title"}]}
EOF3
python3 "$V/make-reel.py" reel-big.json bigd/out.mp4 --dry-run --hook-variants >bigd.txt 2>"$T/last.log"
t "--dry-run: text_style/text_pos từng cảnh, hook_style áp cảnh 1, biến thể có src riêng" py 'import json; j=json.loads(open("bigd.txt").read().strip().splitlines()[-1])
assert [(s["text_style"],s["text_pos"]) for s in j["scenes"]]==[("big","center"),("big","center"),("title","bottom")], j["scenes"]
assert j["hook_frame0_big"] is True, j
h=j["hook_variants"]; assert h[0]["src"]=="solid2.png" and (h[0]["text_style"],h[0]["text_pos"])==("big","bottom"), h
assert h[1]["src"]=="solid.png" and h[1]["text_style"]=="title", h
assert "[big · center · 134px]" in open("bigd.txt").read() and "[big · center · 360px]" in open("bigd.txt").read()'
t "render big + --hook-variants: exit 0, render.json hook_frame0_big, variants có src/frame0_big" bash -c 'python3 "$0/make-reel.py" reel-big.json big/out.mp4 --no-tts --hook-variants >/dev/null && python3 -c "
import json; r=json.load(open(\"big/render.json\")); v=r[\"variants\"]
assert r[\"hook_frame0_big\"] is True and [s[\"text_style\"] for s in r[\"scenes\"]]==[\"big\",\"big\",\"title\"], r[\"scenes\"]
assert v[0][\"src\"]==\"solid2.png\" and v[0][\"frame0_big\"] is True and v[1][\"frame0_big\"] is False and all(\"error\" not in x for x in v), v"' "$V"
t "frame 0: chữ big nằm giữa khung (vùng 30–56% có chữ trắng, mép trên 5–25% không), không tràn ngang" py 'import subprocess
from PIL import Image
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","big/out.mp4","-frames:v","1","bf0.png"],check=True)
im=Image.open("bf0.png").convert("RGB"); W,H=im.size; px=im.load()
def white(y0,y1,x0=0,x1=None):
    x1=x1 or W; return sum(1 for y in range(int(y0*H),int(y1*H),3) for x in range(x0,x1,3) if min(px[x,y])>235)
c=white(0.30,0.56); top=white(0.05,0.25); edge=white(0,1,0,int(W*0.04))+white(0,1,int(W*0.96),W)
assert c>2500 and top<50 and edge==0, (c,top,edge)'
t "biến thể hook có hình riêng: frame 0 out-h2 khác màu nền out.mp4; h3 cùng hình cảnh 1" py 'import subprocess
from PIL import Image
for f in ("big/out.mp4","big/out-h2.mp4","big/out-h3.mp4"):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f,"-frames:v","1",f.replace("/","_")+".png"],check=True)
p=lambda f: Image.open(f).convert("RGB").getpixel((40,1880))
a,b,c=p("big_out.mp4.png"),p("big_out-h2.mp4.png"),p("big_out-h3.mp4.png")
assert abs(a[0]-b[0])>40 and abs(a[0]-c[0])<12, (a,b,c)'
t "xuống dòng cân: không treo từ 1 ký tự cuối dòng, dòng dài gần bằng nhau (card + big)" python3 -c '
import importlib.util as u,sys; s=u.spec_from_file_location("mr",sys.argv[1]); m=u.module_from_spec(s); s.loader.exec_module(m)
from PIL import ImageFont
f=m.pick_font("", "vi", ["Câu này chọn A hay B"], ".").get(96)
for txt,mw in (("Câu này chọn A hay B? Bình luận đáp án của bạn nhé",700),("Tới sớm mà vẫn bị ghi trễ chọn A",620),("Đáp án đúng là A",520)):
    toks,sep=m.tokens_of(txt,"vi"); L=m.wrap_balanced(toks,sep,f,mw); G=m.wrap_tokens(toks,sep,f,mw)
    assert sum(L,[])==toks and len(L)==len(G), (L,G)
    assert not any(m._short_word(l[-1]) for l in L[:-1]) and not any(len(l)==1 and m._short_word(l[0]) for l in L), L
    w=[f.getlength(sep.join(l)) for l in L]; assert max(w)<=mw and (len(w)<2 or min(w)/max(w)>0.45), (L,w)
' "$V/make-reel.py"
py 'import json; r=json.load(open("reel-big.json")); r["scenes"][1]["text_style"]="huge"; json.dump(r,open("reel-badstyle.json","w"),ensure_ascii=False)'
python3 "$V/make-reel.py" reel-badstyle.json bs/out.mp4 --dry-run >"$T/last.log" 2>&1; rc=$?
[ $rc -eq 2 ] && grep -q "cảnh 2: text_style" "$T/last.log" && ok "text_style sai → exit 2" || bad "text_style sai → exit 2 (rc=$rc)"
py 'import json; r=json.load(open("reel-big.json")); r["hooks"][0]["src"]="khong-co.png"; json.dump(r,open("reel-badhook.json","w"),ensure_ascii=False)'
python3 "$V/make-reel.py" reel-badhook.json bh/out.mp4 --dry-run --hook-variants >"$T/last.log" 2>&1; rc=$?
[ $rc -eq 2 ] && grep -q "hooks\[0\]: không thấy file nguồn" "$T/last.log" && ok "hooks[i].src thiếu file → exit 2 trước khi render" || bad "hooks[i].src thiếu → exit 2 (rc=$rc)"

echo "== bỏ nhạc / chỉ ảnh / lỗi đầu vào"
py 'import json; r=json.load(open("reel.json")); r.pop("music"); r.pop("hooks"); json.dump(r,open("reel-nomusic.json","w"),ensure_ascii=False)'
t "không nhạc → cờ no_music" bash -c 'python3 "$0/make-reel.py" reel-nomusic.json nm/out.mp4 --no-tts >/dev/null && python3 -c "import json; r=json.load(open(\"nm/render.json\")); assert \"no_music\" in r[\"flags\"], r[\"flags\"]"' "$V"
cat > reel-img.json <<'EOF'
{"lang": "vi", "music": {"file": "music.mp3"}, "scenes": [
  {"src": "screen.png", "dur": 5.0, "text": "Ảnh dài 5 giây"},
  {"card": {"text": "Thẻ chữ"}, "dur": 2.4}]}
EOF
t "toàn ảnh/card → no_real_footage, static_ratio>0.3, card_ratio>0.25; ảnh 5s tách 3 cú" bash -c 'python3 "$0/make-reel.py" reel-img.json im/out.mp4 --no-tts >/dev/null && python3 -c "
import json; r=json.load(open(\"im/render.json\")); f=r[\"flags\"]
assert {\"no_real_footage\",\"static_ratio>0.3\",\"card_ratio>0.25\"} <= set(f), f
assert r[\"scenes\"][0][\"shots\"]==3 and r[\"max_shot_len\"]<=2.05, r[\"scenes\"]"' "$V"
cat > reel-ko.json <<'EOF'
{"lang": "ko", "captions": {"font": "BeVietnamPro-ExtraBold"}, "scenes": [
  {"src": "portrait.mp4", "say": "시험 2주 전인데 단어가 하나도 안 외워져요?", "text": "N3 1분 퀴즈 #3"},
  {"card": {"text": "정답은 3초 뒤에!"}, "dur": 1.2}]}
EOF
t "reel tiếng Hàn: font có chữ Hàn được tự chọn" bash -c 'python3 "$0/make-reel.py" reel-ko.json ko/out.mp4 --no-tts >/dev/null && python3 -c "
import json; r=json.load(open(\"ko/render.json\")); assert any(k in r[\"font\"] for k in (\"NotoSansKR\",\"AppleSDGothic\",\"Arial Unicode\")), r[\"font\"]"' "$V"
py 'import json; r=json.load(open("reel.json")); r["scenes"][0]["src"]="khong-co.mp4"; json.dump(r,open("reel-bad.json","w"))'
python3 "$V/make-reel.py" reel-bad.json bad/out.mp4 --no-tts >"$T/last.log" 2>&1; rc=$?
[ $rc -eq 2 ] && ok "thiếu file nguồn → exit 2" || bad "thiếu file nguồn → exit 2 (rc=$rc)"

echo "== tts.py (không khoá)"
python3 "$V/tts.py" --engine gemini --lang vi --text "xin chào" --out x.wav >"$T/last.log" 2>&1; rc=$?
[ $rc -eq 3 ] && grep -q GEMINI_API_KEY "$T/last.log" && ok "tts --engine gemini thiếu khoá → exit 3" || bad "tts thiếu khoá → exit 3 (rc=$rc)"
t "tts --list trả JSON, fpt không hỗ trợ ko" py 'import json,subprocess,sys
j=json.loads(subprocess.run([sys.executable,sys.argv[1]+"/tts.py","--list","--lang","ko"],capture_output=True,text=True).stdout)
assert set(j)=={"gemini","chirp","fpt","elevenlabs","edge"} and not j["fpt"]["available"]' "$V"

echo "== broll.py (không khoá)"
python3 "$V/broll.py" search --q "coffee" --out broll/ >"$T/last.log" 2>&1; rc=$?
[ $rc -eq 3 ] && grep -q PEXELS_API_KEY "$T/last.log" && ok "broll thiếu khoá → exit 3" || bad "broll thiếu khoá → exit 3 (rc=$rc)"

echo "== API giả lập (định dạng request/response theo tài liệu chính thức)"
python3 "$HERE/mock_api.py" "$T/port" "$T/voice.mp3" "$T/portrait.mp4" & MOCK_PID=$!
for _ in $(seq 1 50); do [ -s "$T/port" ] && break; sleep 0.1; done
P=$(cat "$T/port" 2>/dev/null); M="http://127.0.0.1:$P"
export IZI_GEMINI_BASE="$M" IZI_CHIRP_BASE="$M" IZI_FPT_BASE="$M" IZI_ELEVEN_BASE="$M" IZI_PEXELS_BASE="$M" IZI_PIXABAY_BASE="$M"
wavok='import json,sys,wave; j=json.loads(open(sys.argv[1]).read().strip().splitlines()[-1]); w=wave.open(sys.argv[2])
assert j["engine"]==sys.argv[3] and w.getframerate()==48000 and w.getnchannels()==1 and j["duration"]>0.3, j'
GEMINI_API_KEY=test-gemini-key python3 "$V/tts.py" --engine gemini --lang vi --style "vui" --text "Bảy giờ năm chín." --out g.wav >g.json 2>"$T/last.log"
t "gemini: ListModels chọn model tts mới nhất, PCM 24k → WAV 48k" bash -c 'python3 -c "$0" g.json g.wav gemini && grep -qx gemini-3.8-flash-tts "$IZI_CACHE_DIR/gemini-tts-model"' "$wavok"
GOOGLE_TTS_API_KEY=test-chirp-key python3 "$V/tts.py" --engine chirp --lang ko --voice Kore --text "안녕하세요" --out c.wav >c.json 2>"$T/last.log"
t "chirp: voice ko-KR-Chirp3-HD-Kore, LINEAR16 → WAV 48k" bash -c 'python3 -c "$0" c.json c.wav chirp && grep -q "ko-KR-Chirp3-HD-Kore" c.json' "$wavok"
FPT_TTS_API_KEY=test-fpt-key python3 "$V/tts.py" --engine fpt --lang vi --text "Cuối tháng lương tự ra." --out f.wav >f.json 2>"$T/last.log"
t "fpt: header api_key, đợi file async (404 rồi 200)" python3 -c "$wavok" f.json f.wav fpt
ELEVENLABS_API_KEY=test-elevenlabs-key python3 "$V/tts.py" --engine elevenlabs --lang en --text "One tap and done." --out e.wav >e.json 2>"$T/last.log"
t "elevenlabs: xi-api-key, mp3 → WAV 48k" python3 -c "$wavok" e.json e.wav elevenlabs
GEMINI_API_KEY=SECRET-gem-123456 GOOGLE_TTS_API_KEY=test-chirp-key IZI_GEMINI_BASE=http://127.0.0.1:9 \
  python3 "$V/tts.py" --lang vi --text "Bấm một cái, xong." --out a.wav >a.json 2>a.err
t "auto: gemini lỗi mạng → chuyển chirp, ghi tried" py 'import json; j=json.loads(open("a.json").read())
assert j["engine"]=="chirp" and j["tried"]==["gemini","chirp"] and j["fallback"] is False, j'
t "không lộ giá trị khoá trong log/stdout" bash -c '! grep -q "SECRET-gem-123456" a.json a.err'

echo "== tts.py: --model, hạn mức ngày (quota_day), --fallback-model, --usage, thẻ style inline (API giả lập)"
gcalls() { grep -c "models/$1:generateContent" "$T/port.log" 2>/dev/null || true; }
sent='import json,sys; b=json.loads(open(sys.argv[1]).read().strip().splitlines()[-1]); print(b["model"]+"\t"+b["body"]["contents"][0]["parts"][0]["text"])'
GEMINI_API_KEY=test-gemini-key python3 "$V/tts.py" --engine gemini --lang vi --style "cheerful" --text "Mở cửa nào." --out s1.wav >s1.json 2>"$T/last.log"
python3 -c "$sent" "$T/port.bodies" > s1.sent 2>/dev/null
t "--style cheerful → câu gửi đi mở bằng thẻ [cheerful], không còn câu dẫn kiểu cũ" bash -c 'grep -q "	\[cheerful\] Mở cửa nào\.$" s1.sent && ! grep -q "Say in a" "$0" && python3 -c "import json; j=json.load(open(\"s1.json\")); assert j[\"engine\"]==\"gemini\" and \"warnings\" not in j, j"' "$T/port.bodies"
GEMINI_API_KEY=test-gemini-key python3 "$V/tts.py" --engine gemini --lang vi --style "nữ miền Nam, vui" --text "Chào buổi sáng." --out s2.wav >s2.json 2>"$T/last.log"
python3 -c "$sent" "$T/port.bodies" > s2.sent 2>/dev/null
t "--style tiếng Việt bị bỏ (không gửi), JSON warnings style_non_english_dropped" bash -c 'grep -q "	Chào buổi sáng\.$" s2.sent && python3 -c "import json; j=json.load(open(\"s2.json\")); assert j[\"warnings\"]==[\"style_non_english_dropped\"], j"'
GEMINI_API_KEY=test-gemini-key python3 "$V/tts.py" --engine gemini --lang vi --model ok-model --text "[warm] Câu một." --out m1.wav >m1.json 2>"$T/last.log"
t "--model ok-model đi vào URL, JSON model=ok-model, câu đã có thẻ giữ nguyên" bash -c '[ "$(grep -c "models/ok-model:generateContent" "$0")" = 1 ] && python3 -c "import json; j=json.load(open(\"m1.json\")); assert j[\"model\"]==\"ok-model\" and not j.get(\"model_fallback\"), j" && grep -q "^ok-model	\[warm\] Câu một\.$" <(python3 -c "$1" "$2")' "$T/port.log" "$sent" "$T/port.bodies"
q0=$(date +%s)
GEMINI_API_KEY=test-gemini-key python3 "$V/tts.py" --engine gemini --lang vi --model quota-model --text "Câu hai." --out q1.wav >q1.json 2>"$T/last.log"; rc=$?
q1=$(date +%s)
t "quota-model (429 PerDay) không fallback → exit 4 ngay (không chờ retryDelay), JSON quota_day" bash -c '[ '"$rc"' = 4 ] && [ $(( '"$q1"' - '"$q0"' )) -lt 20 ] && python3 -c "import json; j=json.load(open(\"q1.json\")); assert j[\"error\"]==\"quota_day\" and j[\"model\"]==\"quota-model\" and j[\"used\"]==j[\"limit\"]==100 and j[\"tried\"]==[\"gemini\"] and j[\"reset_at\"], j"'
GEMINI_API_KEY=test-gemini-key python3 "$V/tts.py" --engine gemini --lang vi --model quota-model --fallback-model ok-model --text "Câu ba." --out q2.wav >q2.json 2>"$T/last.log"; rc=$?
t "--fallback-model ok-model → đọc bằng model phụ, model_fallback: true; quota-model không bị gọi lại (bộ đếm = trần)" bash -c '[ '"$rc"' = 0 ] && [ "$(grep -c "models/quota-model:generateContent" "$0")" = 1 ] && python3 -c "import json; j=json.load(open(\"q2.json\")); assert j[\"model\"]==\"ok-model\" and j[\"model_fallback\"] is True, j"' "$T/port.log"
GEMINI_API_KEY=test-gemini-key python3 "$V/tts.py" --usage --model ok-model >u1.json 2>"$T/last.log"
GEMINI_API_KEY=test-gemini-key python3 "$V/tts.py" --usage >u2.json 2>"$T/last.log"
t "--usage đếm đúng theo model (ok-model 2, quota-model 100/100), tz America/Los_Angeles" python3 -c 'import json,sys; a=json.load(open("u1.json")); b=json.load(open("u2.json"))
assert a["tz"]=="America/Los_Angeles" and a["models"]=={"ok-model": {"used": 2, "limit": 100}}, a
assert b["models"]["quota-model"]=={"used": 100, "limit": 100} and b["models"]["ok-model"]["used"]==2, b
assert b["models"]["gemini-3.8-flash-tts"]["used"]==int(sys.argv[1]), (b, sys.argv[1])' "$(gcalls gemini-3.8-flash-tts)"
c0=$(gcalls ok-model)
env IZI_CACHE_DIR="$T/cache-lim" GEMINI_API_KEY=test-gemini-key GEMINI_TTS_DAILY_LIMIT=1 python3 "$V/tts.py" --engine gemini --lang vi --model ok-model --text "Lần một." --out l1.wav >l1.json 2>"$T/last.log"; r1=$?
c1=$(gcalls ok-model)
env IZI_CACHE_DIR="$T/cache-lim" GEMINI_API_KEY=test-gemini-key GEMINI_TTS_DAILY_LIMIT=1 python3 "$V/tts.py" --engine gemini --lang vi --model ok-model --text "Lần hai." --out l2.wav >l2.json 2>"$T/last.log"; r2=$?
c2=$(gcalls ok-model)
t "GEMINI_TTS_DAILY_LIMIT=1 → lần 2 quota_day (exit 4) mà không gửi request" bash -c '[ '"$r1"' = 0 ] && [ '"$r2"' = 4 ] && [ '"$c1"' = $(( '"$c0"' + 1 )) ] && [ '"$c2"' = '"$c1"' ] && grep -q "\"quota_day\"" l2.json'
GEMINI_API_KEY=test-gemini-key IZI_TTS_DISABLE=edge GOOGLE_TTS_API_KEY=test-chirp-key GEMINI_TTS_MODEL=quota-model \
  python3 "$V/tts.py" --lang vi --text "Lùi engine." --out q3.wav >q3.json 2>"$T/last.log"; rc=$?
t "--engine auto: gemini quota_day → lùi sang chirp như cũ, lý do ở errors" bash -c '[ '"$rc"' = 0 ] && python3 -c "import json; j=json.load(open(\"q3.json\")); assert j[\"engine\"]==\"chirp\" and \"quota_day\" in j[\"errors\"][\"gemini\"], j"'
t "tương thích make-reel: synth_one/synthesize giữ tham số vị trí cũ, model/fallback_model keyword-only" python3 -c 'import importlib.util as u,inspect,sys; s=u.spec_from_file_location("t",sys.argv[1]); m=u.module_from_spec(s); s.loader.exec_module(m)
for f in (m.synth_one, m.synthesize):
    p=inspect.signature(f).parameters; names=list(p)
    assert p["model"].kind==p["fallback_model"].kind==inspect.Parameter.KEYWORD_ONLY, names
    assert [n for n in names if p[n].kind!=inspect.Parameter.KEYWORD_ONLY][:4]==(["engine","text","lang","out"] if f is m.synth_one else ["text","lang","out","engine"]), names' "$V/tts.py"
rm -rf "$IZI_CACHE_DIR/tts"
t "make-reel với giọng thật (gemini giả lập): tts.engine=gemini, có âm lượng, không cờ edge" bash -c '
GEMINI_API_KEY=test-gemini-key python3 "$0/make-reel.py" reel.json g/out.mp4 >/dev/null && python3 -c "
import json; r=json.load(open(\"g/render.json\")); assert r[\"tts\"][\"engine\"]==\"gemini\" and r[\"tts\"][\"voices\"]==[\"Aoede\"], r[\"tts\"]
assert r[\"tts\"][\"roles\"]=={\"narrator\": \"Aoede\"}, r[\"tts\"]
assert r[\"loudness_in_lufs\"] is not None and \"edge_tts_fallback\" not in r[\"flags\"], r"' "$V"
GEMINI_API_KEY=test-gemini-key python3 "$V/make-reel.py" reel-2vai.json v2/out.mp4 --hook-variants >/dev/null 2>v2.err
t "2 vai (gemini giả lập) → render.json tts.roles chi=Aoede, em=Puck, voices 2 giọng khác" py 'import json; r=json.load(open("v2/render.json"))["tts"]
assert r["engine"]=="gemini" and r["roles"]=={"chi": "Aoede", "em": "Puck"} and r["voices"]==["Aoede", "Puck"], r'
t "biến thể hook giữ giọng của vai cảnh 1 (chi=Aoede)" bash -c '[ "$(grep -c "giọng cảnh 1 \[chi\]: gemini/Aoede" v2.err)" = 2 ] && ! grep -q "giọng cảnh 1 \[chi\]: gemini/Puck" v2.err && [ -s v2/out-h2.mp4 ]'
GEMINI_API_KEY=test-gemini-key IZI_GEMINI_BASE=http://127.0.0.1:9 GOOGLE_TTS_API_KEY=test-chirp-key \
  python3 "$V/make-reel.py" reel-2vai-map.json v3/out.mp4 >/dev/null 2>"$T/last.log"
t "gemini lỗi → làm lại MỌI cảnh bằng chirp; giọng theo vai ánh xạ lại (map chirp → Leda, thiếu map → Puck nam)" py 'import json; r=json.load(open("v3/render.json"))
assert r["tts"]["engine"]=="chirp" and r["tts_detail"]["tried"]==["gemini","chirp"], r["tts"]
assert r["tts"]["roles"]=={"chi": "vi-VN-Chirp3-HD-Leda", "em": "vi-VN-Chirp3-HD-Puck"} and len(r["tts"]["voices"])==2, r["tts"]'
PEXELS_API_KEY=test-pexels-key python3 "$V/broll.py" search --q "coffee" --n 5 --out assets/broll/ >b1.json 2>"$T/last.log"
t "pexels: lọc min-dur/hướng, chọn file 1080×1920, ghi SOURCES.md" py 'import json,io,os; j=json.loads(open("b1.json").read())
d=j["downloaded"]; assert [x["file"] for x in d]==["pexels-1001.mp4"] and (d[0]["w"],d[0]["h"])==(1080,1920), j
s=io.open("assets/SOURCES.md",encoding="utf-8").read(); assert "| pexels-1001.mp4 | pexels | https://www.pexels.com/video/1001/ | Tác Giả A | Pexels License |" in s, s
assert os.path.getsize("assets/broll/pexels-1001.mp4")>1000'
PEXELS_API_KEY=test-pexels-key python3 "$V/broll.py" search --q "coffee" --n 5 --out assets/broll/ >b2.json 2>"$T/last.log"
t "pexels chạy lại: không tải trùng" py 'import json; j=json.loads(open("b2.json").read()); assert j["downloaded"]==[] and j["skipped_existing"]>=1, j'
PIXABAY_API_KEY=test-pixabay-key python3 "$V/broll.py" search --q "coffee" --provider pixabay --out assets/broll/ >b3.json 2>"$T/last.log"
t "pixabay: key query, chọn bản medium 1080×1920" py 'import json; j=json.loads(open("b3.json").read()); assert [x["file"] for x in j["downloaded"]]==["pixabay-2001.mp4"] and j["downloaded"][0]["w"]==1080, j'
t "broll list đọc nguồn" bash -c 'python3 "$0/broll.py" list assets/broll/ | grep -q "pixabay-2001.mp4 .*Pixabay Content License"' "$V"
GEMINI_API_KEY=test-gemini-key FPT_TTS_API_KEY=test-fpt-key bash "$V/voice-test.sh" vi vt >"$T/last.log" 2>&1
t "voice-test.sh: engine có khoá × 2 giọng + index.html" bash -c 'ls vt/gemini-Aoede.wav vt/gemini-Puck.wav vt/fpt-banmai.wav vt/fpt-leminh.wav && grep -q "<audio" vt/index.html && grep -q "chirp" vt/index.html'
kill "$MOCK_PID" 2>/dev/null; wait "$MOCK_PID" 2>/dev/null; MOCK_PID=""
unset IZI_GEMINI_BASE IZI_CHIRP_BASE IZI_FPT_BASE IZI_ELEVEN_BASE IZI_PEXELS_BASE IZI_PIXABAY_BASE

echo "== screenrec / check-tools / fetch-assets"
t "screenrec.sh frame trích PNG" bash -c 'bash "$0/screenrec.sh" frame portrait.mp4 1.5 fr.png >/dev/null && python3 -c "from PIL import Image; assert Image.open(\"fr.png\").size==(1080,1920)"' "$V"
bash "$V/screenrec.sh" stop khong-co.mp4 >"$T/last.log" 2>&1; rc=$?
[ $rc -eq 2 ] && ok "screenrec.sh stop khi chưa start → exit 2" || bad "screenrec stop chưa start (rc=$rc)"
GEMINI_API_KEY=SECRET-check-987654 bash "$V/check-tools.sh" mkt/assets >ct.txt 2>&1; rc=$?
t "check-tools.sh exit 0, in tên khoá có/chưa, không in giá trị" bash -c '[ '"$rc"' -eq 0 ] && grep -q "khoá GEMINI_API_KEY: có" ct.txt && grep -q "khoá PEXELS_API_KEY: chưa" ct.txt && grep -q "^Pillow: ok" ct.txt && ! grep -q SECRET-check ct.txt'
mkdir -p fa/fonts; for f in BeVietnamPro-ExtraBold.ttf BeVietnamPro-Bold.ttf 'NotoSansKR[wght].ttf' 'NotoSansJP[wght].ttf' 'Inter[opsz,wght].ttf'; do printf x > "fa/fonts/$f"; done
t "check-tools.sh: dòng lemo-opuscar / node / lemo .venv / GEMINI_TTS_MODEL (phim 0.5.0)" bash -c 'grep -Eq "^lemo-opuscar: (.+ ok|chưa \()" ct.txt && grep -Eq "^node: v[0-9]|^node: THIẾU" ct.txt && grep -Eq "^lemo \.venv: (numpy scipy soundfile faster_whisper ok|thiếu)" ct.txt && grep -Eq "^GEMINI_TTS_MODEL: (có|chưa)$" ct.txt'
t "fetch-assets.sh: có rồi thì bỏ qua, ghi LICENSES.md, exit 0" bash -c 'bash "$0/fetch-assets.sh" fa | grep -q "có sẵn 5" && grep -q "SIL OFL 1.1" fa/fonts/LICENSES.md' "$V"

echo "== thứ tự engine (IZI_TTS_ORDER / IZI_TTS_DISABLE)"
t "IZI_TTS_ORDER đặt thứ tự auto, bỏ engine ngoài danh sách (không edge)" env GEMINI_API_KEY=a GOOGLE_TTS_API_KEY=b ELEVENLABS_API_KEY=c IZI_TTS_ORDER=gemini,elevenlabs,chirp python3 -c 'import importlib.util as u,sys;s=u.spec_from_file_location("t",sys.argv[1]);m=u.module_from_spec(s);s.loader.exec_module(m);assert m.plan("vi")==["gemini","elevenlabs","chirp"],m.plan("vi")' "$V/tts.py"
t "IZI_TTS_DISABLE=edge đọc từ .env; Chirp ko mặc định giọng nữ Kore" bash -c 'mkdir -p envt && cd envt && printf "IZI_TTS_DISABLE=edge\nGEMINI_API_KEY=a\n" > .env && python3 -c "import importlib.util as u,sys;s=u.spec_from_file_location(\"t\",sys.argv[1]);m=u.module_from_spec(s);s.loader.exec_module(m);assert \"edge\" not in m.plan(\"vi\"),m.plan(\"vi\");assert m.voice_for(\"chirp\",\"ko\",\"\")==\"ko-KR-Chirp3-HD-Kore\"" "$0/tts.py"' "$V"

echo "== mạng thật (tuỳ chọn)"
if python3 -c 'import edge_tts' 2>/dev/null || command -v edge-tts >/dev/null; then
  if curl -s -o /dev/null --max-time 5 https://speech.platform.bing.com/ 2>/dev/null; then
    IZI_TTS_DISABLE= python3 "$V/tts.py" --engine edge --lang en --text "One tap and you are done." --out edge.wav >edge.json 2>"$T/last.log"
    t "tts.py --engine edge (mạng thật)" python3 -c "$wavok" edge.json edge.wav edge
  else skp "tts.py --engine edge — không có mạng"; fi
else skp "tts.py --engine edge — chưa cài edge-tts"; fi

echo
echo "PASS $pass/$n$([ $skip -gt 0 ] && echo " (SKIP $skip)")"
[ $fail -eq 0 ]
