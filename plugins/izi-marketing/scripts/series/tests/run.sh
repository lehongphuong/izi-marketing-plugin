#!/usr/bin/env bash
# tests/run.sh — kiểm engine phim (series.py, library/{jobs,batch}.py, template/) KHÔNG cần mạng, KHÔNG cần khoá thật.
# Dùng: bash plugins/izi-marketing/scripts/series/tests/run.sh   → PASS/FAIL từng mục, cuối cùng `PASS n/n`; có FAIL → exit 1.
# - Fixture ở tests/fixtures/: series giả "Phim thử", app giả "AppThử", 2 nhân vật aa, bb, một tập F-002-thu (= tập mẫu của template).
# - Ảnh và giọng giả sinh lúc chạy (Pillow / ffmpeg); API ảnh giả lập bằng tests/mock_gemini.py (IZI_GEMINI_BASE, khoá giả test-gemini-key).
# - Mục render QUICK=1 cần lemo-opuscar (LIB, mặc định ~/lemo-opuscar, có core/render/video.mjs + .venv): thiếu thì SKIP (không tính vào n).
# - Mọi file tạo ra nằm trong thư mục tạm, tự xoá khi xong (KEEP=1 để giữ lại xem).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; S="$(dirname "$HERE")"; FX="$HERE/fixtures"
T="$(mktemp -d "${TMPDIR:-/tmp}/izi-series-test.XXXXXX")"
MOCK_PID=""; SLEEP_PID=""
cleanup() { for p in $MOCK_PID $SLEEP_PID; do kill "$p" 2>/dev/null; wait "$p" 2>/dev/null; done; if [ "${KEEP:-}" = 1 ]; then echo "giữ thư mục test: $T"; else rm -rf "$T"; fi; }
trap cleanup EXIT
for k in GEMINI_API_KEY IZI_GEMINI_BASE IMG_MODEL JOBS BATCH_STATE GEMINI_TTS_MODEL SERIES_LOCK_WAIT QUICK; do unset "$k"; done
export PYTHONPYCACHEPREFIX="$T/pycache" IZI_CACHE_DIR="$T/cache"
cd "$T" || exit 1
pass=0; fail=0; skip=0; n=0
ok()   { pass=$((pass+1)); n=$((n+1)); echo "PASS $n. $1"; }
bad()  { fail=$((fail+1)); n=$((n+1)); echo "FAIL $n. $1"; [ -f "$T/last.log" ] && sed 's/^/     | /' "$T/last.log" | tail -12; }
skp()  { skip=$((skip+1)); echo "SKIP    $1"; }
t()    { local name="$1"; shift; if "$@" >"$T/last.log" 2>&1; then ok "$name"; else bad "$name"; fi; }   # t <tên> <lệnh…>
rc_is(){ local want="$1" name="$2"; shift 2; "$@" >"$T/last.log" 2>&1; local rc=$?; if [ "$rc" = "$want" ]; then ok "$name"; else echo "(rc=$rc, mong $want)" >>"$T/last.log"; bad "$name"; fi; }
SP="python3 $S/series.py"
LIBD="${LIB:-$HOME/lemo-opuscar}"
PYV="$LIBD/.venv/bin/python"; [ -x "$PYV" ] || PYV=python3
sha() { python3 -c 'import hashlib,sys; print(" ".join(hashlib.sha1(open(f,"rb").read()).hexdigest() for f in sys.argv[1:]))' "$@"; }

echo "== 1. cú pháp (py_compile, bash -n, node --check, json)"
t "py_compile mọi .py" bash -c 'find "$0" -name "*.py" -not -path "*/__pycache__/*" -print0 | xargs -0 python3 -m py_compile' "$S"
t "bash -n mọi .sh" bash -c 'find "$0" -name "*.sh" -print0 | xargs -0 -n1 bash -n' "$S"
if command -v node >/dev/null; then
  t "node --check mọi .js (chép sang .mjs tạm vì là ES module)" bash -c 'mkdir -p "$1/js"; for f in $(find "$0" -name "*.js"); do cp "$f" "$1/js/$(basename "$f" .js).mjs" && node --check "$1/js/$(basename "$f" .js).mjs" || exit 1; done' "$S" "$T"
else skp "node --check — không có node"; fi
t "JSON hợp lệ (fixture, template)" bash -c 'for f in $(find "$0" -name "*.json"); do python3 -m json.tool "$f" >/dev/null || { echo "$f"; exit 1; }; done' "$S"

echo "== 2. template tổng quát + giấy phép"
t "template/ không còn chữ riêng của app mẫu cũ" bash -c '! grep -rniE "vào ca|vao ca|chuyện làm ca|0B8A3E|hẻm|thu19|khang|minh|camonquykhach" "$0/template/"' "$S"
t "style_suffix.txt tự viết: có MANGA INK, NOT a photograph, không chữ/bóng thoại; không trùng file đuôi prompt nào của lemo (CC BY-NC)" bash -c 'f="$0/library/style_suffix.txt"; grep -q "MANGA INK, NOT a photograph" "$f" && grep -qi "speech balloon" "$f" && grep -qi "G-pen" "$f" && grep -qi "PURE RED" "$f" && { [ ! -d "$1/styles" ] || ! find "$1/styles" -name "*suffix*" -type f -exec cmp -s "$f" {} \; -print | grep -q .; }' "$S" "$LIBD"
t "CREDITS có thông báo MIT của code phỏng theo demo; plugin không có tài liệu .md của lemo" bash -c 'grep -q "MIT License" "$0/template/CREDITS" && grep -q "Permission is hereby granted, free of charge" "$0/template/CREDITS" && [ -z "$(find "$0" -name "*.md" -not -path "*/tests/fixtures/*")" ]' "$S"

