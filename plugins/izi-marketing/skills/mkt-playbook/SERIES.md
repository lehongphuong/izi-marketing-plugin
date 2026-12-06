# SERIES — phim manga nhiều tập (chế độ `SERIES: on`)

Sổ tay cho `showrunner` (viết, casting, giữ sổ), `director` (dựng một tập), và cho localizer, reviewer, publisher, analyst, điều phối khi app chạy chế độ phim. Đây là nguồn chuẩn về tên file, định dạng và lệnh engine. Thang chấm tập phim, P1–P8 và cách chấm dàn tuần nằm ở REVIEW.md.

---

## 1. Phim là gì và vì sao

Video chính trên kênh MXH của mỗi app là **một tập phim manga lồng tiếng mỗi ngày**, khổ dọc 1080×1920, 38–46 s (trần 60 s). Phim có cốt truyện nối tiếp và khung drama kiểu phim ngắn dọc: hook 2 s là hồi tưởng tập trước, cliffhanger bắt buộc. Quyết định của anh Phương (2026-12-06):
- Hình vẽ theo kiểu **kho hình**: vẽ kho nhân vật và bối cảnh bằng Gemini image một lần, mỗi tập ghép bằng code, thêm tối đa 3 hình mới.
- Giọng là **Gemini TTS**, mỗi nhân vật một giọng khoá trong hồ sơ. Không dùng edge-tts/Microsoft.
- Chia model: `showrunner` Opus viết, `director` Sonnet dựng, `publisher` Haiku đăng, `reviewer` Sonnet chấm hằng ngày và Opus khi đóng tuần.
- **Giờ đăng mặc định 20:00 giờ địa phương** (`SERIES_SLOT`), mọi kênh video cùng lúc, cùng file. Đây là ngoại lệ có chủ ý của luật "lệch giờ / biến thể hook" (CHANNELS.md). Analyst đề xuất đổi giờ sau tuần 1.
- **Cổng duyệt**: tuần phim 1–2 (tới `SERIES_HUMAN_UNTIL`, mặc định `WK-02`) anh duyệt cả dàn lẫn từng tập. Từ tuần phim 3: CEO duyệt dàn (dưới công ty) hoặc tự duyệt khi reviewer ≥80 (chạy riêng); tập đạt reviewer ≥80 thì tự đăng. Mùa mới luôn chờ anh. Anh `/mkt reject` được bất cứ lúc nào.
- Tiền ảnh Gemini được chi, nhưng ghi đủ `COST.md` và có **trần tháng** `IMG_BUDGET_MONTH`.
- `make-reel` vẫn giữ, chỉ cho store, landing và quay màn hình app. Khi `SERIES: on`, make-reel **không** lên kênh video MXH.
- Một app một series. Phim là giải trí: **không tên app, không quảng cáo, không demo, không CTA trong thân phim và caption**. Thương hiệu chỉ ở con dấu cuối. Tên app và link store chỉ ở bình luận đầu và bio.

## 2. Cấu trúc `mkt/series/` và ai ghi gì

```
mkt/series/
  SERIES.json            máy đọc: tên phim, màu, font, nhãn, TTS, ảnh, đơn giá
  BIBLE.md               sổ gốc (6 mục, có luật drama §3b)
  SEASON-<s>.md          mâu thuẫn mùa, tuyến ngầm, dàn tập của mùa
  weeks/WK-<nn>.md       dàn tuần, 7 tập (đơn vị để duyệt)
  characters/<id>.md     hồ sơ nhân vật (ngoại hình, trang phục khoá, prompt khoá, Cấm vẽ, giọng)
  CONTINUITY.md          sự thật đã lên phim, theo tập
  FACTS.tsv              bản máy đọc của sự thật dễ bị nói ngược (regex cấm)
  COST.md                mọi lần gọi ảnh + TTS có tính phí, bảng theo tháng
  library/               kho hình: INDEX.md, raw/, cut/, refs/, prompts/ (+ _suffix.txt), rejected/, jobs-<tag>.json, batch-<tag>.json
  casting/<id>-NOTES.md  ghi chú casting chờ merge (cùng định dạng SERIES-NOTES, không có mục CONTINUITY)
  voice-cast/            bản thử giọng <id>_<giọng>_<k>.wav
  archive/               bản cũ của BIBLE, SEASON
  .lock                  khoá của series.py merge (gitignore)
```
Kho `library/raw|cut|refs` **giữ trong git** (tài sản đã trả tiền).

| File | Ai ghi |
|---|---|
| `SERIES.json`, `BIBLE.md`, `SEASON-<s>.md`, `weeks/`, `characters/` | `showrunner` (và `series.py init` lúc tạo khung) |
| `CONTINUITY.md`, `FACTS.tsv`, `library/INDEX.md`, `COST.md` | **chỉ** `series.py merge` (khoá `mkt/series/.lock`), nguồn là `SERIES-NOTES.md` của tập và `casting/<id>-NOTES.md` |
| `library/raw|cut|refs|prompts|rejected`, `jobs-*.json`, `batch-*.json` | `batch.py` / `jobs.py` / `cutout.py` (do showrunner hoặc director gọi; mỗi tập dùng `<tag>` riêng) |
| `voice-cast/` | showrunner (thử giọng lúc casting) |

Nhờ vậy `CONTINUITY.md` chỉ chứa sự thật của tập đã được reviewer duyệt, và hai tập dựng song song không đè nhau.

## 3. Định dạng sổ phim

### 3.1 `SERIES.json` (`series.py init` tạo, showrunner sửa)
```json
{"version": 1,
 "title": "Chuyện làm ca", "title_upper": "CHUYỆN LÀM CA", "hashtag": "chuyenlamca",
 "sign": "Vào Ca", "app_names": ["Vào Ca", "Vao Ca", "vaoca"],
 "lang": "vi", "country": "vn", "style": "manga-panels", "size": [1080, 1920], "fps": 24,
 "colors": {"paper": "#F3F0E8", "ink": "#121212", "accent": "#0B8A3E", "source_accent": "red"},
 "fonts": {"balloon": "Noto Serif:wght@900", "heavy": "Be Vietnam Pro:wght@900", "sfx": "Dela Gothic One",
           "label": "Barlow Condensed:ital,wght@1,800", "hand": "Patrick Hand"},
 "labels": {"corner": "{TITLE} · TẬP {n}", "recap": "TẬP {n}", "stamp": "{TITLE}|#{n}", "next": "Tập {n} · {title}", "flashback": "{k} NĂM TRƯỚC"},
 "readcheck": {"latin_cps": 17, "cjk_cps": 4.5, "pad": 0.8, "min": 1.5},
 "tts": {"engine": "gemini", "model": "gemini-3.8-flash-tts", "fallback_model": "gemini-3.1-flash-tts-preview", "daily_limit": 100},
 "image": {"model": "gemini-3.1-flash-image", "max_new_per_episode": 3, "max_regen": 2},
 "cost": {"currency": "VND", "img_batch": 1000, "img_std": 2000, "tts_line": 100},
 "episode": {"min_s": 30, "target_s": [38, 46], "max_s": 60}}
```
Mặc định theo ngôn ngữ (`series.py init --lang`):