echo "== 3. init / new / scaffold"
rc_is 2 "init thiếu --sign → exit 2" $SP init --mkt m0/mkt --title X --hashtag x --app-names "A" --accent "#112233"
$SP init --mkt mkt --title "Phim thử" --hashtag phimthu --sign "AppThử" --app-names "AppThử,AppThu,appthu" --lang vi --country vn --accent "#2255CC" >init.json 2>"$T/last.log"
t "init (mới): đủ khung sổ phim, SERIES.json mặc định vi, _suffix.txt chép từ style_suffix" python3 -c 'import json,os,sys
j=json.load(open("init.json")); s="mkt/series/"
for f in ("SERIES.json","BIBLE.md","SEASON-1.md","CONTINUITY.md","FACTS.tsv","COST.md","library/INDEX.md","library/prompts/_suffix.txt"): assert os.path.isfile(s+f), f
for d in ("weeks","casting","voice-cast","characters","archive","library/raw","library/cut","library/refs","library/rejected"): assert os.path.isdir(s+d), d
sj=json.load(open(s+"SERIES.json")); assert sj["title_upper"]=="PHIM THỬ" and sj["fonts"]["balloon"]=="Noto Serif:wght@900" and sj["labels"]["stamp"]=="{TITLE}|#{n}", sj
assert sj["colors"]["accent"]=="#2255CC" and sj["readcheck"]["latin_cps"]==17 and sj["tts"]["daily_limit"]==100 and sj["image"]["max_regen"]==2
assert open(s+"FACTS.tsv").read()=="key\tđúng\tsai_regex\ttừ_tập\tghi_chú\n"
assert "<!-- series.py: bảng tháng bên dưới, đừng sửa tay -->" in open(s+"COST.md").read()
assert open(s+"library/prompts/_suffix.txt").read()==open(sys.argv[1]).read()' "$S/library/style_suffix.txt"
echo "# BIBLE riêng" > mkt/series/BIBLE.md
$SP init --mkt mkt --title "Khác" --hashtag k --sign S --app-names A --lang ko --accent "#000000" >/dev/null 2>&1
t "init chạy lại không ghi đè (BIBLE, SERIES.json giữ nguyên)" bash -c 'grep -qx "# BIBLE riêng" mkt/series/BIBLE.md && grep -q "\"title\": \"Phim thử\"" mkt/series/SERIES.json'
mkdir -p ad/mkt/series && printf '# BIBLE cũ\nnội dung\n' > ad/mkt/series/BIBLE.md && printf '# COST cũ\n| 1 | dòng cũ |\n' > ad/mkt/series/COST.md
$SP init --mkt ad/mkt --adopt --title "Phim cũ" --hashtag cu --sign "App" --app-names "App" --lang ko --accent "#AA0000" >adopt.json 2>"$T/last.log"
t "init --adopt: không ghi đè BIBLE/COST cũ, chỉ thêm SERIES.json, FACTS.tsv, weeks/, casting/, marker COST; mặc định ko" python3 -c 'import json,os
s="ad/mkt/series/"; assert open(s+"BIBLE.md").read()=="# BIBLE cũ\nnội dung\n"
c=open(s+"COST.md").read(); assert c.startswith("# COST cũ\n| 1 | dòng cũ |") and c.rstrip().endswith("<!-- series.py: bảng tháng bên dưới, đừng sửa tay -->"), c
for f in ("SERIES.json","FACTS.tsv"): assert os.path.isfile(s+f), f
assert os.path.isdir(s+"weeks") and os.path.isdir(s+"casting") and not os.path.exists(s+"library") and not os.path.exists(s+"CONTINUITY.md")
sj=json.load(open(s+"SERIES.json")); assert sj["labels"]["recap"]=="{n}화" and sj["readcheck"]["cjk_cps"]==7 and sj["fonts"]["hand"]=="Gaegu"
assert json.load(open("adopt.json"))["mode"]=="adopt"'
cp "$FX/characters/"*.md mkt/series/characters/ && cp "$FX/FACTS.tsv" mkt/series/FACTS.tsv
$SP new --mkt mkt --n 2 --slug thu --title "Thử" --next-title "Tập kế" --air 2026-12-20T20:00:00+07:00 >new.json 2>"$T/last.log"
E=mkt/videos/F-002-thu
t "new: thư mục F-002-thu + episode.json đúng §4.1 + SCRIPT.md khung" python3 -c 'import json
j=json.load(open("new.json")); assert j["id"]=="F-002" and j["created"] and j["script_created"], j
e=json.load(open("mkt/videos/F-002-thu/episode.json"))
assert (e["id"],e["n"],e["season"],e["e"],e["slug"],e["wk"])==("F-002",2,1,2,"thu","WK-01") and e["next"]=={"n":3,"title":"Tập kế"} and e["prev"]=={"n":1,"id":"F-001"}, e
assert e["library"]=="../../series/library" and e["series"]["title"]=="Phim thử" and e["air"]=="2026-12-20T20:00:00+07:00"
s=open("mkt/videos/F-002-thu/SCRIPT.md").read(); assert s.startswith("# F-002 · \"Thử\" — SCRIPT (Phim thử #2)") and "## 4. Lời thoại" in s'
echo "giữ" >> $E/SCRIPT.md
$SP new --mkt mkt --n 2 --slug thu --title "Thử lại" >/dev/null 2>&1
t "new chạy lại: chỉ cập nhật episode.json, không đụng SCRIPT.md" bash -c 'tail -1 "$0/SCRIPT.md" | grep -qx "giữ" && grep -q "\"title\": \"Thử lại\"" "$0/episode.json" && grep -q "\"air\": \"2026-12-20T20:00:00+07:00\"" "$0/episode.json"' "$E"
$SP new --mkt mkt --n 2 --slug thu --title "Thử" >/dev/null 2>&1
$SP scaffold $E >sc1.json 2>"$T/last.log"
t "scaffold: chép đủ khung engine §4.5, build.sh chạy được (+x)" bash -c 'for f in index.html kit.js film.js mix.py build.sh CREDITS tools/beats.py tools/images.txt tools/prep.py tools/prep_all.sh tools/fonts.sh tools/voice.sh tools/spans.py tools/tighten.py tools/stt.py tools/stt_final.py tools/cues.py tools/meta.py; do [ -f "$0/$f" ] || { echo "thiếu $f"; exit 1; }; done; [ -x "$0/build.sh" ]' "$E"
echo "// film của tập" >> $E/film.js; echo "// sửa kit" >> $E/kit.js; echo "# sửa beats" >> $E/tools/beats.py; echo "# sửa meta" >> $E/tools/meta.py
$SP scaffold $E >/dev/null 2>&1
t "scaffold lần 2 không ghi đè gì" bash -c 'tail -1 "$0/film.js" | grep -q "film của tập" && tail -1 "$0/kit.js" | grep -q "sửa kit" && tail -1 "$0/tools/meta.py" | grep -q "sửa meta"' "$E"
python3 -c 'import json; p="mkt/series/SERIES.json"; j=json.load(open(p)); j["colors"]["accent"]="#3366DD"; json.dump(j,open(p,"w"),ensure_ascii=False,indent=1)'
$SP scaffold $E --force-engine >sc3.json 2>"$T/last.log"
t "scaffold --force-engine: chỉ ghi đè kit.js/index.html/CREDITS/tools/* (không film.js, tools/beats.py); làm mới episode.json.series" bash -c 'tail -1 "$0/film.js" | grep -q "film của tập" && tail -1 "$0/tools/beats.py" | grep -q "sửa beats" && cmp -s "$0/kit.js" "$1/template/kit.js" && cmp -s "$0/tools/meta.py" "$1/template/tools/meta.py" && grep -q "#3366DD" "$0/episode.json" && python3 -c "import json; j=json.load(open(\"sc3.json\")); o=set(j[\"overwritten\"]); assert \"kit.js\" in o and \"film.js\" not in o and \"tools/beats.py\" not in o and \"tools/images.txt\" not in o and \"build.sh\" not in o and \"mix.py\" not in o, o"' "$E" "$S"
cp "$S/template/film.js" $E/film.js; cp "$S/template/tools/beats.py" $E/tools/beats.py

echo "== 4. check --script (fixture sạch, 4 ca bẩn)"
cp "$FX/F-002-thu/SCRIPT.md" "$FX/F-002-thu/loc.md" "$FX/F-002-thu/caption.md" $E/ && mkdir -p $E/voice && cp "$FX/F-002-thu/voice/lines.tsv" $E/voice/
rc_is 0 "check --script fixture sạch → exit 0" $SP check $E --script
cp $E/SCRIPT.md script.ok; cp $E/voice/lines.tsv lines.ok
chk() { $SP check "$E" "$@" --json >chk.json 2>"$T/last.log"; echo $?; }
code_in() { python3 -c 'import json,sys; j=json.load(open("chk.json")); assert any(h.startswith(sys.argv[1]) for h in j["hard"]), j' "$1"; }
sed 's/| a1 | aa | warm | Hôm nay trời đẹp quá. |/| a1 | aa | warm | Mở AppThử ra là biết. |/' script.ok > $E/SCRIPT.md; rc=$(chk --script)
t "tên app trong lời → exit 6, P4" bash -c '[ '"$rc"' = 6 ] && python3 -c "import json; j=json.load(open(\"chk.json\")); assert any(h.startswith(\"P4\") and \"AppThử\" in h for h in j[\"hard\"]), j"'
sed 's/| a1 | aa | warm | Hôm nay trời đẹp quá. |/| a1 | aa | warm | Cô để tóc dài từ hồi nào vậy? |/' script.ok > $E/SCRIPT.md; rc=$(chk --script)
t "nói ngược FACTS (tóc dài, từ tập 1) → exit 6, P2" bash -c '[ '"$rc"' = 6 ] && python3 -c "import json; j=json.load(open(\"chk.json\")); assert any(h.startswith(\"P2: aa.toc\") for h in j[\"hard\"]), j"'
cp script.ok $E/SCRIPT.md; sed 's/	Aoede	/	Kore	/' lines.ok > $E/voice/lines.tsv; rc=$(chk --script)
t "giọng trong lines.tsv lệch characters/ → exit 6, P6" bash -c '[ '"$rc"' = 6 ] && python3 -c "import json; j=json.load(open(\"chk.json\")); assert any(h.startswith(\"P6: a1 giọng Kore\") for h in j[\"hard\"]), j"'
cp lines.ok $E/voice/lines.tsv; sed 's/| b1 | bb | curious |/| b1 | cc | curious |/' script.ok > $E/SCRIPT.md; rc=$(chk --script)
t "nhân vật chưa có hồ sơ → exit 6, NEED_CASTING" bash -c '[ '"$rc"' = 6 ] && python3 -c "import json; j=json.load(open(\"chk.json\")); assert j[\"need_casting\"]==[\"cc\"] and \"NEED_CASTING: cc\" in j[\"hard\"], j"'
cp script.ok $E/SCRIPT.md
python3 -c 'import unicodedata; s=open("script.ok",encoding="utf-8").read(); open("'$E'/SCRIPT.md","w",encoding="utf-8").write(unicodedata.normalize("NFD",s))'; rc=$(chk --script)
t "SCRIPT ở dạng NFD → exit 6, P3" bash -c '[ '"$rc"' = 6 ] && python3 -c "import json; j=json.load(open(\"chk.json\")); assert any(h.startswith(\"P3\") and \"NFC\" in h for h in j[\"hard\"]), j"'
cp script.ok $E/SCRIPT.md