| lang | fonts (balloon · heavy · sfx · label · hand) | labels (corner · recap · next · flashback) | readcheck |
|---|---|---|---|
| vi | Noto Serif 900 · Be Vietnam Pro 900 · Dela Gothic One · Barlow Condensed 800i · Patrick Hand | `{TITLE} · TẬP {n}` · `TẬP {n}` · `Tập {n} · {title}` · `{k} NĂM TRƯỚC` | latin 17 |
| ko | Noto Serif KR 900 · Black Han Sans · Black Han Sans · Noto Sans KR 900 · Gaegu | `{TITLE} · {n}화` · `{n}화` · `{n}화 · {title}` · `{k}년 전` | cjk 7 |
| ja | Noto Serif JP 900 · Dela Gothic One · Dela Gothic One · Noto Sans JP 900 · Yomogi | `{TITLE} · 第{n}話` · `第{n}話` · `第{n}話 · {title}` · `{k}年前` | cjk 6 |

`stamp` mọi ngôn ngữ: `{TITLE}|#{n}`. `accent`, `title`, `sign`, `app_names`, `hashtag` không có mặc định. `style` ở 0.5.0 chỉ nhận `manga-panels`.

### 3.2 `BIBLE.md` (showrunner)
Mục bắt buộc, đúng thứ tự:
1. **Một câu.**
2. **Thế giới**: bối cảnh; bảng nhân vật `| Nhân vật | Vai | Từ tập | Hồ sơ | Giọng |`; đối thủ hư cấu (không giống thương hiệu thật); vật thiêng; đồ vật hay quay lại.
3. **Giọng phim.**
3b. **Luật drama**, đủ 8 luật, chỉ đổi phần riêng của phim:
   1. ~70% hài / 30% drama tính trên cả mùa (tập ấm tới 45%). Tập nào cũng có ≥2 gag tự buồn cười khi xem lẻ.
   2. Hook 2 s là hồi tưởng tập trước: nhãn `TẬP n−1`, khung đen viền mềm, 1–2 s, đúng một hình cliffhanger tập trước + hộp dẫn ≤6 chữ, có thể kèm câu thoại cũ. Tới 2,0 s có âm thanh lạ hoặc câu mới.
   3. Cliffhanger bắt buộc: câu hỏi bỏ ngỏ có rủi ro thật, cắt ngay lúc căng, rồi 0,4 s đen lặng, rồi con dấu. Câu hỏi được trả trong hồi tưởng tập sau.
   4. Phản diện lịch sự, thắng bằng tiền/tin đồn, **thua vì bằng chứng**. Không đánh, không doạ, không chửi, không ai bị nhục mạ.
   5. Giải quyết bằng minh bạch, nói qua chuyện, không khẩu hiệu, không hiện app.
   6. Không bạo lực, không sến; **khóc thật ≤2 s** một lần.
   7. Hình drama có ngữ pháp riêng (nền đen, ánh sáng gắt, không SFX chữ hài, nhạc tắt hoặc một nốt pad). Chuyển hài–drama ≤3 lần một tập.
   8. Bí mật nào cũng có vật chứng vẽ được.
4. **Luật cứng**: không tên app, không quảng cáo, không demo app, không CTA trong thân phim; thương hiệu chỉ ở con dấu cuối; một màu điểm; nhân vật đúng người nước đó; trang phục khoá; chữ đủ dấu; gắn nhãn AI.
5. **Cách làm một tập.**
6. **Khung cố định**: nhãn góc frame 0, hồi tưởng 0–2 s, khung cliffhanger, đen 0,4 s, con dấu + chữ ký + dòng `Tập n+1 · <tên>`, câu cửa miệng.

### 3.3 `SEASON-<s>.md` (showrunner)
Mâu thuẫn mùa (một câu); tuyến ngầm đánh số (mỗi tuyến ghi tập gieo, tập lộ); bảng dàn tập:
```
| # | Tên | Giọng (hài/ấm/drama) | Tình huống hài | Cú drama | Cliffhanger | Ai xuất hiện | Hình mới (≤3) |
```
Tập đã lên phim đánh dấu ✅. Nên có bảng nhịp mùa (hài/drama từng tập, các đỉnh drama, tập thở giữa hai đỉnh). Mùa mới (`SEASON-<s+1>.md`) luôn qua anh duyệt.

### 3.4 `weeks/WK-<nn>.md` (showrunner; đơn vị để duyệt)
WK-01 là tập 1–7, WK-02 là tập 8–14, cứ 7 tập một dàn, đánh số liên tục qua các mùa.
```
# WK-02 · Chuyện làm ca · Tập 8–14 (Mùa 1)
STATUS: draft | review | approved | changes
Duyệt: — | anh 2026-12-08 | CEO D-37 2026-12-21 | auto 2026-12-28
Cổng: anh (WK ≤ SERIES_HUMAN_UNTIL) | CEO | auto · Mùa mới kèm theo: none | SEASON-2 (anh)
Lịch dự kiến: 8 → 2026-12-14 20:00 · … · 14 → 2026-12-20 20:00
Casting: none | <id> (xong | chờ)
Chi ảnh dự kiến: ₫<x> (<k> hình mới) · tháng <m> đã chi ₫<y> / trần ₫<z>
| Tập | F-ID | Tên | Giọng | Hook 2s | Gag tự đứng | Cliffhanger | Nhân vật | Hình mới |
## Đổi so với dàn mùa
## Theo số liệu tuần trước (WEEKLY_REPORT ## Phim)
Điểm reviewer: reviews/WK-02.md (<điểm>)
```

### 3.5 `characters/<id>.md` (showrunner) — khuôn đủ
`<id>` khớp `^[a-z][a-z0-9]{1,15}$`.
````
# Chị Thu — chủ quán Cà Phê Hẻm Bảy
ID: thu · Từ tập: 1 · Giọng: gemini/Aoede · Thẻ mặc định: [warm, teasing]
Refs: library/refs/thu_ref.jpg, library/refs/thu_full.jpg
## Ngoại hình (cố định)
## Trang phục KHOÁ
| Món | Mô tả |
## Prompt khoá (tiếng Anh — chép nguyên vào mọi prompt có nhân vật)
```text
Chi Thu, the SAME woman as in the reference images … LOCKED OUTFIT: …
```
## Cấm vẽ
- tóc dài thả        (mỗi dòng một cụm; check.py so với prompt hình mới — P1)
## Tính cách
## Câu cửa miệng / xưng hô
## Giọng (thử giọng: bảng giọng × Whisper nghe × cao độ × kết luận; thẻ dùng được)
## Biểu cảm trong kho
````
Máy đọc: `series.py check` đọc `ID:`, `Giọng:`, `Refs:`, khối ```text dưới `## Prompt khoá` và các dòng dưới `## Cấm vẽ`. `jobs.py` chép khối Prompt khoá vào mọi prompt có nhân vật đó. Nên có thêm bảng "Dấu hiệu khoá cứng" (dấu nhận diện, bên nào, ghi chú vẽ) cho chi tiết dễ vẽ sai (sẹo bên nào, đồng hồ tay nào).

### 3.6 `CONTINUITY.md` + `FACTS.tsv` (chỉ `series.py merge` ghi)
- `CONTINUITY.md`: mục `## Cố định từ đầu`, rồi mỗi tập một mục `## Tập <n> — "<tên>" (F-xxx, <mốc thời gian>)`, xếp theo số tập.
- `FACTS.tsv`: dòng đầu là header `key	đúng	sai_regex	từ_tập	ghi_chú`, ví dụ:
  ```
  minh.cong_t10	22 công (chia đôi)	\b2[13]\s*công\b.*(chốt|cuối)	1	Tập 1 chốt 22
  khang.watch	mặt số đen	(mặt|dial)[^.]{0,20}(trắng|white)	6	đừng vẽ mặt trắng
  ```
  `sai_regex` là regex Python, không phân biệt hoa thường, áp lên văn bản đã chuẩn hoá NFC. Viết regex hẹp: bắt đúng câu nói ngược, không bắt câu kể lại đúng.

### 3.7 `library/INDEX.md`
- bảng thư mục;
- mỗi nhân vật một mục `## <Tên> (<số>) — tham chiếu <refs>` với bảng `| File | Khung | Biểu cảm / tư thế | Hướng | Ghi chú soát |`. "Hướng" là hướng trong khung hình (trái/phải màn hình). "Ghi chú soát" ghi sinh lại mấy lần, chỗ lệch và cách dùng (vd "luôn cắt ngang ngực", "mặt đồng hồ trắng, đảo bằng code");
- mục `## Bối cảnh`;
- mục `## Hình riêng theo tập` có dòng `### F-xxx`;
- mục `## Loại (rejected/)` dạng `| file | lần | lý do |`.

`merge` thêm dòng vào cuối đúng mục.

### 3.8 `COST.md` (chỉ `series.py merge` và `series.py cost` ghi)
Phần cũ giữ nguyên phía trên dòng `<!-- series.py: bảng tháng bên dưới, đừng sửa tay -->`. Bên dưới là mỗi tháng một mục:
```
## 2026-12
| # | Ngày giờ | Nguồn | Việc | Loại | Số lần | Đơn giá ₫ | Thành tiền ₫ |
| 1 | 2026-12-07 10:02 | F-007 | 2 hình mới ep7_* (batch abc…) | img_batch | 2 | 1000 | 2000 |
| 2 | 2026-12-07 10:20 | F-007 | lồng tiếng 18 câu (gemini-3.8-flash-tts) | tts | 18 | 100 | 1800 |
Ảnh tháng: ₫<a> / trần IMG_BUDGET_MONTH ₫<b> · TTS tháng: ₫<c> · Tổng: ₫<a+c>
```
- `Loại` ∈ {`img_batch`, `img_std`, `tts`}. Lần gọi hỏng mà vẫn tính phí cũng ghi; lần 429 không ghi.
- Số tiền ước theo đơn giá trong `SERIES.json`. Showrunner đối chiếu số dư AI Studio khi có, ghi một dòng `Đối chiếu:` dưới bảng.

### 3.9 `casting/<id>-NOTES.md`, `voice-cast/`, `archive/`
`casting/<id>-NOTES.md` cùng định dạng `SERIES-NOTES.md` (mục 4.8), không có mục CONTINUITY. Ngoài nhân vật còn dùng cho hai việc của showrunner: `casting/bg-NOTES.md` (bối cảnh kho đầu, tag `cast-bg`) và `casting/adopt-NOTES.md` (FACTS rút từ CONTINUITY khi adopt sổ cũ). `voice-cast/<id>_<giọng>_<k>.wav` là bản thử giọng. `archive/` chứa bản cũ của BIBLE và SEASON.

## 4. Thư mục tập `mkt/videos/F-<nnn>-<slug>/`

`F-<nnn>` = số tập tích luỹ của series, 3 chữ số, tăng liên tục qua các mùa (tập 1 mùa 2 sau mùa 1 dài 14 tập là `F-015`). Tiêu đề `#n` cũng tích luỹ. `<slug>` chữ thường không dấu và `-`. Phim đinh lemo-opuscar cho store/landing dùng `L-xxx`.

File của tập: `episode.json`, `SCRIPT.md`, `loc.md`, `voice/lines.tsv`, `tools/images.txt`, `tools/beats.py` → `beats.json`, `film.js`, `kit.js`, `mix.py`, `build.sh`, `episode.mp4`, `poster.jpg`, `contact.jpg`, `subtitles.srt`, `caption.md`, `render.json`, `SERIES-NOTES.md`, `METRICS.md`, `TREATMENT.md` (tuỳ chọn), `CREDITS`.

### 4.1 `episode.json` (`series.py new` ghi)
```json
{"id": "F-007", "n": 7, "season": 1, "e": 7, "slug": "doi-ca", "title": "Đổi ca",
 "next": {"n": 8, "title": "Một ngày làm chủ"}, "prev": {"n": 6, "id": "F-006"},
 "wk": "WK-01", "air": "2026-12-13T20:00:00+07:00", "library": "../../series/library",
 "series": { …bản chụp SERIES.json lúc tạo… }}
```
`series.py scaffold` làm mới khoá `series` từ `SERIES.json` hiện tại. Thời điểm lên sóng thật nằm ở `POSTS.md`; `air` chỉ là dự kiến.

### 4.2 `SCRIPT.md` (showrunner; localizer sửa lời/chữ)
```
# F-007 · "Đổi ca" — SCRIPT (Chuyện làm ca #7)
Mùa: 1 · Tập: 7 · WK: WK-01 · Lên sóng dự kiến: 2026-12-13 20:00 · Giọng tập: hài | ấm | drama · Hài/drama: 70/30 · Dài: ~42 s
Nhân vật: thu, minh, vy · Nhân vật mới: none | <id> (casting: xong | chờ)
Hình mới (≤3): ep7_swap (mô tả 1 dòng) · … | none
Hook 2s: hồi tưởng TẬP 6 = <hình cliffhanger F-006> + "<hộp ≤6 chữ>" (+ câu cũ <id>.wav) · 2,0 s: <âm thanh lạ / câu mới>
Cliffhanger: <câu hỏi bỏ ngỏ, rủi ro thật> · Trả lời ở: F-008 0–2 s
Gag tự đứng: 1) … 2) …
Sự thật mới (→ CONTINUITY/FACTS khi lên sóng): - …
## 1. Logline
## 2. Vì sao viết vậy
## 3. Bảng khung
| # | t (s) | Khung / máy | Hình (`kho/<tên>` | `[riêng] <tên>` | code) | Chữ trên hình | Lời (ai · thẻ) | SFX / nhạc |
## 4. Lời thoại (nguồn của voice/lines.tsv)
| id | ai (char id) | thẻ (tiếng Anh) | lời (số viết bằng chữ) |
## 5. Caption gợi ý
Hook tiêu đề: <câu hook ≤60 ký tự, không tên app>
```
Hàng đầu bảng khung (tập n ≥ 2, trừ tập mở mùa được mở lạnh) là hồi tưởng `TẬP n−1`, dài 1,0–2,0 s. Ba hàng cuối là khung cliffhanger, đen 0,4 s và con dấu.

### 4.3 `loc.md` (localizer)
```
# loc · F-007 · vi
VERDICT: NATURAL | REWRITTEN                       (L1 — SCRIPT §3 chữ trên hình + §4 lời thoại)
Thời lượng: <câu vượt thời lượng khung> | none
| # | chỗ | cũ | mới | lý do |
Phát âm: …
## Caption
VERDICT: NATURAL | REWRITTEN                       (L2 — caption.md, sau khi dựng)
| # | chỗ | cũ | mới | lý do |
```
Thiếu một trong hai dòng VERDICT là P5.