echo "== 5. check (đủ, với render.json giả)"
(cd $E && python3 tools/beats.py >/dev/null) && cp "$FX/F-002-thu/render.json" render.ok && cp render.ok $E/render.json && cp $E/loc.md loc.ok
rc_is 0 "check đủ trên tập sạch (beats.json từ tập mẫu, render.json giả) → exit 0" $SP check $E
rj() { python3 -c 'import json,sys; r=json.load(open("render.ok")); exec(sys.argv[1]); json.dump(r,open(sys.argv[2],"w"))' "$1" "$E/render.json"; }
SOON=$(python3 -c 'import datetime; print((datetime.datetime.now().astimezone()+datetime.timedelta(hours=5)).isoformat(timespec="seconds"))')
LATER=$(python3 -c 'import datetime; print((datetime.datetime.now().astimezone()+datetime.timedelta(days=4)).isoformat(timespec="seconds"))')
rj 'r["tts"]["fallback_lines"]=["a1"]'; rc=$(chk --air "$SOON")
t "fallback_lines + --air trong 24 h → exit 6, P6" bash -c '[ '"$rc"' = 6 ] && python3 -c "import json; j=json.load(open(\"chk.json\")); assert any(h.startswith(\"P6: còn câu model phụ\") for h in j[\"hard\"]), j"'
rc=$(chk --air "$LATER")
t "fallback_lines + --air sau 4 ngày → không P6 (chỉ cảnh báo)" bash -c '[ '"$rc"' = 0 ] && python3 -c "import json; j=json.load(open(\"chk.json\")); assert not j[\"hard\"] and any(\"tts_fallback\" in w for w in j[\"warn\"]), j"'
rj 'r["silent_lines"]=["b1"]; r["flags"]=["silent_line"]'; rc=$(chk)
t "silent_line → exit 6, P7" bash -c '[ '"$rc"' = 6 ] && python3 -c "import json; j=json.load(open(\"chk.json\")); assert any(h.startswith(\"P7: câu im lặng\") for h in j[\"hard\"]), j"'
rj 'r["duration"]=61.2; r["flags"]=["over_60s"]'; rc=$(chk)
t "over_60s → exit 6, P8" bash -c '[ '"$rc"' = 6 ] && python3 -c "import json; j=json.load(open(\"chk.json\")); assert any(h.startswith(\"P8: dài\") for h in j[\"hard\"]), j"'
rj 'r["stamp_t"]=None; r["flags"]=["no_stamp"]'; rc=$(chk)
t "no_stamp → exit 6, P8" bash -c '[ '"$rc"' = 6 ] && python3 -c "import json; j=json.load(open(\"chk.json\")); assert any(h.startswith(\"P8: thiếu con dấu\") for h in j[\"hard\"]), j"'
rj 'r["missing_glyphs"]=[{"char":"ẫ","font":"balloon"}]; r["flags"]=["missing_glyph"]'; rc=$(chk)
t "missing_glyph → exit 6, P3" bash -c '[ '"$rc"' = 6 ] && python3 -c "import json; j=json.load(open(\"chk.json\")); assert any(h.startswith(\"P3: thiếu glyph\") for h in j[\"hard\"]), j"'
cp render.ok $E/render.json; python3 -c 'import sys; s=open("loc.ok").read().split("## Caption")[0]; open(sys.argv[1],"w").write(s)' $E/loc.md; rc=$(chk)
t "loc.md thiếu VERDICT L2 → exit 6, P5" bash -c '[ '"$rc"' = 6 ] && python3 -c "import json; j=json.load(open(\"chk.json\")); assert \"P5: loc.md thiếu VERDICT L2 (## Caption)\" in j[\"hard\"], j"'
cp loc.ok $E/loc.md; sed 's/^Cánh cửa tự mở lúc sáng sớm. Tập sau/Tải AppThu ngay. Tập sau/' $E/caption.md > cap.bad && cp $E/caption.md cap.ok && cp cap.bad $E/caption.md; rc=$(chk)
t "tên app trong caption (ngoài Bình luận đầu) → P4; tên app ở Bình luận đầu thì không" bash -c '[ '"$rc"' = 6 ] && python3 -c "import json; j=json.load(open(\"chk.json\")); h=[x for x in j[\"hard\"] if x.startswith(\"P4\")]; assert len(h)==1 and \"tiktok\" in h[0], j"'
cp cap.ok $E/caption.md
python3 -c 'import json,sys; p=sys.argv[1]; b=json.load(open(p)); [l.update(text="Chữ lạ không có|trong kịch bản") for l in b["lines"] if l["id"]=="c1"]; json.dump(b,open(p,"w"),ensure_ascii=False)' $E/beats.json; rc=$(chk)
t "chữ trên hình không có trong SCRIPT/loc.md → P3" bash -c '[ '"$rc"' = 6 ] && python3 -c "import json; j=json.load(open(\"chk.json\")); assert any(h.startswith(\"P3: chữ trên hình c1\") for h in j[\"hard\"]), j"'
(cd $E && python3 tools/beats.py >/dev/null)