### 4.4 `voice/lines.tsv` (director chép từ SCRIPT §4)
4 cột cách nhau bằng TAB: `<line_id>	<char_id>	<voice>	<text có thẻ [tag] ở đầu>`. Ví dụ:
```
thu1	thu	Aoede	[teasing, tired] Cái mái này cũng ghét sổ như chị.
```
Câu lấy lại từ tập trước để làm hồi tưởng thì cột text ghi `reuse:F-006/voice/tu8.wav`.

### 4.5 Khung engine trong thư mục tập (từ `template/`)
`index.html`, `kit.js`, `film.js`, `mix.py`, `build.sh`, `CREDITS`, `tools/{beats.py, images.txt, prep.py, prep_all.sh, fonts.sh, voice.sh, spans.py, tighten.py, stt.py, stt_final.py, cues.py, meta.py}`. Việc của từng file ở mục 11.

### 4.6 Sản phẩm giao (tên cố định)
| File | Nội dung |
|---|---|
| `episode.mp4` | 1080×1920, 24 fps, H.264 yuv420p CRF ~30, AAC 48 kHz, −14 LUFS, ≤60 s |
| `poster.jpg` | ảnh bìa: khung vật chứng, không lộ cú chốt cuối |
| `contact.jpg` | mỗi khung một ảnh (thời điểm lấy từ `beats.json`), 7 cột, rộng 300 px/ô |
| `subtitles.srt` | phụ đề từ `out/cues.json` |
| `caption.md` | mục 4.7 |
| `render.json` | mục 4.10 |
| `out/` | master, mix.wav, readcheck.txt, cues.json, stt_final.txt (gitignore) |

Tập cũ F-001…F-006 của Vào Ca giữ tên file theo slug. Publisher không thấy `episode.mp4` thì lấy file `.mp4` duy nhất ở gốc thư mục tập.

### 4.7 `caption.md` (director; localizer L2)
```
# F-007 caption
Tiêu đề: Chuyện làm ca #7: <câu hook>          (= "<SERIES.title> #<n>: <hook>", ≤100 ký tự)
Hook: <câu hook>
## tiktok
## youtube
title: <Tiêu đề> #Shorts
description: …
## instagram
## facebook
## Bình luận đầu
<tên app> — <link store + UTM utm_source=<kênh>&utm_medium=organic&utm_campaign=phim&utm_content=F-007>   (chỉ khi đã có link store; chưa có thì: (trống))
## Cờ
AI: yes (hình + giọng)
```
Mọi kênh có `#<hashtag>` của series. Caption **không có tên app**; tên app chỉ ở `## Bình luận đầu` và bio.

### 4.8 `SERIES-NOTES.md` (director — không bao giờ ghi thẳng vào sổ phim)
Dòng đầu `MERGED: no` (merge đổi thành `MERGED: <YYYY-MM-DD HH:MM>`). Mục nào không có gì thì ghi `(không)`:
````
MERGED: no
# F-007 → sổ phim
## CONTINUITY
```text
## Tập 7 — "Đổi ca" (F-007, <mốc thời gian>)
- …
```
## FACTS
```tsv
key	đúng	sai_regex	từ_tập	ghi_chú
```
## INDEX
```text
### F-007
| `ep7_swap` | … |
```
## COST
| Ngày giờ | Việc | Loại | Số lần | Đơn giá ₫ | Thành tiền ₫ |
## CHARACTERS
(đề nghị sửa hồ sơ, showrunner tự áp — merge chỉ in ra, không sửa characters/)
## ĐỀ NGHỊ
````
`batch.py --notes` và `voice.sh` tự thêm dòng vào mục `## COST`. CONTINUITY ghi cụ thể đủ để tập sau không vẽ hay nói ngược: ai có mặt, đồ vật ở đâu, câu chốt nguyên văn, chi tiết hình mới lộ khi dựng (vd "đồng hồ mặt số đen").

### 4.9 `METRICS.md` của tập (director) và dòng POSTS
Bảng `| Chỉ số | Giá trị |` gồm: `Phút máy` (từ lúc bắt đầu tới khi có phim giao được), `Vòng build`, `TTS câu (model chính / phụ)`, `Ảnh mới (lần gọi)`, `Chi ₫`, `Claude %` (mặc định `n/a`), `Dài`, `LUFS`, `Readcheck`, `STT`.

`POSTS.md` có **một dòng mỗi tập**, Kênh `phim`, định dạng `phim S<s>E<e>`:
```
| F-007 | phim | phim S1E7 | Đổi ca | live | WK-01 | approved | 2026-12-13 20:00 | tiktok:<url> · youtube:<url> · instagram:<url> · facebook:failed | utm_campaign=phim | no |
```

### 4.10 `render.json` của tập (`tools/meta.py` ghi ở cuối `build.sh`)
```json
{"kind": "episode", "id": "F-007", "series": "Chuyện làm ca", "n": 7, "lang": "vi",
 "size": [1080, 1920], "fps": 24, "duration": 42.3, "lufs": -14.0, "has_audio": true,
 "silent_lines": [], "readcheck": "ok", "stt": {"checked": true, "lines": 18, "missed": []},
 "tts": {"engine": "gemini", "model": "gemini-3.8-flash-tts", "models": {"gemini-3.8-flash-tts": 18}, "fallback_lines": [], "voices": {"thu": "Aoede"}},
 "recap": [0.0, 1.9], "cliff_t": 41.35, "black": [42.9, 43.3], "stamp_t": 43.3,
 "images": {"library": ["thu_normal"], "new": ["ep7_swap"]}, "missing_glyphs": [],
 "ai_generated": true, "flags": []}
```
`flags` ⊂ {`over_60s`, `no_audio`, `silent_line`, `readcheck_fail`, `stt_miss`, `tts_fallback`, `edge_tts`, `missing_glyph`, `no_recap`, `no_black`, `no_stamp`, `new_images>3`}.

## 5. Luồng tuần / ngày, cổng duyệt, song song

```
CHỦ NHẬT (giờ địa phương NƯỚC) — hoặc bất cứ ngày nào "kịch bản trước" < 4 tập
  showrunner (Opus)    viết dàn tuần WK-nn (7 tập) + SCRIPT.md từng tập; casting nhân vật mới (hồ sơ + giọng + kho qua Batch)
  localizer (Opus)     L1: soát lời thoại + chữ trên hình của 7 SCRIPT → loc.md từng tập (TRƯỚC khi tốn TTS)
  reviewer (Opus)      chấm dàn tuần → reviews/WK-nn.md; soát lại các tập đã lên sóng trong tuần
  cổng dàn tuần        WK ≤ SERIES_HUMAN_UNTIL: anh · sau đó: CEO (dưới công ty) / tự duyệt khi ≥80 (chạy riêng) · mùa mới: luôn anh
  analyst              số theo tập + mốc quyết định

MỖI NGÀY (tick) — giữ đệm ≥2 tập approved chưa đăng; dựng trước giờ đăng ≥1 ngày
  director (Sonnet) ×≤2 song song (mỗi agent một tập, ≤2 tập/ngày/khoá TTS) → episode.mp4, poster, contact, srt, render.json, caption, SERIES-NOTES
  localizer            L2: soát caption.md
  reviewer (Sonnet)    thang tập phim (REVIEW.md); trượt → director sửa (≤2 vòng)
  điều phối            series.py merge (SERIES-NOTES → sổ phim) khi APPROVE; áp cổng tập
  publisher (Haiku)    đăng lúc SERIES_SLOT trên mọi kênh video đã nối cùng lúc; app chưa có kênh → để approved
```
Tốc độ đo được: 25–45 phút một tập khi không có nhân vật mới, khoảng 60 phút khi có casting.

### 5.1 Showrunner chạy khi nào (`series.py status`)
- Chủ nhật theo giờ địa phương và `scripted_ahead ≤ 7`: viết các tập chưa có SCRIPT của dàn đang dở, rồi viết trọn dàn kế tiếp.
- Ngày khác mà `scripted_ahead < 4`: chạy ngay, cũng theo cách đó.

Trình tự: showrunner `week` (WK + `series.py new` ×7 + SCRIPT + `check --script`) → casting nếu có nhân vật mới → localizer L1 cả lô → reviewer (`model: "opus"`) chấm dàn → cổng dàn → `STATUS: approved`, điều phối thêm mỗi tập một dòng POSTS `draft`. **Dàn chưa duyệt thì director không dựng tập của dàn đó.** Showrunner được sửa SCRIPT của tập chưa dựng khi `WEEKLY_REPORT ## Phim` yêu cầu; sửa xong chạy lại L1 cho tập đó.

### 5.2 Cổng duyệt
| Cái cần duyệt | Ai duyệt |
|---|---|
| Dàn và tập thuộc WK ≤ `SERIES_HUMAN_UNTIL` (mặc định `WK-02`), hoặc `REVIEW_MODE: review-all` | anh (`/mkt approve WK-nn` / `F-xxx…`); dưới công ty là mục `Loại: TAY`, không phải QUYẾT |
| Dàn từ WK sau đó | dưới công ty: CEO trả lời QUYẾT (khuyên duyệt khi ≥80 và không tập nào <70); chạy riêng: tự duyệt khi reviewer ≥80 và không trượt cứng |
| Tập từ WK sau đó | reviewer ≥80, không P1–P8 → tự đăng (`REVIEW_MODE: auto`) |
| Dàn có kèm `SEASON-<s+1>.md` | luôn anh |

### 5.3 Mỗi ngày: đệm và dựng
1. `series.py status` → điều phối quyết.
2. Đệm mục tiêu `buffer ≥ 2`. App chưa có kênh video `đã nối` (`channels_video = 0`): đệm tối đa 3 tập, đủ thì ngừng dựng.
3. `buffer < 2` → giao director các tập trong `unbuilt_next` theo thứ tự số tập, tối đa 2 tập/ngày/khoá TTS, mỗi agent một tập. Điều kiện cho từng tập: dàn đã `approved`; không còn nhân vật trong `casting_pending`; `loc.md` có VERDICT L1; `tts.py --usage` còn ≥ số câu × 1,3; `series.py cost check --img <số hình mới>` không exit 5.
4. Director DONE → localizer L2 → reviewer (Sonnet) → APPROVE → điều phối chạy `series.py merge --mkt mkt <notes của tập>` → áp cổng tập.
5. Publisher lên lịch các tập `approved` chưa có `needs_human` vào `SERIES_SLOT` của ngày trống kế tiếp (tối đa 7 ngày tới), tập nhỏ đăng trước. Không bao giờ đăng tập n+1 khi tập n chưa đăng.
6. Mỗi lượt điều phối cập nhật dòng `SERIES_STATUS:` trong STATE.

### 5.4 Song song
- Mỗi tập dùng file job riêng: `JOBS=jobs-F-007.json BATCH_STATE=batch-F-007.json` (hoặc cờ `--jobs`/`--state`). Casting dùng `<tag>` = `cast-<id>`.
- Director chỉ ghi trong thư mục tập của mình, trong `library/raw|prompts|rejected` (tên ảnh mới mở đầu bằng `ep<n>_`) và file jobs/batch có tag của mình.
- Mọi thay đổi sổ chung đi qua `SERIES-NOTES.md` rồi `series.py merge` (khoá `mkt/series/.lock`).
- `series.py check` của tập n đọc `FACTS.tsv` cộng mục FACTS trong notes **chưa merge** của các tập nhỏ hơn n, nên hai tập liền nhau dựng song song vẫn thấy sự thật của nhau.
- Showrunner và `merge` không chạy cùng lúc trên một app. Showrunner tự chạy `merge` cho casting notes của mình ở cuối lượt.
- Hạn mức TTS là của **khoá**: hai app chung khoá thì tính chung 2 tập/ngày. Bài học thật: hai tập dựng song song trên một khoá đã chạm trần 100 câu giữa chừng.

## 6. Casting nhân vật mới (showrunner)

SCRIPT có `char_id` chưa có trong `characters/` thì **phải casting trước khi director dựng**. Nhân vật chưa casting không bao giờ lên hình (director báo `NEED_CASTING: <id>`).
1. Viết `characters/<id>.md` đủ khuôn mục 3.5. Trang phục khoá phải khác bóng dáng của mọi nhân vật đã có (người xem nhận ra qua bóng dáng: chấm bi, trơn, sọc, ca rô, vest đen…).
2. `series.py cost check --img <n>` rồi vẽ 3 phương án casting (`jobs.py --kind char`, không ref hoặc chỉ ref của chính nhân vật đó, **không bao giờ** ref bối cảnh) qua `batch.py` với tag `cast-<id>`. Chọn một, thu nhỏ còn 768 px vào `refs/<id>_ref.jpg` (+ `<id>_full.jpg` nếu có toàn thân), ghi dòng `Refs:`.
3. Vẽ kho 6–9 biểu cảm, chỉ dùng ref của nhân vật đó. Soát từng hình theo hồ sơ.
4. Thử giọng: 3–4 giọng Gemini × 2 câu tiêu biểu (`tts.py --engine gemini --model <tts.model>`) → `voice-cast/`. Kiểm bằng Whisper (`tools/stt.py` của một thư mục tập đã scaffold, hoặc `$LIB/core/tts/asr_check.py`) và cao độ trung vị. Chọn giọng nghe đúng chữ, đúng tuổi và giới. Ghi bảng thử vào hồ sơ, đặt `Giọng: gemini/<tên>`.
5. Ghi `casting/<id>-NOTES.md` (INDEX + COST), rồi `series.py merge`. Báo `CASTING: <id> xong`.

Kinh nghiệm casting:
- Câu thử phải có **tên riêng và chữ quan trọng** của nhân vật. Giọng đọc sai tên nhân vật là loại, dù trầm hay hợp hơn (vd Charon đọc "Thu" thành "thuốc").
- Cao độ phải khác các nhân vật hay đứng chung khung (trẻ/cao, già/trầm, lạnh/trơn).
- Bản trẻ/già của cùng nhân vật dùng **cùng giọng**, khác thẻ (`[young, timid]`), hồi tưởng chỉ thêm chút vang phòng, không đổi cao độ.
- Cả 3 bản casting cùng vẽ một chi tiết khác hồ sơ (vd đồng hồ luôn ở cổ tay trái) thì sửa hồ sơ theo model. Đừng tốn lần sinh lại để cãi.
- Chọn bằng Whisper + cao độ thì ghi thật "chưa ai nghe bằng tai", để người thật nghe lại khi có dịp.

## 7. Bài học vẽ ảnh