echo "== 6. merge (thứ tự ngược, khoá, idempotent)"
cp "$FX/F-002-thu/SERIES-NOTES.md" $E/SERIES-NOTES.md
$SP new --mkt mkt --n 3 --slug ke --title "Kế" >/dev/null 2>&1 && cp "$FX/notes-F-003.md" mkt/videos/F-003-ke/SERIES-NOTES.md
N2=$E/SERIES-NOTES.md; N3=mkt/videos/F-003-ke/SERIES-NOTES.md
sleep 30 & SLEEP_PID=$!; echo "$SLEEP_PID 2026-12-06 10:00" > mkt/series/.lock
rc_is 8 "khoá sổ đang bận (pid sống) quá hạn chờ → exit 8" env SERIES_LOCK_WAIT=1 $SP merge --mkt mkt $N3 $N2
kill $SLEEP_PID 2>/dev/null; wait $SLEEP_PID 2>/dev/null; SLEEP_PID=""
$SP merge --mkt mkt $N3 $N2 >merge1.json 2>merge1.err; rc=$?
t "merge 2 notes (F-003 trước F-002): CONTINUITY xếp đúng thứ tự tập, khoá được nhả" bash -c '[ '"$rc"' = 0 ] && [ ! -e mkt/series/.lock ] && python3 -c "
c=open(\"mkt/series/CONTINUITY.md\").read(); a=c.index(\"## Cố định từ đầu\"); b=c.index(\"## Tập 2 — \"); d=c.index(\"## Tập 3 — \")
assert a<b<d and \"An mở cửa tiệm lúc bảy giờ\" in c and \"bà Tư bán xôi\" in c, c"'
t "COST: đánh lại số theo giờ, nguồn đúng, tổng tháng đúng" python3 -c 'import re
c=open("mkt/series/COST.md").read(); sec=c.split("## 2026-12",1)[1]
rows=[l for l in sec.splitlines() if re.match(r"^\| \d+ \|",l)]
assert [r.split("|")[1].strip() for r in rows]==["1","2","3","4"], rows
assert [r.split("|")[3].strip() for r in rows]==["F-003","F-003","F-002","F-002"], rows
assert "Ảnh tháng: ₫3.000 / trần IMG_BUDGET_MONTH ₫300.000 · TTS tháng: ₫500 · Tổng: ₫3.500" in sec, sec'
t "FACTS + INDEX gộp đúng mục (Hình riêng theo tập, Loại)" python3 -c '
f=open("mkt/series/FACTS.tsv").read(); assert "tiem.gio_mo\t" in f and "tu.nghe\t" in f and f.count("key\t")==1, f
i=open("mkt/series/library/INDEX.md").read(); h=i.index("## Hình riêng theo tập"); l=i.index("## Loại")
assert h < i.index("### F-002") < i.index("### F-003") < l and i.index("| ep3_tu-1.png | 1 | sai tay |") > l, i'
t "notes đổi MERGED: <ngày giờ>; in đề nghị CHARACTERS/ĐỀ NGHỊ" bash -c 'head -1 "$0" | grep -Eq "^MERGED: [0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}$" && head -1 "$1" | grep -Eq "^MERGED: [0-9]{4}-" && grep -q "bối cảnh tiệm sách ban đêm" merge1.err && grep -q "sợ bóng tối" merge1.err' "$N2" "$N3"
H1=$(sha mkt/series/CONTINUITY.md mkt/series/FACTS.tsv mkt/series/library/INDEX.md mkt/series/COST.md $N2 $N3)
$SP merge --mkt mkt $N2 $N3 >merge2.json 2>"$T/last.log"
H2=$(sha mkt/series/CONTINUITY.md mkt/series/FACTS.tsv mkt/series/library/INDEX.md mkt/series/COST.md $N2 $N3)
t "merge chạy lại: không đổi file nào (sha1), báo bỏ qua 2 notes đã merge" bash -c '[ "$0" = "$1" ] && python3 -c "import json; j=json.load(open(\"merge2.json\")); assert len(j[\"skipped\"])==2 and not j[\"merged\"] and not j[\"changed\"], j"' "$H1" "$H2"

echo "== 7. cost add / month / check"
$SP init --mkt c/mkt --title "Phim thử" --hashtag phimthu --sign "AppThử" --app-names "AppThử" --accent "#2255CC" >/dev/null 2>&1
printf 'STATUS: RUNNING\nIMG_BUDGET_MONTH: 5000           (₫/tháng)\n' > c/mkt/STATE.md
$SP new --mkt c/mkt --n 4 --slug bon --title "Bốn" >/dev/null 2>&1; CN=c/mkt/videos/F-004-bon/SERIES-NOTES.md
$SP cost --mkt c/mkt add --notes $CN --kind img_batch --n 2 --what "2 hình mới ep4_a, ep4_b (batch x…)" >ca.json 2>"$T/last.log"
$SP cost --mkt c/mkt add --notes $CN --kind tts --n 7 --what "lồng tiếng 7 câu" >/dev/null 2>&1
t "cost add: tạo notes khung (MERGED: no), dòng COST đơn giá từ SERIES.json" bash -c 'head -1 "$0" | grep -qx "MERGED: no" && grep -q "^# F-004 → sổ phim" "$0" && grep -Eq "^\| [0-9-]+ [0-9:]+ \| 2 hình mới ep4_a, ep4_b \(batch x…\) \| img_batch \| 2 \| 1000 \| 2000 \|$" "$0" && grep -Eq "\| tts \| 7 \| 100 \| 700 \|$" "$0"' "$CN"
MON=$(date +%Y-%m)
$SP cost --mkt c/mkt month --month "$MON" >cm.json 2>"$T/last.log"
t "cost month: pending_img tính notes chưa merge, trần từ STATE" python3 -c 'import json,sys; j=json.load(open("cm.json"))
assert j=={"month": sys.argv[1], "img": 0, "tts": 0, "pending_img": 2000, "budget": 5000, "left": 3000, "over": False}, j' "$MON"
rc_is 0 "cost check --img 3 (2000 + 3000 = trần) → exit 0" $SP cost --mkt c/mkt check --img 3
rc_is 5 "cost check --img 4 (vượt trần 5000) → exit 5" $SP cost --mkt c/mkt check --img 4
rc_is 5 "cost check --img 2 --kind img_std (2000 + 4000) → exit 5" $SP cost --mkt c/mkt check --img 2 --kind img_std
rc_is 2 "cost add --kind sai → exit 2" $SP cost --mkt c/mkt add --notes $CN --kind photo --n 1 --what x

echo "== 8. jobs.py (luật refs, Cấm vẽ)"
L=mkt/series/library; JP="python3 $S/library/jobs.py"
"$PYV" -c 'from PIL import Image
for n,c in (("aa_ref",(200,200,200)),("bb_ref",(120,120,120)),("room",(90,90,90))): Image.new("RGB",(64,64),c).save("mkt/series/library/refs/%s.jpg"%n)' 2>"$T/last.log" || python3 -c 'open("mkt/series/library/refs/aa_ref.jpg","wb").write(b"\xff\xd8\xff"); open("mkt/series/library/refs/bb_ref.jpg","wb").write(b"\xff\xd8\xff"); open("mkt/series/library/refs/room.jpg","wb").write(b"\xff\xd8\xff")'
$JP add --lib $L --jobs jobs-F-002.json --name ep2_door --kind char --chars aa --aspect 3:4 --pose "Waist-up, opening a wooden door, surprised." >j1.json 2>"$T/last.log"
t "char aa: prompt = Prompt khoá + pose + nền xanh, refs = Refs: của aa" python3 -c 'import json
j=json.load(open("mkt/series/library/jobs-F-002.json")); assert j==[{"name":"ep2_door","aspect":"3:4","refs":["aa_ref"],"kind":"char","chars":["aa"]}], j
p=open("mkt/series/library/prompts/ep2_door.txt").read(); assert p.startswith("An, the SAME woman") and "opening a wooden door" in p and "#00FF00" in p, p'
rc_is 2 "char aa với ref của bb → exit 2" $JP add --lib $L --jobs jobs-F-002.json --name ep2_x --kind char --chars aa --refs bb_ref --aspect 3:4 --pose "Standing."
rc_is 2 "char aa với ref bối cảnh → exit 2" $JP add --lib $L --jobs jobs-F-002.json --name ep2_x --kind char --chars aa --refs room --aspect 3:4 --pose "Standing."
rc_is 2 "bg với ref nhân vật → exit 2" $JP add --lib $L --jobs jobs-F-002.json --name ep2_bg --kind bg --refs aa_ref --aspect 9:16 --pose "The shop at night."
rc_is 0 "bg với ref bối cảnh → ok" $JP add --lib $L --jobs jobs-F-002.json --name ep2_bg --kind bg --refs room --aspect 9:16 --pose "The shop at night."
rc_is 0 "duo aa+bb → refs của cả hai" bash -c '$0 add --lib $1 --jobs jobs-F-002.json --name ep2_duo --kind duo --chars aa,bb --aspect 4:3 --pose "Both laughing." >/dev/null && grep -q "\"refs\": \[\"aa_ref\", \"bb_ref\"\]" <(python3 -c "import json; print(json.dumps([j for j in json.load(open(\"$1/jobs-F-002.json\")) if j[\"name\"]==\"ep2_duo\"][0]))")' "$JP" "$L"
rc_is 2 "prompt chứa cụm Cấm vẽ (long hair của aa) → exit 2" $JP add --lib $L --jobs jobs-F-002.json --name ep2_hair --kind char --chars aa --aspect 3:4 --pose "Her long hair blowing in the wind."
rc_is 2 "char cần đúng 1 nhân vật (--chars aa,bb) → exit 2" $JP add --lib $L --jobs jobs-F-002.json --name ep2_y --kind char --chars aa,bb --aspect 3:4 --pose "x"
t "jobs.py list in danh sách" bash -c '$0 list --lib $1 --jobs jobs-F-002.json | grep -q "^ep2_door .*chars=aa refs=aa_ref"' "$JP" "$L"
python3 -c 'import sys; p=sys.argv[1]; s=open(p).read(); open(p,"w").write(s.replace("- glasses\n","- glasses\n- wooden door\n"))' mkt/series/characters/aa.md
rc_is 6 "check: prompt ảnh mới của tập chứa Cấm vẽ → P1" $SP check $E --script
python3 -c 'import sys; p=sys.argv[1]; s=open(p).read(); open(p,"w").write(s.replace("- wooden door\n",""))' mkt/series/characters/aa.md

echo "== 9. batch.py (API giả: submit/poll/fetch/reject, COST vào notes, chặn sinh lại, trần ảnh)"
python3 "$HERE/mock_gemini.py" "$T/port" & MOCK_PID=$!
for _ in $(seq 1 50); do [ -s "$T/port" ] && break; sleep 0.1; done
export IZI_GEMINI_BASE="http://127.0.0.1:$(cat "$T/port")"
BP="python3 $S/library/batch.py"; BA="--lib $L --jobs jobs-F-002.json --state batch-F-002.json"
rm -f $N2; NOTES=$E/SERIES-NOTES.md
rc_is 3 "submit không có khoá → exit 3" $BP submit ep2_door $BA --notes $NOTES
rc_is 2 "submit thiếu --notes → exit 2" env GEMINI_API_KEY=test-gemini-key $BP submit ep2_door $BA
export GEMINI_API_KEY=test-gemini-key
$BP submit ep2_door $BA --notes $NOTES >b1.json 2>"$T/last.log"; rc=$?
t "submit (batch): gửi 1 request, lịch sử batch-F-002.json, dòng COST img_batch vào notes" bash -c '[ '"$rc"' = 0 ] && grep -q "^BATCH batches/b1 ep2_door$" "$0.log" && python3 -c "import json; h=json.load(open(\"mkt/series/library/batch-F-002.json\")); assert len(h)==1 and h[0][\"jobs\"]==[\"ep2_door\"] and h[0][\"name\"]==\"batches/b1\", h" && grep -Eq "\| 1 hình mới ep2_door \(batch b1…\) \| img_batch \| 1 \| 1000 \| 1000 \|$" "$1"' "$T/port" "$NOTES"
t "poll + fetch: lưu raw/ep2_door.png" bash -c '$0 poll $1 | grep -q "state: BATCH_STATE_SUCCEEDED" && $0 fetch $1 | grep -q "saved 1 failed 0" && [ -s mkt/series/library/raw/ep2_door.png ]' "$BP" "$BA"
$BP reject ep2_door "sai tay" $BA --notes $NOTES >r1.json 2>"$T/last.log"
t "reject: raw → rejected/ep2_door-1.png, dòng bảng Loại trong notes" bash -c '[ ! -e mkt/series/library/raw/ep2_door.png ] && [ -s mkt/series/library/rejected/ep2_door-1.png ] && grep -q "^### Loại$" "$0" && grep -q "^| ep2_door-1.png | 1 | sai tay |$" "$0"' "$NOTES"
for k in 2 3; do $BP submit ep2_door $BA --notes $NOTES >/dev/null 2>&1 && $BP fetch $BA >/dev/null 2>&1 && $BP reject ep2_door "lần $k hỏng" $BA --notes $NOTES >/dev/null 2>&1; done
rc_is 7 "tên đã sinh 3 lần (1 + max_regen) → exit 7" $BP submit ep2_door $BA --notes $NOTES
t "sau 3 lần: 3 bản trong rejected/, notes có 3 dòng COST img_batch" bash -c '[ $(ls mkt/series/library/rejected/ep2_door-*.png | wc -l) -eq 3 ] && [ $(grep -c "| img_batch |" "$0") -eq 3 ]' "$NOTES"
printf 'IMG_BUDGET_MONTH: 500\n' > mkt/STATE.md
rc_is 5 "submit vượt trần IMG_BUDGET_MONTH → exit 5 (không gửi)" $BP submit ep2_bg $BA --notes $NOTES
rm mkt/STATE.md
$BP submit ep2_bg $BA --notes $NOTES --mode std >b2.json 2>"$T/last.log"; rc=$?
t "--mode std: generateContent thường, lưu raw/ ngay, COST img_std" bash -c '[ '"$rc"' = 0 ] && [ -s mkt/series/library/raw/ep2_bg.png ] && grep -q "^STD " "$0.log" && grep -Eq "\| img_std \| 1 \| 2000 \| 2000 \|$" "$1"' "$T/port" "$NOTES"
t "không lộ khoá trong output" bash -c '! grep -rq "test-gemini-key" b1.json b2.json r1.json'
kill $MOCK_PID 2>/dev/null; wait $MOCK_PID 2>/dev/null; MOCK_PID=""; unset IZI_GEMINI_BASE GEMINI_API_KEY

echo "== status"
mkdir -p mkt/series/weeks && printf '# WK-01\nSTATUS: approved\nCasting: none\n' > mkt/series/weeks/WK-01.md && printf '# WK-02\nSTATUS: review\nCasting: dd (chờ)\n' > mkt/series/weeks/WK-02.md
cat > mkt/POSTS.md <<'EOF'
| ID | Kênh | Định dạng | Chủ đề | Giai đoạn | Tuần | Status | Đăng lúc | Link | UTM | needs_human |
|---|---|---|---|---|---|---|---|---|---|---|
| F-001 | phim | phim S1E1 | Mở màn | pre | WK-01 | published | 2026-12-13 20:00 | tiktok:x | utm_campaign=phim | no |
| F-002 | phim | phim S1E2 | Thử | pre | WK-01 | approved | 2026-12-20 20:00 | | utm_campaign=phim | yes |
EOF
cat > mkt/CHANNELS.md <<'EOF'
| Vai | Kênh | Tài khoản | Nhịp | Giờ đăng | Đăng qua | Trạng thái | Kiểm lúc |
|---|---|---|---|---|---|---|---|
| video | tiktok | @a | 7/tuần | 20:00 | Post for Me | đã nối (spc_1) | 2026-12-06 |
| video | youtube | @a | 7/tuần | 20:00 | Post for Me | chờ nối | 2026-12-06 |
| hội thoại | threads | @a | 1/ngày | 08:00 | Post for Me | đã nối (spc_2) | 2026-12-06 |
EOF
printf 'SERIES_SLOT: 20:00\nSERIES_WEEK: WK-01\nSERIES_HUMAN_UNTIL: WK-02\n' > mkt/STATE.md
python3 -c 'import json; p="mkt/videos/F-002-thu/render.json"; r=json.load(open(p)); r["tts"]["fallback_lines"]=["b1"]; json.dump(r,open(p,"w"))'
$SP status --mkt mkt --json >st.json 2>"$T/last.log"
t "status: last_aired, scripted/built, buffer, wk, casting_pending, fallback_lines, channels_video, cost" python3 -c 'import json; j=json.load(open("st.json"))
assert j["series"]=="Phim thử" and j["slot"]=="20:00" and j["tz"]=="Asia/Ho_Chi_Minh" and j["last_aired"]==1, j
assert j["scripted"]==[2,3] and j["built"]==[2] and j["approved_unaired"]==[2] and j["buffer"]==1 and j["scripted_ahead"]==2, j
assert j["next_air"]["n"]==2 and j["next_air"]["at"].startswith("2026-12-20T20:00") and j["unbuilt_next"]==[3], j
assert j["wk"]=={"current":"WK-01","pending":["WK-02"],"human_until":"WK-02"} and j["casting_pending"]==["dd"], j
assert j["fallback_lines"]=={"F-002":["b1"]} and j["channels_video"]==1 and set(j["cost"])=={"img","budget","left"} and j["cost"]["budget"]==300000, j'

echo "== voice.sh (tts.py của plugin + API giả của video/tests)"
V="$(dirname "$S")/video"
mkdir -p mock2 && ffmpeg -v error -y -f lavfi -i "sine=f=300:d=1" -ac 1 -b:a 64k mock2/v.mp3 && cp mock2/v.mp3 mock2/v.mp4
python3 "$V/tests/mock_api.py" "$T/port2" "$T/mock2/v.mp3" "$T/mock2/v.mp4" & MOCK_PID=$!
for _ in $(seq 1 50); do [ -s "$T/port2" ] && break; sleep 0.1; done
VS="env TTS=$V/tts.py SERIES_PY=$S/series.py IZI_GEMINI_BASE=http://127.0.0.1:$(cat "$T/port2") GEMINI_API_KEY=test-gemini-key IZI_TTS_DISABLE=edge"
rm -f $E/voice/a1.wav $E/voice/b1.wav $E/voice/models.json; mkdir -p mkt/videos/F-001-mo/voice
ffmpeg -v error -y -f lavfi -i "sine=f=200:d=0.8" -ar 48000 -ac 1 mkt/videos/F-001-mo/voice/x9.wav && echo '{"x9": "gemini-3.8-flash-tts"}' > mkt/videos/F-001-mo/voice/models.json
cp $E/voice/lines.tsv lines.keep && printf 'r1\tbb\tPuck\treuse:F-001/voice/x9.wav\n' >> $E/voice/lines.tsv
$VS sh $E/tools/voice.sh >voice1.log 2>&1; rc=$?
cp voice1.log "$T/last.log"
t "voice.sh: đọc a1/b1 bằng model của series (thẻ inline, không --style), chép câu reuse:, ghi voice/models.json" bash -c '[ '"$rc"' = 0 ] && [ -s "$0/voice/a1.wav" ] && [ -s "$0/voice/b1.wav" ] && cmp -s "$0/voice/r1.wav" mkt/videos/F-001-mo/voice/x9.wav && python3 -c "import json; m=json.load(open(\"$0/voice/models.json\")); assert m=={\"a1\":\"gemini-3.8-flash-tts\",\"b1\":\"gemini-3.8-flash-tts\",\"r1\":\"gemini-3.8-flash-tts\"}, m" && ! grep -q "Say in a" "$1" && grep -q "\"text\": \"\[warm\] Hôm nay" "$1"' "$E" "$T/port2.bodies"
t "voice.sh: một dòng COST tts (2 câu mới, không tính câu reuse) vào SERIES-NOTES.md" bash -c 'grep -Eq "\| lồng tiếng 2 câu \(gemini-3.8-flash-tts\) \| tts \| 2 \| 100 \| 200 \|$" "$0"' "$NOTES"
cp $E/episode.json ep.keep
epset() { python3 -c 'import json,sys; p=sys.argv[1]; e=json.load(open(p)); exec(sys.argv[2]); json.dump(e,open(p,"w"),ensure_ascii=False,indent=1)' $E/episode.json "$1"; }
rm -f $E/voice/a1.wav $E/voice/b1.wav $E/voice/models.json; epset "e['air']='$SOON'"
FALLBACK=1 $VS GEMINI_TTS_DAILY_LIMIT=1 IZI_CACHE_DIR="$T/cache-q" sh $E/tools/voice.sh >voice2.log 2>&1; rc=$?
cp voice2.log "$T/last.log"
t "voice.sh: tập sắp lên sóng → FALLBACK=1 bị bỏ; hết hạn mức (tts exit 4) → dừng, in TTS_QUOTA, exit 4" bash -c '[ '"$rc"' = 4 ] && grep -q "FALLBACK=1 ignored" voice2.log && grep -Eq "^TTS_QUOTA: gemini-3.8-flash-tts 0/1 mở lại [0-9]{2}:[0-9]{2}$" voice2.log && [ -s "$0/voice/a1.wav" ] && [ ! -e "$0/voice/b1.wav" ]' "$E"
rm -f $E/voice/a1.wav $E/voice/models.json; epset "e['air']='$LATER'; e['series']['tts']['fallback_model']='ok-model'"
FALLBACK=1 $VS GEMINI_TTS_DAILY_LIMIT=1 IZI_CACHE_DIR="$T/cache-q2" sh $E/tools/voice.sh >voice3.log 2>&1; rc=$?
cp voice3.log "$T/last.log"
t "voice.sh: tập đệm (≥ 2 ngày) + FALLBACK=1 → câu hết hạn mức đọc bằng model phụ, ghi vào models.json" bash -c '[ '"$rc"' = 0 ] && ! grep -q "ignored" voice3.log && python3 -c "import json; m=json.load(open(\"$0/voice/models.json\")); assert m[\"a1\"]==\"gemini-3.8-flash-tts\" and m[\"b1\"]==\"ok-model\", m"' "$E"
cp ep.keep $E/episode.json
kill $MOCK_PID 2>/dev/null; wait $MOCK_PID 2>/dev/null; MOCK_PID=""
cp lines.keep $E/voice/lines.tsv; rm -f $E/voice/r1.wav

if "$PYV" -c "import numpy, PIL" 2>/dev/null; then
  "$PYV" -c 'from PIL import Image, ImageDraw
im=Image.new("RGB",(200,300),(0,255,0)); d=ImageDraw.Draw(im); d.rectangle([60,40,140,260],fill=(120,120,120),outline=(0,0,0),width=4); im.save("mkt/series/library/raw/cc_test.png")'
  t "cutout.py --lib: nền xanh → PNG trong suốt, cắt sát hình + 8 px" bash -c '"$0" "$1/library/cutout.py" --lib mkt/series/library cc_test >/dev/null && "$0" -c "from PIL import Image; im=Image.open(\"mkt/series/library/cut/cc_test.png\"); assert im.mode==\"RGBA\" and im.size[0] < 110 and im.getpixel((0,0))[3]==0 and im.getpixel((im.size[0]//2, im.size[1]//2))[3]==255, (im.size, im.getpixel((0,0)))"' "$PYV" "$S"
else skp "cutout.py — không có numpy/Pillow"; fi

echo "== 10. render QUICK=1 tập mẫu của template (cần lemo-opuscar)"
if [ -f "$LIBD/core/render/video.mjs" ] && [ -x "$LIBD/.venv/bin/python" ] && command -v node >/dev/null && command -v ffmpeg >/dev/null; then
  rm -rf $E/img/* $E/out/* $E/voice/models.json
  "$LIBD/.venv/bin/python" - <<'PY'
from PIL import Image, ImageDraw
raw = 'mkt/series/library/raw'
im = Image.new('RGB', (768, 1376), (235, 235, 235)); d = ImageDraw.Draw(im)
for i in range(-400, 1376, 40): d.line([(0, i), (768, i + 300)], fill=(70, 70, 70), width=4)
d.rectangle([110, 700, 660, 1100], fill=(150, 150, 150), outline=(0, 0, 0), width=8); im.save(f'{raw}/bg_room.png')
for n, c in (('aa_normal', (205, 205, 205)), ('bb_normal', (125, 125, 125))):
    im = Image.new('RGB', (768, 1024), (0, 255, 0)); d = ImageDraw.Draw(im)
    d.ellipse([234, 80, 534, 400], fill=c, outline=(0, 0, 0), width=10); d.rectangle([184, 400, 584, 1024], fill=c, outline=(0, 0, 0), width=10)
    d.rectangle([300, 520, 468, 610], fill=(255, 0, 0)); im.save(f'{raw}/{n}.png')
PY
  for i in a1 b1; do ffmpeg -v error -y -f lavfi -i "sine=f=300:d=1.5" -af "volume=0.6" -ar 48000 -ac 1 $E/voice/$i.wav; done
  t0=$(date +%s)
  (cd "$T" && QUICK=1 FONTS_OFFLINE=1 WORKERS=2 sh $E/build.sh) >build.log 2>&1; rc=$?
  echo "   ($(( $(date +%s) - t0 ))s, exit $rc)"
  cp build.log "$T/last.log"
  t "QUICK=1 sh build.sh → exit 0, readcheck ok" bash -c '[ '"$rc"' = 0 ] && grep -q "^readcheck ok" build.log && ! grep -q "^BAD" "$0/out/readcheck.txt"' "$E"
  t "episode.mp4 540×960 H.264 yuv420p + AAC 48 kHz" python3 -c 'import json,subprocess,sys
j=json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,codec_name,width,height,pix_fmt,sample_rate","-of","json",sys.argv[1]+"/episode.mp4"],capture_output=True,text=True).stdout)
v=[s for s in j["streams"] if s["codec_type"]=="video"][0]; a=[s for s in j["streams"] if s["codec_type"]=="audio"][0]
assert (v["width"],v["height"],v["codec_name"],v["pix_fmt"])==(540,960,"h264","yuv420p") and a["codec_name"]=="aac" and a["sample_rate"]=="48000", j' "$E"
  t "luồng audio có tiếng (max_volume > −40 dB)" bash -c 'mv=$(ffmpeg -hide_banner -i "$0/episode.mp4" -af volumedetect -f null - 2>&1 | sed -n "s/.*max_volume: \(-*[0-9.]*\) dB.*/\1/p"); python3 -c "import sys; assert float(sys.argv[1]) > -40, sys.argv[1]" "$mv"' "$E"
  t "contact.jpg (7 cột × 300 px), poster.jpg, subtitles.srt có lời + tên nhân vật" bash -c 'python3 -c "from PIL import Image; im=Image.open(\"$0/contact.jpg\"); assert im.width==2100, im.size" 2>/dev/null || "$1" -c "from PIL import Image; im=Image.open(\"$0/contact.jpg\"); assert im.width==2100, im.size"; [ -s "$0/poster.jpg" ] && grep -q "Cô An: Hôm nay trời đẹp quá." "$0/subtitles.srt"' "$E" "$LIBD/.venv/bin/python"
  t "render.json đủ khoá §4.10, flags không có no_audio, recap/black/stamp đúng beats" python3 -c 'import json,sys; r=json.load(open(sys.argv[1]+"/render.json")); b=json.load(open(sys.argv[1]+"/beats.json"))
for k in ("kind","id","series","n","lang","size","fps","duration","lufs","has_audio","silent_lines","readcheck","stt","tts","recap","cliff_t","black","stamp_t","images","missing_glyphs","ai_generated","flags"): assert k in r, k
assert r["kind"]=="episode" and r["id"]=="F-002" and r["size"]==[540,960] and r["has_audio"] is True and "no_audio" not in r["flags"], r
assert r["readcheck"]=="ok" and r["silent_lines"]==[] and r["recap"]==b["recap"] and r["black"]==b["black"] and r["stamp_t"]==b["stamp_t"] and r["ai_generated"] is True, r
assert set(r["flags"]) <= {"over_60s","no_audio","silent_line","readcheck_fail","stt_miss","tts_fallback","edge_tts","missing_glyph","no_recap","no_black","no_stamp","new_images>3"}, r["flags"]
assert r["images"]["library"]==["bg_room","aa_normal","bb_normal"] and abs(r["duration"]-b["dur"])<0.3 and abs(r["lufs"]+14)<1.5, r' "$E"
  rc_is 6 "check đủ trên bản QUICK → P8 (kích thước 540×960 ≠ 1080×1920)" $SP check $E
else
  skp "render QUICK=1 — thiếu lemo-opuscar ($LIBD) / node / ffmpeg"
fi

echo
echo "PASS $pass/$n$([ $skip -gt 0 ] && echo " (SKIP $skip)")"
[ $fail -eq 0 ]