Rút từ kho thật của series đầu tiên (2026-12):
- **Ref chỉ của chính nhân vật đó.** Hình một nhân vật chỉ kèm `<id>_ref` (+ `<id>_full`), hình hai người chỉ kèm ref của hai người. Dùng ảnh bối cảnh làm "ref phong cách" khiến model vẽ luôn cả quầy và bỏ tư thế: lô đầu hỏng 12/19 hình. Kèm ảnh quán cho hình con mèo thì model vẽ luôn hai nhân vật chính và cả quán. `jobs.py` chặn vi phạm bằng exit 2.
- **Không đưa ref bối cảnh vào hình nhân vật.** Ref bối cảnh chỉ hợp cho bối cảnh không người.
- **"MANGA INK, NOT a photograph"** phải có trong mọi prompt (nằm trong `_suffix.txt`). Thiếu câu này, 2 hình ra ảnh chụp thật và 1 hình ra cảnh yakuza có chữ Hán.
- **Nền xanh thuần `#00FF00`** cho hình nhân vật (để chroma key), kèm câu "Draw ONLY this one character as a cut-out sticker". Bối cảnh full khung, không người, không chữ.
- **Vật màu điểm vẽ đỏ thuần**, `prep.py` đổi sang `accent`. Hình không được có màu điểm thì `--noacc`.
- **Không chữ trong hình.** Bảng hiệu, băng rôn, trang sổ để trống hoặc nét nguệch ngoạc; chữ đọc được vẽ bằng code. Model hay tự viết chữ (chữ viết tay đọc được, "MEOW", chữ Hán) mà không kiểm được chính tả hay dấu: bản có chữ coi như hỏng.
- **Tối đa 2 lần sinh lại** mỗi hình (`batch.py` chặn lần thứ 4 bằng exit 7). Lần 2 vẫn hỏng thì giữ bản gần nhất và bù bằng code.
- **Ghép bằng code trước khi vẽ mới**: cắt, phóng, lật, đặt nhân vật lên bối cảnh, chia khung `split2`, mưa, mảnh vỡ, giọt nước, mồ hôi, ánh sáng gắt nửa mặt. Một tập 0 hình mới vẫn đủ đỉnh drama nếu kho đủ biểu cảm.
- **Bù lỗi hình bằng code**, không sửa file kho: viết script nhỏ trong `tools/` của tập, ra `src/` (vd đảo mặt đồng hồ trắng thành đen cho khớp continuity; vẽ lại nét sẹo bị mất sau tram; thêm mồ hôi mà model không vẽ). Ghi vào `TREATMENT.md` và mục INDEX của notes để tập sau biết.
- **Chi tiết mảnh mất sau tram** (sẹo, kính, dây đồng hồ): soát trên contact, không chỉ trên raw.
- **Batch nửa giá**: luôn dùng Batch. `--mode std` chỉ khi gấp, kèm lý do trong notes.
- Model hay tự thêm thứ không xin (bóng nghĩ, chữ "MEOW", "z z", thêm nhân vật). Ghi vào "Ghi chú soát" chỗ cần cắt tránh.
- Prompt khoá của nhân vật chép nguyên mọi lần (`jobs.py` tự chép). Cụm trong `## Cấm vẽ` không được xuất hiện trong prompt (P1).

## 8. Giọng

- **Gemini TTS**, mỗi nhân vật một giọng khoá ở dòng `Giọng: gemini/<tên>` của hồ sơ. Giọng trong `lines.tsv` lệch hồ sơ là P6. **Không dùng edge-tts / giọng Microsoft** (P6).
- Cảm xúc bằng **thẻ inline tiếng Anh đầu câu** (`[teasing, tired] …`). **Không truyền `--style`**: bản cũ đọc câu style thành lời. Chọn thẻ trong mục "thẻ dùng được" của hồ sơ.
- Thẻ cực đoan làm hỏng take: `[bursting out laughing]` ra file 46 s cười không dứt (dùng `[laughing]`); `[whispering, trembling]` ra tiếng gần như câm, Whisper nghe thành câu ảo (dùng `[shocked, quiet, trembling voice]`). Câu 1–2 chữ dễ ra giọng lạ: đọc lại tối đa 2 lần rồi gộp vào câu dài hơn. Tiếng thở hay "Ủa?" thừa ở đầu take thì cắt, rồi `tighten.py`.
- Số viết bằng chữ trong lời. Whisper nghe lệch thanh mà chữ trong bóng vẫn rõ thì giữ và ghi TREATMENT.
- Kiểm: Whisper từng câu sau khi lồng tiếng (`tools/stt.py`), rồi trên âm thanh bản cuối (`out/stt_final.txt`). Câu không nghe ra là P7.
- **Hạn mức**: model chính (`SERIES.json.tts.model`) khoảng **100 câu/ngày/khoá**, đếm theo ngày giờ `America/Los_Angeles` (mở lại lúc 15:00 giờ VN). Trước khi dựng xem `tts.py --usage --model <model>`; phải còn ≥ số câu × 1,3. Thiếu thì báo `TTS_QUOTA: <model> <còn>/<limit> mở lại <HH:MM>`; điều phối không giao tập khác trên cùng khoá, chờ tick sau giờ mở lại. Một tập dùng 20–30 câu tính cả đọc lại; tối đa 2 tập/ngày/khoá.
- **Model phụ chỉ cho tập đệm.** Tập sắp đăng (lên sóng < hôm nay + 2 ngày) chỉ dùng model chính: đọc thiếu thì chờ, ngày trống thì lùi lịch. Tập đệm (lên sóng ≥ hôm nay + 2) được `FALLBACK=1 sh tools/voice.sh`; câu model phụ vào `render.json.tts.fallback_lines`, director báo `FALLBACK_LINES: F-xxx <id…>`, và phải đọc lại bằng model chính trước khi tập vào cửa sổ 24 h. Còn câu model phụ trong cửa sổ 24 h là P6. Không có env tự lùi: chỉ cờ `--fallback-model`, và chỉ `voice.sh` truyền.
- `tts.py` mã thoát: `0` ok · `1` mọi engine lỗi · `2` sai tham số · `3` thiếu khoá · `4` hết hạn mức ngày (`{"error":"quota_day",…}`).

## 9. Luật chi tiền

- Dòng STATE `IMG_BUDGET_MONTH: <₫>` (mặc định 300000 khi `series init`). Trần chỉ áp cho **ảnh** (`img_batch`, `img_std`). TTS ghi COST nhưng không bị chặn (≈₫100/câu).
- Dưới trần thì tự chi, không G5. `batch.py submit` tự chặn bằng `series.py cost check` (exit 5). Showrunner/director báo `BUDGET_OVER: tháng <m> ₫<đã + chờ + dự kiến> > ₫<trần>`.
- Điều phối ghi: dưới công ty `NEED_HUMAN Loại: QUYẾT` với `Phương án: a) nâng IMG_BUDGET_MONTH lên ₫<x> (G5) · b) tháng này dựng bằng kho, 0 hình mới`, `Khuyên: a nếu còn casting cần làm`, `Dự phòng: b`; chạy riêng một dòng `Việc người thật` rồi chạy b. Phương án b không chặn: director dựng bằng kho và code.
- **Ghi mọi lần gọi** có tính phí vào notes (`batch.py --notes` và `voice.sh` tự ghi; tay thì `series.py cost add`). Lần hỏng mà vẫn tính phí cũng ghi; 429 không ghi. Không bao giờ ghi thẳng `COST.md`.
- Nạp tiền vào AI Studio hay bật billing mới luôn là G5 (anh làm).

## 10. App chưa có kênh · tập bị loại · lùi lịch

- **Chưa có kênh video `đã nối`**: tập vẫn qua director → localizer → reviewer → `approved`. Publisher để nguyên và báo `chờ kênh`. Đệm tối đa 3 tập. Kênh mở thì đăng từ tập nhỏ nhất, 1 tập/ngày lúc `SERIES_SLOT`. Thoại ngôn ngữ khác vi mà chưa có người bản xứ thật soát thì reviewer vẫn chấm và APPROVE nếu đạt; điều phối đặt `needs_human: yes — chờ người bản xứ` ở cổng tập (tập giữ `approved`, đã merge).
- **`/mkt reject F-xxx "<lý do>"`**: POSTS `rejected` (đã lên lịch thì publisher huỷ). Lỗi kịch bản → showrunner `fix F-xxx`; lỗi dựng → director. Làm lại **cùng F-ID**, xong quay về `review`.
- **Lùi lịch**: tới giờ đăng mà tập kế tiếp chưa `approved` (hoặc chưa được anh duyệt) thì slot đó trống. Publisher dời mọi tập đã lên lịch sau đó +1 ngày và báo `SLOT_SHIFT: F-xxx → <ngày>`. Không đăng bù hai tập một ngày, không đăng tập sau trước tập trước.

## 11. Lệnh engine (bảng tra)

Engine ở `mkt/bin/series/` (chép từ plugin `scripts/series/` bằng `/mkt-setup`). Phụ thuộc lemo-opuscar ở env `LIB` (mặc định `~/lemo-opuscar`): cần `$LIB/core/render/*.mjs`, `$LIB/core/audio/sfx.py`, `$LIB/.venv/bin/python` (numpy, scipy, soundfile, faster-whisper). Engine gọi `$LIB/core`, không chép vào plugin. Không bao giờ in giá trị khoá.

### 11.1 `python3 mkt/bin/series/series.py`
Mã thoát chung: `0` ok · `2` sai tham số · `5` vượt trần ảnh · `6` kiểm thấy trượt cứng · `8` khoá sổ đang bận (>60 s).

| Lệnh | Việc |
|---|---|
| `init --mkt mkt [--title T] [--hashtag H] --sign S --app-names "A,B" --lang vi\|ko\|ja --country vn --accent "#RRGGBB" [--adopt]` | `--sign`, `--app-names`, `--accent` bắt buộc; thiếu `--title`/`--hashtag` thì JSON có `todo` và showrunner đặt ở bootstrap. Tạo `mkt/series/` (khung BIBLE/SEASON-1/CONTINUITY, `FACTS.tsv` chỉ header, `COST.md` có marker, `library/INDEX.md`, `library/prompts/_suffix.txt`, `weeks/`, `casting/`, `voice-cast/`). `--adopt`: không ghi đè file đã có, chỉ thêm `SERIES.json`, `FACTS.tsv`, `weeks/`, `casting/` và marker COST. In JSON tóm tắt |
| `new --mkt mkt --n 7 --slug doi-ca --title "Đổi ca" [--next-title …] [--wk WK-01] [--air ISO]` | Tạo `videos/F-007-doi-ca/` + `episode.json` + `SCRIPT.md` khung. Thư mục đã có thì chỉ cập nhật `episode.json` |
| `scaffold <dir> [--force-engine]` | Chép `template/` vào thư mục tập, không ghi đè file đã có. `--force-engine` chỉ ghi đè `kit.js`, `index.html`, `CREDITS`, `tools/*` (không bao giờ `film.js`, `mix.py`, `tools/beats.py`, `tools/images.txt`, `build.sh`). Làm mới `episode.json.series` |
| `check <dir> [--script] [--air ISO] [--json]` | Kiểm tự động (bảng dưới). `--script` chỉ kiểm SCRIPT. Có trượt cứng → exit 6. Output `{"id","hard":["P2: …"],"warn":[…],"need_casting":[…]}` |
| `merge --mkt mkt <notes…>` | Gộp `SERIES-NOTES.md` / `casting/*-NOTES.md` vào sổ phim theo khoá; xếp theo số tập; COST đánh lại số và tính lại tổng tháng; bỏ qua file đã `MERGED:`; in đề nghị CHARACTERS/ĐỀ NGHỊ. Chạy lại không đổi gì |
| `cost --mkt mkt month [--month YYYY-MM]` | JSON `{"month","img","tts","pending_img","budget","left","over"}`. `pending_img` = dòng COST trong notes chưa merge. Trần lấy từ `IMG_BUDGET_MONTH:` của STATE (không có thì 300000) |
| `cost --mkt mkt add --notes <file> --kind img_batch\|img_std\|tts --n N --what "…"` | Thêm một dòng vào mục `## COST` của notes, đơn giá lấy từ `SERIES.json` |
| `cost --mkt mkt check --img <số hình> [--kind img_batch]` | Exit 5 nếu `img + pending_img + n×đơn giá > budget` |
| `status --mkt mkt [--json]` | JSON cho điều phối: `last_aired`, `scripted`, `built`, `approved_unaired`, `buffer`, `scripted_ahead`, `next_air`, `unbuilt_next`, `wk` (`current`, `pending`, `human_until`), `casting_pending`, `fallback_lines`, `channels_video`, `cost` |

Kiểm của `check` (văn bản chuẩn hoá NFC: SCRIPT §3 cột Chữ + §4, `voice/lines.tsv`, `text` trong `beats.json`, `caption.md`, `library/prompts/<ảnh mới của tập>.txt`):

| Kiểm | Mã |
|---|---|
| Văn bản khớp `sai_regex` của dòng FACTS có `từ_tập < n` | `P2` |
| Tên trong `SERIES.json.app_names` ở lời, chữ trên hình hoặc caption (trừ dòng `sign` của con dấu và `## Bình luận đầu`) | `P4` |
| Giọng trong `lines.tsv` ≠ `Giọng:` của hồ sơ; `render.json.tts.engine` là edge; `fallback_lines` khác rỗng mà `--air` cách bây giờ ≤24 h | `P6` |
| `char_id` chưa có hồ sơ | `NEED_CASTING` (chỉ báo; ở `--script` là lỗi chặn) |
| Prompt ảnh mới chứa cụm `## Cấm vẽ`; ảnh mới > `max_new_per_episode` | `P1` · cảnh báo `new_images>3` |
| `missing_glyphs` khác rỗng; chữ trên hình không nằm trong SCRIPT/loc.md; chuỗi không ở dạng NFC | `P3` |
| Thiếu VERDICT L1 hoặc L2 trong `loc.md` | `P5` |
| `readcheck` ≠ `ok`; `silent_lines` khác rỗng; `stt.missed` khác rỗng; `has_audio` sai | `P7` |
| Kích thước ≠ `SERIES.size`; dài > `max_s`; thiếu `recap` (n ≥ 2, không phải tập mở mùa), `black` hoặc `stamp` | `P8` |

### 11.2 Kho hình `mkt/bin/series/library/`
| Lệnh | Việc |
|---|---|
| `python3 mkt/bin/series/library/jobs.py add --lib mkt/series/library --jobs jobs-<tag>.json --name <n> --kind char\|duo\|bg\|prop --chars thu[,minh] --aspect 3:4\|4:3\|9:16 --pose "<tiếng Anh>" [--refs a,b]` | Ghi `prompts/<n>.txt` = Prompt khoá từng nhân vật + pose + khối KEY (char/duo: một người, nền xanh thuần) hoặc BG (bg: không người, không chữ, kín khung), thêm job. `char` chỉ nhận refs của chính nhân vật, `duo` chỉ refs của hai nhân vật, `bg`/`prop` không nhận ref nhân vật; prompt chứa cụm `Cấm vẽ`. Vi phạm → exit 2 |
| `jobs.py list --jobs jobs-<tag>.json` | In danh sách job |
| `python3 mkt/bin/series/library/batch.py submit\|poll\|fetch [names…] --lib mkt/series/library --jobs jobs-<tag>.json --state batch-<tag>.json --notes <file> [--mode batch\|std]` | Gửi / hỏi / lấy hình qua Gemini Batch. `submit` kiểm ngân sách (exit 5) và số lần sinh (tên đã gửi ≥ 1 + `max_regen` lần → exit 7), ghi dòng COST vào `--notes` (bắt buộc; `none` chỉ dùng trong test). `--mode std` = gọi thường, đơn giá `img_std` |
| `batch.py reject <name> "<lý do>" --lib … --notes <file>` | Chuyển `raw/<name>.png` sang `rejected/<name>-<k>.png`, thêm dòng bảng Loại vào mục `## INDEX` của notes |
| `python3 mkt/bin/series/library/cutout.py --lib mkt/series/library [names…]` | Tách nền xanh ra `cut/` |
| `library/style_suffix.txt` | Câu đuôi phong cách của plugin (mực đen, G-pen, xám phẳng, "MANGA INK, NOT a photograph", không chữ/bóng thoại/khung/chữ ký, nhân vật nguyên bản, đỏ thuần chỉ khi prompt nói). `init` chép vào `prompts/_suffix.txt` nếu sổ chưa có |

Env giữ tên cũ: `JOBS` / `BATCH_STATE` (= `--jobs` / `--state`), `IMG_MODEL` (mặc định `gemini-3.1-flash-image`), `GEMINI_API_KEY` (env hoặc `.env` gần nhất). `<tag>` = `F-007` (tập) hoặc `cast-<id>` (casting).

### 11.3 Trong thư mục tập (`D=mkt/videos/F-xxx-<slug>`, chạy từ thư mục app)
| Lệnh / file | Việc |
|---|---|
| `sh $D/build.sh` | Một lệnh: beats.py → prep_all.sh → fonts.sh → events.mjs → mix.py → video.mjs → mux.sh → readcheck (tham số `SERIES.json.readcheck`, trượt → exit 1) → cues + srt → bản giao x264 → poster → contact → `tools/meta.py` (`render.json`). Thiếu lemo-opuscar → exit 3 và in cách cài. `WORKERS` mặc định 3. `QUICK=1`: 540×960, 12 fps, bỏ STT (chỉ để test) |
| `sh $D/tools/voice.sh [id…]` | Đọc `voice/lines.tsv`, gọi `tts.py --engine gemini --model <tts.model> --voice <v> --lang <lang>` (không `--style`). Wav đã có thì giữ; dòng `reuse:` thì chép file. `FALLBACK=1` chỉ có hiệu lực khi `air` ≥ hôm nay + 2 ngày. Ghi `voice/models.json`. Exit 4 của tts → dừng, in `TTS_QUOTA`. Cuối lượt ghi COST tts vào `SERIES-NOTES.md` |
| `tools/beats.py` | Danh sách cảnh `SC` + lời `L` → `beats.json`; tự chèn `lab`, `stamp`, `next`, `sign` từ `episode.json`. Cảnh bắt buộc: `recap` (đầu, trừ tập mở mùa), `black` (0,4 s), `stamp` (cuối). Cảnh trước `black` là cliffhanger. Dòng gộp phụ đề với câu trước: `merge_prev: true` |
| `tools/images.txt` | `<tên trong phim> <tên raw trong kho> [tham số prep.py]`, `#` là chú thích |
| `tools/prep.py` / `prep_all.sh` | Tram + chroma key + đổi màu điểm `source_accent` → `accent` (`--key`, `--noacc`, `--width`, `--cell`, `--crop`, `--hi`, `--lo`) |
| `tools/fonts.sh` | Tải subset Google Fonts (OFL) theo `fonts` của series, đủ mọi ký tự dùng |
| `tools/spans.py`, `tools/tighten.py` | Đo khoảng có tiếng của từng câu → `voice/spans.json`; rút khoảng lặng thừa trong câu |
| `tools/stt.py`, `tools/stt_final.py` | Whisper từng câu / trên âm thanh bản cuối (`out/stt_final.txt`). Model ở env `WM` (mặc định `mobiuslabsgmbh/faster-whisper-large-v3-turbo`) |
| `tools/cues.py`, `tools/meta.py` | Phụ đề `out/cues.json`; `render.json` (LUFS, câu im, glyph thiếu, STT). `meta.py --contact-times` in thời điểm chụp contact |
| `film.js`, `kit.js`, `mix.py`, `index.html` | Cảnh (bảng `SCENES`, cảnh chuẩn `recap`/`black`/`stamp`, helper `plate+figure`, `split2`, `flashback`); bộ vẽ Manga Panels; nhạc + foley tổng hợp bằng code; khung trang |

Công cụ trong `tools/` chạy bằng `"$LIB/.venv/bin/python"`; `series.py` và `library/*.py` chỉ cần `python3`.

### 11.4 `python3 mkt/bin/video/tts.py` (phần dùng cho phim)
| Cờ / env | Việc |
|---|---|
| `--engine gemini --voice <tên> --lang <lang> --text "[thẻ] …" --out <file.wav>` | Đọc một câu |
| `--model <id>` | Model Gemini cho lần gọi này (> env `GEMINI_TTS_MODEL` > dò model) |
| `--fallback-model <id>` | Chỉ khi model chính hết hạn mức ngày; JSON thêm `"model_fallback": true`. Chỉ `voice.sh` truyền, chỉ cho tập đệm |
| `--usage [--model <id>]` | In số câu đã dùng / trần theo ngày `America/Los_Angeles`, giờ mở lại |
| `GEMINI_TTS_DAILY_LIMIT` | Trần câu/ngày/khoá/model (mặc định 100) |
| exit `4` | `quota_day`: `{"error":"quota_day","model":"…","used":100,"limit":100,"reset_at":"…"}` |

### 11.5 Công cụ kiểm
- `bash mkt/bin/video/check-tools.sh`: lemo-opuscar, node, `.venv`, `GEMINI_TTS_MODEL`.
- Soát bằng mắt: mở `contact.jpg` (và vài still ở chỗ khó) sau mỗi build. Soát: mặt, tóc, trang phục khoá, dấu nhận diện còn thấy sau tram; chữ đủ dấu, không ô vuông, không tràn mép, bóng thoại không che mặt; khung không cắt mất mặt; nhịp hook / cliffhanger. Lỗi hay gặp: SFX tràn mép phải, bóng thoại chạm mắt, cận mặt bị cắt mất mặt, chi tiết mảnh mất sau tram, chữ hiện chậm vài khung.

Không chép tài liệu, `STYLE.md`, prompt demo hay `style_suffix.txt` của lemo-opuscar (CC BY-NC) vào plugin. Sổ mới dùng `_suffix.txt` do `init` chép từ `library/style_suffix.txt` của plugin; sổ nào đã có `_suffix.txt` riêng thì giữ nguyên (dùng để làm phim của mình là hợp lệ). Director được **đọc** `$LIB/styles/manga-panels/STYLE.md` và `$LIB/TECHNIQUE.md` khi làm phim.
