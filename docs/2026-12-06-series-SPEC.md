# SPEC — izi-marketing 0.5.0: phim manga nhiều tập thay video make-reel

Ngày 2026-12-06 · Người duyệt: anh Phương · Nguồn chính: `docs/2026-12-06-series-PLAN.md` (anh đã duyệt hết) + 8 quyết định chốt thêm (§0.2) · Phạm vi: plugin `izi-marketing` (+ `PIPELINE.md` và phiên bản của `izi-company`).

Engine gốc để đóng gói: `/Volumes/Code/izi-company/company1/apps/vao-ca/mkt/videos/F-006-mua-chieu/` (và `F-005-ca-doi/tools/prep.py` có `--noacc`), sổ phim mẫu `/Volumes/Code/izi-company/company1/apps/vao-ca/mkt/series/`. Thư viện lemo-opuscar ở `~/lemo-opuscar`.

Mọi tên trong §2 là **tên chốt**. Các gói code song song chỉ phụ thuộc vào các tên này. Gói nào thấy SPEC thiếu hoặc mâu thuẫn thì chọn cách hợp lý nhất, ghi một dòng `QUYẾT-ĐỊNH:` trong commit, không sửa file ngoài phạm vi của gói.

---

## 0. Bối cảnh

### 0.1 Plan đã duyệt (tóm tắt)
Video chính của mỗi app là **một tập phim manga lồng tiếng mỗi ngày**: có cốt truyện nối tiếp, khung drama kiểu phim ngắn dọc (hook 2 s, cliffhanger bắt buộc). Hình vẽ theo cách kho hình: vẽ kho nhân vật bằng Gemini image **một lần**, mỗi tập ghép bằng code, thêm tối đa 3 hình mới. Giọng là Gemini TTS, mỗi nhân vật một giọng cố định. Chia model: Opus viết, Sonnet dựng. Sổ phim giữ nhân vật và sự thật không đổi giữa các tập.

### 0.2 Quyết định anh chốt thêm (2026-12-06)
1. Duyệt mọi đề xuất trong plan: agent mới `showrunner` (Opus, effort high) và `director` (Sonnet, effort medium). `publisher` chạy Haiku. `reviewer` chạy Sonnet hằng ngày, Opus khi đóng tuần. `localizer` giữ Opus.
2. Tập 1 anh đã tự đăng tối 06/12 trên mọi kênh. Mỗi ngày 1 tập. **Giờ đăng mặc định 20:00 giờ địa phương**, mọi kênh cùng lúc. Analyst đề xuất đổi giờ sau tuần 1.
3. Tuần đầu anh duyệt một lượt Tập 1–6. Tuần phim 1–2: anh duyệt dàn tuần. **Từ tuần phim 3: CEO duyệt dàn tuần, reviewer ≥80 thì tập tự đăng.** Anh xem báo cáo ngày và `/mkt reject` được bất cứ lúc nào.
4. Tên phim của Vào Ca: "Chuyện làm ca" (`#chuyenlamca`). Tiêu đề bài: `Chuyện làm ca #<n>: <câu hook>`.
5. Geomsu: làm sổ phim, kho hình và 3 tập đệm chờ kênh tiếng Hàn. Đây là việc vận hành. Plugin phải hỗ trợ app chưa có kênh: tập để `approved` chờ kênh.
6. Tiền ảnh Gemini anh cho chi thoải mái nhưng phải ghi COST.md. Có **trần tháng cấu hình** (`IMG_BUDGET_MONTH`). Chi dưới trần không cần G5; vượt trần thì QUYẾT G5.
7. Giọng: Gemini TTS, mỗi nhân vật một giọng khoá trong `characters/*.md`, không dùng edge-tts/Microsoft. Model chính có hạn mức khoảng 100 câu/ngày/khoá, nên `tts.py` phải cho chọn model. **Không tự lùi model phụ cho tập sắp đăng**; chỉ có cờ cho phép lùi, và chỉ dùng với tập đệm. Sửa lỗi `--style` bị đọc thành lời: dùng thẻ inline `[laughing]`.
8. Giữ `make-reel`, chỉ dùng cho store, landing và quay màn hình app. Video chính của `/mkt` là tập phim.

---

## 1. Luồng tổng quát

```
CHỦ NHẬT (giờ địa phương NƯỚC) — hoặc bất cứ ngày nào "kịch bản trước" < 4 tập
  showrunner (Opus)    viết dàn tuần WK-nn (7 tập) + SCRIPT.md từng tập; casting nhân vật mới (hồ sơ + giọng + kho qua Batch)
  localizer (Opus)     L1: soát lời thoại + chữ trên hình của 7 SCRIPT → loc.md từng tập (TRƯỚC khi tốn TTS)
  reviewer (Opus)      chấm dàn tuần → reviews/WK-nn.md; soát lại các tập đã lên sóng trong tuần
  cổng dàn tuần        WK ≤ SERIES_HUMAN_UNTIL: anh · sau đó: CEO (dưới công ty) / tự duyệt khi ≥80 (chạy riêng) · mùa mới: luôn anh
  analyst              số theo tập + mốc quyết định (tuần 1: 14/12)

MỖI NGÀY (tick) — giữ đệm ≥2 tập approved chưa đăng; dựng trước giờ đăng ≥1 ngày
  director (Sonnet) ×≤2 song song (mỗi agent một tập, ≤2 tập/ngày/khoá TTS) → episode.mp4, poster, contact, srt, render.json, caption, SERIES-NOTES
  localizer            L2: soát caption.md
  reviewer (Sonnet)    thang tập phim §8; trượt → director sửa (≤2 vòng)
  điều phối            series.py merge (SERIES-NOTES → sổ phim) khi APPROVE; áp cổng tập (anh tới WK SERIES_HUMAN_UNTIL, sau đó tự đăng)
  publisher (Haiku)    đăng lúc SERIES_SLOT trên mọi kênh video đã nối cùng lúc; app chưa có kênh → để approved
```

Tốc độ đo được: 25–45 phút một tập khi không có nhân vật mới, khoảng 60 phút khi có casting. Hai app, hoặc hai tập của cùng một app, dựng song song được nhờ file job riêng và `SERIES-NOTES.md` riêng từng tập (§7.3).

---

## 2. Bảng tên chốt (tra nhanh)

| Loại | Tên chốt |
|---|---|
| Agent mới | `showrunner` (`claude-opus-5-5`, effort `high`) · `director` (`claude-sonnet-5-5`, effort `medium`) |
| Agent đổi model | `publisher` → `claude-haiku-5-5` effort `medium` · `reviewer` → `claude-sonnet-5-5` effort `medium` (điều phối truyền `model: "opus"` cho việc đóng tuần) |
| Engine trong plugin | `plugins/izi-marketing/scripts/series/` → chép sang app ở `mkt/bin/series/` |
| CLI sổ phim | `python3 mkt/bin/series/series.py <init\|new\|scaffold\|check\|merge\|cost\|status> …` |
| Công cụ kho | `mkt/bin/series/library/batch.py`, `jobs.py`, `cutout.py`, `style_suffix.txt` |
| Khung tập | `mkt/bin/series/template/` (chép vào thư mục tập bằng `series.py scaffold`) |
| Phụ thuộc ngoài | lemo-opuscar: env `LIB` (mặc định `~/lemo-opuscar`), cần `$LIB/core/render/*.mjs`, `$LIB/core/audio/sfx.py`, `$LIB/.venv/bin/python` (numpy, scipy, soundfile, faster-whisper) |
| TTS | `tts.py --model <id>` · `--fallback-model <id>` (chỉ tập đệm) · `--usage [--model <id>]` · exit `4` = `quota_day` · env `GEMINI_TTS_MODEL` (đã có), `GEMINI_TTS_DAILY_LIMIT` (mặc định 100) |
| Batch ảnh | env `JOBS` / `BATCH_STATE` (giữ tên cũ) = cờ `--jobs` / `--state`; file `library/jobs-<tag>.json`, `library/batch-<tag>.json`; `<tag>` = `F-007` hoặc `cast-<id>`; env `IMG_MODEL` (mặc định `gemini-3.1-flash-image`) |
| Khoá STATE mới | `SERIES:` · `SERIES_SLOT:` · `SERIES_WEEK:` · `SERIES_HUMAN_UNTIL:` · `SERIES_STATUS:` · `IMG_BUDGET_MONTH:` |
| Sổ phim | `mkt/series/` gồm `SERIES.json`, `BIBLE.md`, `SEASON-<s>.md`, `weeks/WK-<nn>.md`, `characters/<id>.md`, `CONTINUITY.md`, `FACTS.tsv`, `COST.md`, `library/` (`INDEX.md`, `raw/`, `cut/`, `refs/`, `prompts/`, `rejected/`, `jobs-*.json`, `batch-*.json`), `casting/<id>-NOTES.md`, `voice-cast/`, `archive/` |
| Thư mục tập | `mkt/videos/F-<nnn>-<slug>/` (ID `F-xxx` = số tập tích luỹ của series) |
| File tập | `episode.json`, `SCRIPT.md`, `loc.md`, `voice/lines.tsv`, `tools/images.txt`, `tools/beats.py` → `beats.json`, `film.js`, `kit.js`, `mix.py`, `build.sh`, `episode.mp4`, `poster.jpg`, `contact.jpg`, `subtitles.srt`, `caption.md`, `render.json`, `SERIES-NOTES.md`, `METRICS.md`, `TREATMENT.md` (tuỳ chọn), `CREDITS` |
| Playbook mới | `skills/mkt-playbook/SERIES.md` |
| ID mới | `F-xxx` tập phim · `WK-nn` dàn tuần · `L-xxx` phim đinh lemo-opuscar cho store/landing (trước đây dùng `F-xxx`, nay đổi để không trùng) |
| Định dạng POSTS | `phim S<s>E<e>` (vd `phim S1E7`), Kênh `phim` (một dòng/tập, §4.9) |
| Trượt cứng tập phim | `P1`–`P8` (§8.2) |
| Tín hiệu báo cáo mới | `NEED_CASTING: <id>` · `CASTING: <id> xong\|chờ` · `NEED_LOC: F-xxx L1\|caption` · `TTS_QUOTA: <model> <còn>/<limit> mở lại <HH:MM>` · `BUDGET_OVER: tháng <m> ₫<đã + chờ + dự kiến> > ₫<trần>` (§7.8) · `FALLBACK_LINES: F-xxx <id…>` · `WK_READY: WK-nn` · `SEASON_NEW: S<s>` · `SCRIPTS: <n>` · `SLOT_SHIFT: F-xxx → <ngày>` · `SLOT: <HH:MM>` · `SERIES_DECISION: …` (§12.6) |
| Lệnh `/mkt` mới | `series on\|off` · `slot <HH:MM>` · `budget <₫>` · `human-until WK-nn\|none` · `approve WK-nn` / `reject WK-nn "<lý do>"` · `approve F-xxx…` / `reject F-xxx "<lý do>"` (dùng lại approve/reject) |
| Lệnh `/mkt-setup` mới | `/mkt-setup series init [--adopt] [title=…] [hashtag=…]` |

---

## 3. Sổ phim `mkt/series/`

Ai được ghi gì, để chạy song song không đè nhau:

| File | Ai ghi |
|---|---|
| `SERIES.json`, `BIBLE.md`, `SEASON-<s>.md`, `weeks/`, `characters/` | `showrunner` (và `series.py init` lúc tạo khung) |
| `CONTINUITY.md`, `FACTS.tsv`, `library/INDEX.md`, `COST.md` | **chỉ** `series.py merge` (khoá `mkt/series/.lock`), nguồn là `SERIES-NOTES.md` của tập và `casting/<id>-NOTES.md` |
| `library/raw|cut|refs|prompts|rejected`, `jobs-*.json`, `batch-*.json` | `batch.py` / `jobs.py` / `cutout.py` (do showrunner hoặc director gọi; mỗi tập dùng `<tag>` riêng) |
| `voice-cast/` | showrunner (thử giọng lúc casting) |

### 3.1 `SERIES.json` (máy đọc; `series.py init` tạo, showrunner sửa)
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

`stamp` mọi ngôn ngữ: `{TITLE}|#{n}`. `accent`, `title`, `sign`, `app_names`, `hashtag` không có mặc định; init bắt buộc nhận `--accent`, `--sign`, `--app-names` (cờ hoặc `Trả lời sẵn`); `--title`/`--hashtag` để trống được (JSON `todo`, showrunner đặt ở bootstrap — §13).

### 3.2 `BIBLE.md` (showrunner)
Mục bắt buộc, theo đúng thứ tự (mẫu: BIBLE của Vào Ca):
1. Một câu.
2. Thế giới: bối cảnh, bảng nhân vật `| Nhân vật | Vai | Từ tập | Hồ sơ | Giọng |`, đối thủ hư cấu, vật thiêng, đồ vật hay quay lại.
3. Giọng phim.
3b. **Luật drama**, chép nguyên 8 luật của Vào Ca, chỉ đổi phần riêng của phim:
   - ~70% hài / 30% drama tính trên cả mùa (tập ấm được tới 45%), mỗi tập có ≥2 gag tự buồn cười khi xem lẻ;
   - hook 2 s là hồi tưởng tập trước;
   - cliffhanger bắt buộc, sau đó 0,4 s đen lặng rồi con dấu;
   - phản diện lịch sự và thua vì bằng chứng;
   - giải quyết bằng minh bạch, không nói khẩu hiệu;
   - không bạo lực, không sến, khóc thật ≤2 s;
   - hình drama có ngữ pháp riêng, chuyển hài–drama ≤3 lần một tập;
   - bí mật nào cũng có vật chứng vẽ được.
4. Luật cứng: không tên app, không quảng cáo, không demo app, không CTA trong thân phim; thương hiệu chỉ ở con dấu cuối; một màu điểm; nhân vật đúng người nước đó; trang phục khoá; chữ đủ dấu; gắn nhãn AI.
5. Cách làm một tập.
6. Khung cố định: nhãn góc frame 0, hồi tưởng 0–2 s, khung cliffhanger, đen 0,4 s, con dấu + chữ ký + dòng `Tập n+1 · <tên>`, câu cửa miệng.

### 3.3 `SEASON-<s>.md` (showrunner)
Gồm: mâu thuẫn mùa (một câu), tuyến ngầm đánh số, và bảng dàn tập `| # | Tên | Giọng (hài/ấm/drama) | Tình huống hài | Cú drama | Cliffhanger | Ai xuất hiện | Hình mới (≤3) |`. Tập đã lên phim đánh dấu ✅. Mùa mới (`SEASON-<s+1>.md`) luôn qua anh duyệt (§7.1).

### 3.4 `weeks/WK-<nn>.md` — dàn tuần (showrunner; đơn vị để duyệt)
WK-01 là tập 1–7, WK-02 là tập 8–14, cứ thế 7 tập một dàn và đánh số liên tục qua các mùa.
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

### 3.5 `characters/<id>.md` (showrunner)
`<id>` khớp `^[a-z][a-z0-9]{1,15}$`. Có 4 dòng/khối mà máy đọc được:
```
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
```
`series.py check` đọc `ID:`, `Giọng:`, `Refs:`, khối ```text dưới `## Prompt khoá` và các dòng dưới `## Cấm vẽ`. `jobs.py` chép khối Prompt khoá vào mọi prompt có nhân vật đó.

### 3.6 `CONTINUITY.md` + `FACTS.tsv` (chỉ `series.py merge` ghi)
- `CONTINUITY.md` giữ đúng dạng của Vào Ca: mục `## Cố định từ đầu`, rồi mỗi tập một mục `## Tập <n> — "<tên>" (F-xxx, <mốc thời gian>)`, xếp theo số tập.
- `FACTS.tsv`: bản máy đọc của các sự thật dễ bị nói ngược. Dòng đầu là header `key	đúng	sai_regex	từ_tập	ghi_chú`, ví dụ:
  ```
  minh.cong_t10	22 công (chia đôi)	\b2[13]\s*công\b.*(chốt|cuối)	1	Tập 1 chốt 22
  khang.watch	mặt số đen	(mặt|dial)[^.]{0,20}(trắng|white)	6	đừng vẽ mặt trắng
  ```
  `sai_regex` là regex Python, không phân biệt hoa thường, áp lên văn bản đã chuẩn hoá NFC.

### 3.7 `library/INDEX.md`
Giữ dạng của Vào Ca:
- bảng thư mục;
- mỗi nhân vật một mục `## <Tên> (<số>) — tham chiếu <refs>` với bảng `| File | Khung | Biểu cảm / tư thế | Hướng | Ghi chú soát |`;
- mục `## Bối cảnh`;
- mục `## Hình riêng theo tập` có dòng `### F-xxx`;
- mục `## Loại (rejected/)` dạng `| file | lần | lý do |`.

`merge` thêm dòng vào cuối đúng mục.

### 3.8 `COST.md` (chỉ `series.py merge` và `series.py cost` ghi)
Phần cũ (lịch sử, định dạng tự do) giữ nguyên phía trên dòng `<!-- series.py: bảng tháng bên dưới, đừng sửa tay -->`. Bên dưới là mỗi tháng một mục:
```
## 2026-12
| # | Ngày giờ | Nguồn | Việc | Loại | Số lần | Đơn giá ₫ | Thành tiền ₫ |
| 1 | 2026-12-07 10:02 | F-007 | 2 hình mới ep7_* (batch abc…) | img_batch | 2 | 1000 | 2000 |
| 2 | 2026-12-07 10:20 | F-007 | lồng tiếng 18 câu (gemini-3.8-flash-tts) | tts | 18 | 100 | 1800 |
Ảnh tháng: ₫<a> / trần IMG_BUDGET_MONTH ₫<b> · TTS tháng: ₫<c> · Tổng: ₫<a+c>
```
- `Loại` ∈ {`img_batch`, `img_std`, `tts`}.
- Lần gọi hỏng mà vẫn tính phí cũng ghi. Lần 429 không ghi.
- Số tiền là ước theo đơn giá trong `SERIES.json`. Showrunner đối chiếu số dư AI Studio khi có, ghi một dòng `Đối chiếu:` dưới bảng.

### 3.9 `casting/<id>-NOTES.md`, `voice-cast/`, `archive/`
`casting/<id>-NOTES.md` cùng định dạng `SERIES-NOTES.md` (§4.8), không có mục CONTINUITY. `voice-cast/<id>_<giọng>_<k>.wav` là bản thử giọng. `archive/` chứa bản cũ của BIBLE và SEASON.

---

## 4. Thư mục tập `mkt/videos/F-<nnn>-<slug>/`

`F-<nnn>` = số tập tích luỹ của series, 3 chữ số, tăng liên tục qua các mùa: tập 1 của mùa 2 trong một series có mùa 1 dài 14 tập là `F-015`. Mỗi app chỉ một series phim. `<slug>` gồm chữ thường không dấu và `-`.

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
Hàng đầu bảng khung (tập n ≥ 2, trừ tập mở mùa được phép mở lạnh) là hồi tưởng `TẬP n−1`, dài 1,0–2,0 s. Ba hàng cuối là khung cliffhanger, đen 0,4 s và con dấu.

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
Mỗi dòng 4 cột cách nhau bằng TAB: `<line_id>	<char_id>	<voice>	<text có thẻ [tag] ở đầu>`. Ví dụ: `thu1	thu	Aoede	[teasing, tired] Cái mái này cũng ghét sổ như chị.`

Câu lấy lại từ tập trước để làm hồi tưởng thì ghi `reuse:F-006/voice/tu8.wav` ở cột text.

### 4.5 Khung engine trong thư mục tập (từ `template/`)
`index.html`, `kit.js`, `film.js`, `mix.py`, `build.sh`, `CREDITS`, `tools/{beats.py, images.txt, prep.py, prep_all.sh, fonts.sh, voice.sh, spans.py, tighten.py, stt.py, stt_final.py, cues.py, meta.py}`. Mô tả ở §5.3.

### 4.6 Sản phẩm giao (tên cố định)
| File | Nội dung |
|---|---|
| `episode.mp4` | 1080×1920, 24 fps, H.264 yuv420p CRF ~30, AAC 48 kHz, −14 LUFS, ≤60 s |
| `poster.jpg` | ảnh bìa: khung vật chứng, không lộ cú chốt cuối |
| `contact.jpg` | mỗi khung một ảnh (thời điểm lấy từ `beats.json`), 7 cột, rộng 300 px/ô |
| `subtitles.srt` | phụ đề từ `out/cues.json` |
| `caption.md` | §4.7 |
| `render.json` | §4.10 |
| `out/` | master, mix.wav, readcheck.txt, cues.json, stt_final.txt (gitignore) |

Tập cũ F-001…F-006 vẫn giữ tên file theo slug. Publisher không thấy `episode.mp4` thì lấy file `.mp4` duy nhất ở gốc thư mục tập.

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
Mọi kênh có `#<hashtag>` của series. Caption **không có tên app**; tên app chỉ nằm ở `## Bình luận đầu` và bio.

### 4.8 `SERIES-NOTES.md` (director — không bao giờ ghi thẳng vào sổ phim)
Dòng đầu `MERGED: no` (merge đổi thành `MERGED: <YYYY-MM-DD HH:MM>`). Các mục cố định để `series.py merge` đọc; mục nào không có gì thì ghi `(không)`:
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
`batch.py --notes` và `voice.sh` tự thêm dòng vào mục `## COST`.

### 4.9 `METRICS.md` của tập (director, chỉ số sản xuất)
Bảng `| Chỉ số | Giá trị |` gồm các dòng: `Phút máy` (từ lúc bắt đầu tới khi có phim giao được), `Vòng build`, `TTS câu (model chính / phụ)`, `Ảnh mới (lần gọi)`, `Chi ₫`, `Claude %` (mặc định `n/a`, §12.7), `Dài`, `LUFS`, `Readcheck`, `STT`.

Dòng trong `POSTS.md` cho tập phim: **một dòng mỗi tập**:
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

---

## 5. Engine `scripts/series/` (gói A)

Python ≥3.9. Riêng `series.py` và các file trong `library/` chỉ dùng stdlib. Công cụ trong `template/tools/` chạy bằng `$LIB/.venv/bin/python` (numpy/scipy/soundfile/faster-whisper/Pillow/fontTools). Không bao giờ in giá trị khoá.

### 5.1 `series.py`
Mã thoát chung: `0` ok · `2` sai tham số · `5` vượt trần ảnh · `6` kiểm thấy trượt cứng · `8` khoá sổ đang bận (>60 s).

| Lệnh | Việc |
|---|---|
| `init --mkt mkt [--title T] [--hashtag H] --sign S --app-names "A,B" --lang vi\|ko\|ja --country vn --accent "#RRGGBB" [--adopt]` | Tạo `mkt/series/` theo §3 kèm khung BIBLE/SEASON-1/CONTINUITY (tiêu đề + mục trống), `FACTS.tsv` (chỉ header), `COST.md` (có marker), `library/INDEX.md` (khung), `library/prompts/_suffix.txt` (chép `library/style_suffix.txt` nếu chưa có), `weeks/`, `casting/`, `voice-cast/`. Chế độ `--adopt`: **không ghi đè** file đã có, chỉ thêm `SERIES.json`, `FACTS.tsv`, `weeks/`, `casting/` và marker COST. In JSON tóm tắt |
| `new --mkt mkt --n 7 --slug doi-ca --title "Đổi ca" [--next-title …] [--wk WK-01] [--air ISO]` | Tạo `videos/F-007-doi-ca/` + `episode.json` + `SCRIPT.md` khung (§4.2). Thư mục đã có thì chỉ cập nhật `episode.json` |
| `scaffold <dir> [--force-engine]` | Chép `template/` vào thư mục tập; không ghi đè file đã có. `--force-engine` chỉ ghi đè `kit.js`, `index.html`, `CREDITS`, `tools/*` (không bao giờ ghi đè `film.js`, `mix.py`, `tools/beats.py`, `tools/images.txt`, `build.sh`). Làm mới `episode.json.series` |
| `check <dir> [--script] [--air ISO] [--json]` | Kiểm tự động §7.5. `--script` chỉ kiểm SCRIPT (showrunner dùng trước khi duyệt). Có trượt cứng → exit 6 |
| `merge --mkt mkt <notes…>` | Gộp `SERIES-NOTES.md`/`casting/*-NOTES.md` vào sổ phim theo khoá; xếp theo số tập; COST đánh lại số và tính lại tổng tháng; bỏ qua file đã `MERGED:`; in đề nghị CHARACTERS/ĐỀ NGHỊ ra màn hình. Chạy lại không đổi gì (idempotent) |
| `cost --mkt mkt month [--month YYYY-MM]` | JSON `{"month","img","tts","pending_img","budget","left","over"}`. `pending_img` = dòng COST trong các notes chưa merge. Trần lấy từ dòng `IMG_BUDGET_MONTH:` của `mkt/STATE.md` (không có thì 300000) |
| `cost --mkt mkt add --notes <file> --kind img_batch\|img_std\|tts --n N --what "…"` | Thêm một dòng vào mục `## COST` của notes, đơn giá lấy từ `SERIES.json` |
| `cost --mkt mkt check --img <số hình> [--kind img_batch]` | Exit 5 nếu `img + pending_img + n×đơn giá > budget` |
| `status --mkt mkt [--json]` | JSON để điều phối quyết mà khỏi đọc nhiều file (mẫu dưới) |

Mẫu `status`:
```json
{"series": "Chuyện làm ca", "slot": "20:00", "tz": "Asia/Ho_Chi_Minh", "last_aired": 6,
 "scripted": [7,8,9,10,11,12,13,14], "built": [7], "approved_unaired": [7], "buffer": 1, "scripted_ahead": 8,
 "next_air": {"n": 7, "at": "2026-12-13T20:00:00+07:00"}, "unbuilt_next": [8, 9],
 "wk": {"current": "WK-01", "pending": ["WK-02"], "human_until": "WK-02"},
 "casting_pending": [], "fallback_lines": {"F-005": ["thu3"]},
 "channels_video": 4, "cost": {"img": 42000, "budget": 300000, "left": 258000}}
```
Nguồn dữ liệu của `status`:
- trạng thái tập: `POSTS.md` (dòng `F-xxx`);
- tập đã viết: có `SCRIPT.md`; tập đã dựng: có `render.json`;
- `buffer`: số tập `approved`/`scheduled` chưa `published`;
- `channels_video`: số dòng kênh video có Trạng thái `đã nối` trong `mkt/CHANNELS.md`;
- `fallback_lines`: lấy từ `render.json` các tập chưa lên sóng.

### 5.2 Công cụ kho `library/`
- **`batch.py submit|poll|fetch|reject [names…] --lib mkt/series/library [--jobs jobs-F-007.json] [--state batch-F-007.json] [--notes <file>|none] [--mode batch|std]`**
  - Env `JOBS`, `BATCH_STATE`, `IMG_MODEL`, `GEMINI_API_KEY` (env hoặc `.env` gần nhất ở thư mục trên) vẫn dùng như cũ. Giữ logic của `vao-ca/mkt/series/library/tools/batch.py`.
  - `submit` kiểm ngân sách qua `series.py cost check` (exit 5) và kiểm số lần sinh: đọc mọi `batch-*.json`, tên nào đã gửi ≥ `1 + max_regen` lần thì exit 7. Gửi xong ghi dòng COST vào `--notes`. `--notes` là bắt buộc, trừ khi ghi rõ `none` (chỉ dùng trong test).
  - `--mode std` gọi `generateContent` thường: cho 1 hình gấp, đơn giá `img_std`.
  - `reject <name> "<lý do>"`: chuyển `raw/<name>.png` sang `rejected/<name>-<k>.png` và thêm dòng vào mục `## INDEX` của notes (bảng Loại).
  - Env `IZI_GEMINI_BASE` để chỉ sang API giả khi test.
- **`jobs.py add --lib … --jobs jobs-<tag>.json --name <n> --kind char|duo|bg|prop --chars thu[,minh] --aspect 3:4|4:3|9:16 --pose "<tiếng Anh>" [--refs a,b]`**
  - Ghi `prompts/<n>.txt` = khối Prompt khoá của từng nhân vật + pose + khối KEY (char/duo: một người, nền xanh thuần `#00FF00`) hoặc khối BG (bg: không người, không chữ, kín khung), và thêm job vào file jobs.
  - Luật tham chiếu (bài học casting):
    - `char` chỉ nhận refs ở dòng `Refs:` của chính nhân vật đó;
    - `duo` chỉ nhận refs của hai nhân vật;
    - `bg`/`prop` không nhận ref nhân vật.
    Vi phạm thì exit 2.
  - Prompt có cụm thuộc `## Cấm vẽ` của nhân vật thì exit 2.
  - `jobs.py list --jobs …` in danh sách job.
- **`cutout.py --lib … [names…]`**: như bản của Vào Ca, có thêm `--lib`.
- **`style_suffix.txt`**: câu đuôi phong cách do gói A **tự viết mới**. **Không chép** `styles/manga-panels/demo/tools/style_suffix.txt` của lemo-opuscar (CC BY-NC, không được đưa vào sản phẩm thương mại). Nội dung bắt buộc:
  - mực đen trên giấy trắng, nét bút G-pen, mảng xám phẳng (để code thay tram);
  - **"MANGA INK, NOT a photograph"**;
  - không chữ, không bóng thoại, không viền khung, không chữ ký;
  - nhân vật nguyên bản, không giống nhân vật có sẵn;
  - màu đỏ thuần chỉ khi prompt nói rõ.

### 5.3 Khung tập `template/`
Đóng gói từ F-006 (kit.js, film.js, mix.py, build.sh, tools) và F-005 (`prep.py --noacc`), **tổng quát hoá**: thư mục `template/` không được còn chữ nào riêng của Vào Ca (test grep ở §5.6).

| File | Làm gì |
|---|---|
| `index.html` | `@font-face` theo vai `Balloon`, `Heavy`, `Sfx`, `Label`, `Hand` → `fonts/<vai>.woff2`; canvas lấy kích thước từ `episode.json` |
| `kit.js` | Bộ vẽ Manga Panels: panel, tram, đường tốc độ, SFX, bóng thoại ngang, hộp dẫn, camera. Màu `PAPER`/`INK`/`ACC` và kích thước đọc từ `episode.json` (top-level `await fetch('episode.json')`); font theo vai |
| `film.js` | Bộ khung tập. Nạp ảnh theo `tools/images.txt`. Mỗi cảnh trong `beats.json` gọi đúng hàm vẽ trong bảng `SCENES`. Có sẵn cảnh chuẩn `recap` (khung đen viền mềm + nhãn `labels.recap`), `black`, `stamp` (con dấu `labels.stamp` màu `accent` + chữ ký `sign` + dòng `labels.next`), và helper `plate+figure`, `split2`, `flashback` (giấy ố, tram thô, hạt phim, nhãn `labels.flashback`). Tuân hợp đồng của lemo: `window.DUR`, `window.render(t)`, `window.TEXTS(t)` (mọi chữ phải đọc), `window.EV` (foley). Có một tập mẫu 3 cảnh chạy được để test |
| `mix.py` | Nhạc + foley tổng hợp bằng numpy/scipy, dùng `$LIB/core/audio/sfx.py`, không dùng mẫu âm thanh bên thứ ba: ukulele, glock, pad, bass; loại foley dùng chung (`drip`, `thunder`, `rain`, `tick`, `tear`, `bell`, `glass`, `shutter`, `heart`, `harp`, `brush`, `whoosh`, `hit`). Giọng đặt theo `beats.json.voice` + `voice/spans.json`. Lặng theo `beats.json.silence`. Duck nhạc dưới lời. Ra `out/mix.wav` |
| `build.sh` | Một lệnh, chạy lần lượt: beats.py → prep_all.sh → fonts.sh → events.mjs → mix.py → video.mjs → mux.sh → readcheck (tham số từ `SERIES.json.readcheck`, trượt thì exit 1) → cues.py + srt.py → bản giao x264 → poster → contact (thời điểm = giữa mỗi cảnh) → `tools/meta.py`. Tên file giao cố định (§4.6). `LIB` lấy từ env, mặc định `~/lemo-opuscar`; thiếu `core/render/video.mjs` thì exit 3 và in cách cài (`sh <skill lemo-opuscar>/scripts/setup.sh deps voice`). `WORKERS` mặc định 3. `QUICK=1`: 540×960, 12 fps, bỏ STT (dùng cho test). `RENDER_SLOTS` của lemo giữ nguyên |
| `tools/beats.py` | Danh sách cảnh `SC` + danh sách lời `L` → `beats.json`. Tự chèn các dòng chuẩn `lab` (nhãn góc), `stamp`, `next`, `sign` lấy từ `episode.json`. Tên cảnh bắt buộc: `recap` (đầu tập, trừ tập mở mùa), `black` (0,4 s), `stamp` (cuối). Cảnh ngay trước `black` là khung cliffhanger |
| `tools/images.txt` | Mỗi dòng: `<tên trong phim> <tên raw trong kho> [tham số prep.py]`. `#` là chú thích |
| `tools/prep.py` | Tram + chroma key + đổi màu điểm `source_accent` → `accent` (`--key`, `--noacc`, `--width`, `--cell`, `--crop`, `--hi`, `--lo`). Màu đọc từ `episode.json` |
| `tools/prep_all.sh` | Đọc `images.txt`, lấy kho ở `episode.json.library`, gọi prep.py |
| `tools/fonts.sh` | Tải subset Google Fonts (OFL) theo `fonts` của series. Bộ ký tự = mọi ký tự trong `beats.json`, `film.js`, `SCRIPT.md` + ASCII, cộng bảng chữ đủ dấu nếu `lang=vi` |
| `tools/voice.sh [id…]` | Đọc `voice/lines.tsv`, gọi `python3 ../../bin/video/tts.py --engine gemini --model <tts.model> --voice <v> --lang <lang> --text …` (không truyền `--style`). File wav đã có thì giữ, dòng `reuse:` thì chép file. `FALLBACK=1` chỉ có hiệu lực khi `episode.json.air` ≥ hôm nay + 2 ngày; lúc đó thêm `--fallback-model <tts.fallback_model>`. Ghi `voice/models.json` (`{id: model}`). Exit 4 của tts thì dừng, in `TTS_QUOTA`. Cuối lượt gọi `series.py cost add --kind tts --n <số câu không lấy từ cache>` vào `SERIES-NOTES.md` |
| `tools/spans.py`, `tools/stt.py`, `tools/stt_final.py` | Như F-006; ngôn ngữ lấy từ `episode.json`; model Whisper lấy từ env `WM` (mặc định `mobiuslabsgmbh/faster-whisper-large-v3-turbo`) |
| `tools/tighten.py` | Như F-006 (rút khoảng lặng trong một câu TTS) |
| `tools/cues.py` | Như F-006, bỏ ca riêng `sh2`; thay bằng cờ `merge_prev: true` trên dòng trong `beats.py` |
| `tools/meta.py` | Ghi `render.json` (§4.10): đo LUFS bằng ffmpeg `ebur128`; `silent_lines` = cửa sổ của câu có RMS < −45 dBFS; `missing_glyphs` bằng fontTools trên chữ thuộc `TEXTS`; `stt` lấy từ `out/stt_final.txt` nếu có. Kèm `--contact-times` để in thời điểm chụp contact |
| `CREDITS` | Ghi nguồn: code phỏng theo demo Manga Panels của Lemo-Opuscar (LemoLab) — **MIT** (chép nguyên văn thông báo MIT); font OFL; giọng Google Gemini TTS; hình Gemini image; nhạc + SFX tổng hợp bằng code |

### 5.4 Phụ thuộc lemo-opuscar và giấy phép
- Engine **gọi** `$LIB/core/render/{events,video,readcheck,still}.mjs`, `mux.sh`, `srt.py`, `sheet.py`, `$LIB/core/audio/sfx.py`. Không chép `core/` vào plugin.
- Phần chép vào plugin chỉ là **code** phỏng theo demo (MIT, có thông báo trong `CREDITS`).
- **Không** đưa tài liệu lemo (`*.md`, `STYLE.md`, prompt demo, `style_suffix.txt`, đều CC BY-NC) vào plugin. Director được **đọc** `$LIB/styles/manga-panels/STYLE.md` và `$LIB/TECHNIQUE.md` lúc làm phim (được phép khi làm phim của mình), nhưng không chép nội dung vào plugin.
- Sổ phim Vào Ca hiện có bản `_suffix.txt` chép từ lemo. Để nguyên trong workspace vì giấy phép cho phép dùng để làm phim của mình. Tập mới dùng suffix nào là do `_suffix.txt` của từng sổ quyết định.

### 5.5 `check-tools.sh` (`scripts/video/`)
Thêm các dòng (vẫn luôn exit 0):
- `lemo-opuscar: <LIB> ok | chưa (sh …/setup.sh deps voice)`;
- `node: vXX`;
- `lemo .venv: numpy scipy soundfile faster_whisper ok | thiếu <…>`;
- `GEMINI_TTS_MODEL: có | chưa`.

### 5.6 Test `scripts/series/tests/run.sh`
Cùng kiểu với `scripts/video/tests/run.sh`: không mạng, không khoá, chạy trong thư mục tạm, in `PASS n/n`, có FAIL thì exit 1. Phần cần LIB thì SKIP khi thiếu LIB. Fixture ở `tests/fixtures/`: series giả "Phim thử", app giả "AppThử", 2 nhân vật `aa`, `bb`, một tập `F-002-thu`; ảnh và giọng giả sinh lúc chạy bằng Pillow/ffmpeg.

Các mục test:
1. `py_compile` mọi `.py`; `bash -n` mọi `.sh`; `node --check` mọi `.js` (chép sang `.mjs` tạm vì là ES module).
2. `grep -rniE "vào ca|vao ca|chuyện làm ca|0B8A3E|hẻm|thu19|khang|minh|camonquykhach" template/` không ra gì.
3. `series.py init` (mới và `--adopt` không ghi đè), `new`, `scaffold` (không ghi đè `film.js`; `--force-engine` chỉ ghi đè đúng nhóm file).
4. `check --script` trên fixture sạch thì exit 0. Bốn ca bẩn đều exit 6 với đúng mã: tên app trong lời → `P4`; dòng FACTS bị nói ngược → `P2`; giọng trong `lines.tsv` lệch `characters/` → `P6`; nhân vật chưa có hồ sơ → `NEED_CASTING`.
5. `check` với `render.json` giả: có `fallback_lines` và `--air` trong 24 h → `P6`; `silent_line` → `P7`; `over_60s`/`no_stamp` → `P8`; `missing_glyph` → `P3`; thiếu VERDICT → `P5`.
6. `merge` hai notes theo thứ tự ngược: CONTINUITY xếp đúng thứ tự tập, COST đánh lại số và tổng tháng đúng, chạy lại lần hai không đổi file (so sha1), `MERGED:` đã đổi.
7. `cost add/month/check`: vượt trần → exit 5; `pending_img` có tính notes chưa merge.
8. `jobs.py` vi phạm luật refs → exit 2; prompt chứa cụm `Cấm vẽ` → exit 2.
9. `batch.py submit` với API giả (`IZI_GEMINI_BASE`, máy giả lập trong `tests/`) ghi dòng COST vào notes; tên đã sinh 3 lần → exit 7; `reject` chuyển file sang `rejected/`.
10. (Cần LIB) `QUICK=1 sh build.sh` trên tập mẫu của template: có `episode.mp4` 540×960, có luồng audio với `max_volume` > −40 dB, readcheck exit 0, có `contact.jpg` và `render.json` (đủ khoá, `flags` không có `no_audio`).

---

## 6. `tts.py` (gói A, file `scripts/video/tts.py`)

Giữ nguyên giao diện cũ (make-reel import `synthesize`/`synth_one`). Tham số mới chỉ thêm ở cuối, dạng keyword-only.

1. **`--model <id>`**: model Gemini cho lần gọi này. Thứ tự ưu tiên: `--model` > env/`.env` `GEMINI_TTS_MODEL` > dò ListModels (như cũ). Engine khác bỏ qua tham số này. **Khoá cache phải chứa model thực dùng** (hiện chỉ chứa env).
2. **Hạn mức ngày**:
   - Đếm mỗi request `generateContent` gửi thành công vào `$IZI_CACHE_DIR/tts-usage.json`. Khoá đếm = `sha256(key)[:8]` + model + ngày theo giờ `America/Los_Angeles` (Google reset lúc 0:00 PT = 15:00 giờ VN).
   - Trần lấy từ `GEMINI_TTS_DAILY_LIMIT` (mặc định 100).
   - Đếm đã ≥ trần thì coi như `quota_day`, không gửi request.
   - HTTP 429 có `PerDay`/`per day`/quotaId chứa `PerDay` thì là `quota_day`: không chờ 60 s, đặt bộ đếm = trần. 429 theo phút vẫn chờ rồi thử lại như cũ.
3. **`quota_day` khi không có `--fallback-model`**: exit `4`, stdout `{"error":"quota_day","model":"…","used":100,"limit":100,"reset_at":"<ISO giờ máy>","tried":["gemini"]}`. Ở `--engine auto` (make-reel) thì vẫn lùi sang engine kế như cũ, ghi lý do vào `errors`.
4. **`--fallback-model <id>`**: chỉ khi model chính `quota_day` mới đọc lại đúng câu đó bằng model này; JSON thêm `"model": "<model phụ>", "model_fallback": true`. **Không có env tự lùi.** Phải truyền cờ rõ ràng, và chỉ `voice.sh` truyền khi tập là tập đệm (§5.3).
5. **`--usage [--model <id>]`**: in `{"day":"2026-12-06","tz":"America/Los_Angeles","reset_at":"…","models":{"<m>":{"used":87,"limit":100}}}`, rồi exit 0.
6. **Sửa `--style`**:
   - Bỏ `STYLE_PROMPT` ("Say in a … tone"). Với Gemini, style thành thẻ inline `[<style>] ` đặt đầu câu, nếu câu chưa mở bằng `[`.
   - Style có ký tự ngoài ASCII (vd "nữ miền Nam…") thì bỏ, không gửi, JSON thêm `"warnings": ["style_non_english_dropped"]`.
   - Chirp/FPT/ElevenLabs/edge bỏ qua style như cũ.
   - `voice-test.sh` giữ style tiếng Anh như đang có.
7. Docstring đầu file cập nhật đủ cờ, env và mã thoát (`0` ok · `1` mọi engine lỗi · `2` sai tham số · `3` thiếu khoá · `4` hết hạn mức ngày).
8. Test thêm vào `scripts/video/tests/run.sh`, mở rộng `mock_api.py`:
   - mock ghi lại body request;
   - model `quota-model` trả 429 PerDay;
   - các trường hợp: `--style "cheerful"` → text gửi đi mở bằng `[cheerful] ` và không chứa `Say in a`; style tiếng Việt bị bỏ kèm warning; `--model` đi vào URL; `quota-model` không có fallback → exit 4 + JSON `quota_day`; có `--fallback-model ok-model` → `model_fallback: true`; `--usage` đếm đúng; `GEMINI_TTS_DAILY_LIMIT=1` → lần 2 ra `quota_day` mà không gửi request (mock đếm số lần gọi).
   - Mọi test cũ vẫn PASS.

---

## 7. Luồng chi tiết

### 7.1 Chủ nhật (hoặc khi thiếu kịch bản) — showrunner
- **Khi nào chạy** (`series.py status`):
  - Chủ nhật theo giờ địa phương và `scripted_ahead ≤ 7`: viết các tập chưa có SCRIPT của dàn đang dở, rồi viết **trọn dàn kế tiếp**;
  - ngày khác mà `scripted_ahead < 4`: chạy ngay, cũng theo cách đó.

  Vào Ca 07/12: viết Tập 7 (dàn WK-01) và WK-02 (tập 8–14). 14/12: viết WK-03.
- **Trình tự**:
  1. showrunner `week` viết `weeks/WK-nn.md` + `series.py new` ×7 + `SCRIPT.md`, chạy `series.py check --script` cho từng tập.
  2. Có nhân vật mới thì casting (§7.4) trước khi báo xong.
  3. `localizer` L1 cả lô 7 SCRIPT.
  4. `reviewer` (`model: "opus"`) chấm dàn (§8.3) → `reviews/WK-nn.md`.
  5. Qua cổng dàn:
     - WK ≤ `SERIES_HUMAN_UNTIL` (mặc định `WK-02`): anh duyệt;
     - sau đó, dưới công ty: CEO trả lời QUYẾT;
     - chạy riêng (không công ty): tự duyệt khi reviewer ≥80 và không trượt cứng;
     - dàn có kèm `SEASON-<s+1>.md` (mùa mới): luôn chờ anh.
  6. Dàn được duyệt thì `STATUS: approved`, tập vào POSTS với trạng thái `draft`.
- Dàn chưa duyệt thì director **không** dựng tập của dàn đó.
- Showrunner được sửa SCRIPT của tập chưa dựng khi `WEEKLY_REPORT ## Phim` yêu cầu (vd đổi nhịp mở đầu). Sửa xong thì chạy lại L1 cho tập đó.

### 7.2 Mỗi ngày (tick) — đệm và dựng
1. `series.py status` → điều phối quyết.
2. Đệm mục tiêu: `buffer ≥ 2`. App không có kênh video `đã nối` (`channels_video = 0`): đệm tối đa **3** tập, đủ thì ngừng dựng, chỉ tick (§7.8).
3. `buffer < 2` → giao `director` cho các tập trong `unbuilt_next` theo thứ tự số tập: tối đa **2 tập/ngày/khoá TTS**, mỗi agent một tập. Điều kiện cho từng tập:
   - dàn của tập đã `approved`;
   - không còn nhân vật trong `casting_pending`;
   - `loc.md` có VERDICT L1;
   - `tts.py --usage --model <tts.model>` còn ≥ (số câu × 1,3);
   - `series.py cost check --img <số hình mới>` không ra exit 5.
4. Director DONE → `localizer` L2 (caption) → `reviewer` (Sonnet) → APPROVE → điều phối chạy `series.py merge --mkt mkt <notes của tập>` → áp cổng tập:
   - tập thuộc WK ≤ `SERIES_HUMAN_UNTIL`, hoặc `REVIEW_MODE: review-all`: `needs_human: yes — duyệt phim` và vào Hàng đợi duyệt;
   - còn lại: tự đăng.
5. `publisher` lên lịch các tập `approved` chưa có `needs_human` vào `SERIES_SLOT` của ngày trống kế tiếp, tối đa 7 ngày tới, tập nhỏ đăng trước. Không bao giờ đăng tập n+1 khi tập n chưa đăng.
6. Mỗi lượt cập nhật dòng `SERIES_STATUS:` trong STATE.

### 7.3 Song song
- Mỗi tập dùng file job riêng: `JOBS=jobs-F-007.json BATCH_STATE=batch-F-007.json` (hoặc cờ). Casting dùng `<tag>` = `cast-<id>`.
- Director chỉ ghi trong thư mục tập của mình, trong `library/raw|prompts|rejected` (tên ảnh mới mở đầu bằng `ep<n>_`) và file jobs/batch có tag của mình.
- Mọi thay đổi sổ chung đi qua `SERIES-NOTES.md` rồi `series.py merge`; merge có khoá `mkt/series/.lock`.
- `series.py check` của tập n đọc `FACTS.tsv` cộng mục FACTS trong notes **chưa merge** của các tập nhỏ hơn n. Nhờ vậy hai tập liền nhau dựng song song vẫn thấy sự thật của nhau.
- Showrunner và `merge` không chạy cùng lúc trên một app (điều phối kiểm `Agent đang chạy`). Showrunner tự chạy `merge` cho casting notes của mình ở cuối lượt.

### 7.4 Casting nhân vật mới (showrunner)
SCRIPT có `char_id` chưa có trong `characters/` thì phải casting trước khi director dựng:
1. Viết `characters/<id>.md` đủ §3.5. Trang phục khoá phải khác bóng dáng của mọi nhân vật đã có.
2. Vẽ 3 phương án casting (`jobs.py --kind char`, không ref hoặc chỉ ref của chính nhân vật đó, **không bao giờ** ref bối cảnh) qua `batch.py` với tag `cast-<id>`. Chọn một, thu nhỏ còn 768 px vào `refs/<id>_ref.jpg` (+ `<id>_full.jpg` nếu có hình toàn thân), ghi dòng `Refs:`.
3. Vẽ kho 6–9 biểu cảm, chỉ dùng ref của nhân vật đó. Soát từng hình theo hồ sơ.
4. Thử giọng: 3–4 giọng Gemini × 2 câu tiêu biểu (`tts.py --engine gemini --model <tts.model>`) → `voice-cast/`, kiểm bằng Whisper (`tools/stt.py` của một tập bất kỳ, hoặc `$LIB/core/tts/asr_check.py`) + cao độ trung vị. Chọn giọng nghe đúng chữ, đúng tuổi và giới. Ghi bảng thử vào hồ sơ, đặt `Giọng: gemini/<tên>`.
5. Ghi `casting/<id>-NOTES.md` (INDEX + COST), rồi `series.py merge`.

Báo `CASTING: <id> xong`. Director gặp nhân vật chưa casting thì báo `NEED_CASTING: <id>`.

### 7.5 Kiểm continuity và kiểm tự động (`series.py check`)
Văn bản được kiểm, chuẩn hoá NFC:
- SCRIPT §3 (cột Chữ) + §4;
- `voice/lines.tsv`;
- `text` trong `beats.json`;
- `caption.md`;
- `library/prompts/<ảnh mới của tập>.txt`.

| Kiểm | Mã khi trượt |
|---|---|
| Văn bản khớp `sai_regex` của một dòng FACTS có `từ_tập < n` | `P2` |
| Có tên trong `SERIES.json.app_names` ở lời, chữ trên hình hoặc caption (trừ dòng `sign` của con dấu và mục `## Bình luận đầu`) | `P4` |
| Giọng trong `lines.tsv` ≠ `Giọng:` của `characters/<char_id>.md`; `render.json.tts.engine` là edge; `fallback_lines` khác rỗng mà `--air` cách bây giờ ≤24 h | `P6` |
| `char_id` chưa có hồ sơ | `NEED_CASTING` (chỉ báo; ở `--script` là lỗi chặn) |
| Prompt ảnh mới chứa cụm `## Cấm vẽ`; ảnh mới > `max_new_per_episode` | `P1` (cấm vẽ) · cảnh báo `new_images>3` |
| `missing_glyphs` khác rỗng; chữ trên hình (bỏ `|`, gộp khoảng trắng) không nằm trong SCRIPT/loc.md; chuỗi không ở dạng NFC | `P3` |
| Thiếu VERDICT L1 hoặc L2 trong `loc.md` | `P5` |
| `readcheck` ≠ `ok`; `silent_lines` khác rỗng; `stt.missed` khác rỗng; `has_audio` sai | `P7` |
| Kích thước ≠ `SERIES.size`; dài > `max_s`; thiếu `recap` (n ≥ 2, không phải tập mở mùa), `black` hoặc `stamp` | `P8` |

Output: `{"id","hard":["P2: …"],"warn":[…],"need_casting":[…]}`. Có `hard` thì exit 6. Director chạy trước khi báo DONE; reviewer chạy lại.

### 7.6 Hình vẽ
- ≤3 hình mới/tập (`ep<n>_<tên>`), luôn qua `jobs.py` + `batch.py` (Batch, nửa giá; `--mode std` chỉ khi gấp, kèm lý do trong notes).
- Ref chỉ có chính nhân vật đó; suffix có "MANGA INK, NOT a photograph".
- Mỗi hình **sinh lại tối đa 2 lần** (`batch.py` chặn lần thứ 4 bằng exit 7). Vẫn hỏng thì ghép bằng code từ kho, cắt hoặc sửa bằng code (như `darkdial.py`), hoặc đổi khung. Ghi vào `TREATMENT.md`.
- Hình hỏng thì `batch.py reject` (lý do ghi vào notes).
- Vật màu điểm vẽ đỏ thuần, `prep.py` đổi sang `accent`. `--noacc` cho hình không được có màu điểm.

### 7.7 Hạn mức TTS
- Model chính của series là `SERIES.json.tts.model`. Trước khi dựng, director xem `tts.py --usage`.
- Không đủ hạn mức thì báo `TTS_QUOTA: <model> <còn>/<limit> mở lại <HH:MM>`. Điều phối không giao tập khác trên cùng khoá, chờ tick sau giờ mở lại.
- **Tập sắp đăng** (lên sóng < hôm nay + 2 ngày) chỉ được dùng model chính. Đọc thiếu thì chờ, ngày trống thì lùi lịch (§7.9).
- **Tập đệm** (lên sóng ≥ hôm nay + 2) được `FALLBACK=1 sh tools/voice.sh`. Các câu đọc bằng model phụ vào `render.json.tts.fallback_lines`; director báo `FALLBACK_LINES: F-xxx <id…>`. Điều phối giao director đọc lại bằng model chính trước khi tập vào cửa sổ 24 h, và `status` liệt kê các câu này. Còn câu model phụ trong cửa sổ 24 h là P6.
- Không dựng quá 2 tập/ngày trên một khoá. Một tập dùng 20–30 câu, tính cả đọc lại.

### 7.8 Ngân sách ảnh (`IMG_BUDGET_MONTH`)
- Dòng STATE `IMG_BUDGET_MONTH: <₫>` (mặc định 300000 khi `series init`). Trần chỉ áp cho **ảnh** (`img_batch`, `img_std`). TTS ghi COST nhưng không bị chặn (≈₫100/câu).
- Dưới trần thì tự chi, không G5. `batch.py submit` tự chặn bằng `cost check` (exit 5); director/showrunner báo `BUDGET_OVER: tháng <m> ₫<đã + chờ + dự kiến> > ₫<trần>`.
- Điều phối ghi:
  - dưới công ty: `NEED_HUMAN Loại: QUYẾT`, `Phương án: a) nâng IMG_BUDGET_MONTH lên ₫<x> (G5) · b) tháng này dựng bằng kho, 0 hình mới`, `Khuyên: a nếu còn casting cần làm`, `Dự phòng: b`;
  - chạy riêng: một dòng `Việc người thật`, rồi chạy b.

  Phương án b không chặn: director dựng bằng kho và code.
- Nạp tiền vào AI Studio hay bật billing mới luôn là G5 (anh làm).

### 7.9 App chưa có kênh · tập bị loại · lùi lịch
- **Chưa có kênh video `đã nối`** (vd Geomsu): tập vẫn qua director → localizer → reviewer → `approved`. Publisher để nguyên và báo `chờ kênh`. Đệm tối đa 3 tập. Kênh mở thì publisher đăng từ tập nhỏ nhất, 1 tập/ngày lúc `SERIES_SLOT`. Thoại ngôn ngữ ≠ vi mà chưa có người bản xứ thật soát thì để `needs_human: yes — chờ người bản xứ` (như V-013).
- **`/mkt reject F-xxx "<lý do>"`**: POSTS `rejected` (đã lên lịch thì publisher huỷ). Điều phối giao showrunner (`fix F-xxx` nếu lỗi kịch bản) hoặc director (nếu lỗi dựng) làm lại **cùng F-ID**. Làm lại xong quay về `review`.
- **Lùi lịch**: ngày đến hạn mà tập kế tiếp chưa `approved` (hoặc chưa được anh duyệt) thì không đăng gì ở slot đó. Publisher dời mọi tập đã lên lịch sau đó +1 ngày và báo `SLOT_SHIFT`. Không đăng bù hai tập một ngày.

---

## 8. Thang chấm tập phim (`REVIEW.md`, gói C; reviewer, gói D)

### 8.1 Năm trục (100 điểm, ngưỡng 80, không trục nào dưới 50%)
| Trục | Điểm | Sàn | Kiểm |
|---|---|---|---|
| **Hook 2 s** | 20 | 10 | 0–2 s là hồi tưởng `TẬP n−1` (đúng một hình cliffhanger tập trước + hộp ≤6 chữ, có thể kèm câu cũ); tới 2,0 s có âm thanh lạ hoặc câu mới; frame 0 có nhãn góc series. Tập mở mùa: vật chính + âm thanh ≤2 s |
| **Hài / cảm xúc** | 20 | 10 | ≥2 gag tự buồn cười khi xem lẻ; tỷ lệ hài/drama theo SCRIPT và BIBLE §3b (tập ấm ≤45% drama); khóc thật ≤2 s; chuyển hài–drama ≤3 lần; nhịp (間) trước cú lật |
| **Cliffhanger** | 20 | 10 | Câu hỏi bỏ ngỏ có rủi ro thật; cắt đúng lúc căng (câu bị cắt hoặc hình sốc); đen lặng 0,4 s; con dấu + `Tập n+1 · <tên>` không hé nội dung; SEASON/WK có chỗ trả lời ở tập sau |
| **Nhất quán nhân vật + continuity** | 20 | 10 | Mặt, tóc, trang phục khoá trên `contact.jpg` đúng `characters/*.md` + `refs/`; giọng đúng hồ sơ; không nói ngược CONTINUITY; `series.py check` không có `warn` continuity |
| **Không quảng cáo lộ liễu + đúng luật** | 20 | 10 | Thương hiệu chỉ ở con dấu cuối; caption đúng mẫu tiêu đề, không tên app (tên app chỉ ở bình luận đầu/bio); cờ AI = yes; không tên đối thủ thật, không số tiền lương, không từ cấm STRATEGY; không bạo lực, không sến; ≤60 s |

### 8.2 Trượt cứng P1–P8 (REQUEST_CHANGES bất kể điểm)
| Mã | Trượt khi | Đo bằng |
|---|---|---|
| **P1** | Nhân vật sai ngoại hình hoặc trang phục khoá (mặt khác người, sai màu áo, mất dấu nhận diện); prompt ảnh mới chứa cụm `Cấm vẽ` | `contact.jpg` so với `refs/` + hồ sơ; `check` |
| **P2** | Nói ngược CONTINUITY/FACTS | `check` + đọc CONTINUITY |
| **P3** | Chữ trên hình sai dấu hoặc sai chính tả, thiếu glyph (ô vuông), chữ không khớp SCRIPT đã soát | `check` + nhìn contact |
| **P4** | Thoại hoặc chữ thân phim nêu tên app, demo app, CTA; thương hiệu ngoài con dấu cuối; tên app trong caption | `check` |
| **P5** | Thiếu `loc.md` VERDICT L1 hoặc L2 | `check` |
| **P6** | Giọng sai: edge-tts/Microsoft; nhân vật không đúng giọng khoá; còn câu đọc bằng model phụ trong tập lên sóng ≤24 h | `render.json` + `check --air` |
| **P7** | Readcheck trượt; một câu im lặng hoặc STT bản cuối không nghe ra; không có tiếng | `render.json`, `out/readcheck.txt`, `out/stt_final.txt` |
| **P8** | Sai kỹ thuật: không phải 1080×1920, dài >60 s, thiếu hồi tưởng (n ≥ 2) / đen / con dấu | `render.json` + `ffprobe` |

`reviews/F-xxx.md`:
```
ID: F-007 · Tập 7 · Điểm: 86 (Hook 18 · Hài 17 · Cliff 18 · Nhất quán 17 · Luật 16)
HARD: none | P1 (Vy mất kính ở khung 6), P7
check: series.py check OK | <dòng hard/warn>
VERDICT: APPROVE | REQUEST_CHANGES | HOLD (needs_human)
Phải sửa: …   Nên sửa: …
```

### 8.3 Chấm dàn tuần (reviewer Opus, `reviews/WK-nn.md`)
- Mỗi SCRIPT chấm trên giấy theo 5 trục §8.1. Trục Nhất quán chấm theo hồ sơ + CONTINUITY + `check --script`.
- Cả dàn chấm thêm: mạch tuyến ngầm, tỷ lệ hài/drama của tuần, nhịp tập ấm, số hình mới so với ngân sách.
- Điểm dàn = trung bình các tập. Dàn ≥80, không tập nào <70, không tập nào có P2/P4 trên giấy thì `Khuyên: duyệt`.
- Cùng lượt Opus soát lại các tập đã lên sóng trong tuần (độ trôi nhân vật/giọng, bình luận phản ứng) → mục `## Soát lại tuần` của cùng file.

---

## 9. Agent mới (gói B)

### 9.1 `agents/showrunner.md`
Frontmatter:
```
name: showrunner
description: Showrunner phim manga nhiều tập — viết và giữ sổ phim mkt/series/ (BIBLE, SEASON, dàn tuần WK-nn, SCRIPT.md từng tập), casting nhân vật mới (hồ sơ characters/<id>.md, giọng Gemini khoá qua voice-cast, kho hình qua Gemini Batch), giữ CONTINUITY/FACTS, luật drama (hook 2s, cliffhanger, ~70/30 hài–drama, phản diện thua vì bằng chứng, không tên app); chạy Chủ nhật hoặc khi kịch bản trước < 4 tập; không dựng phim, không đăng. Dùng ở chế độ series của /mkt.
tools: Read, Glob, Grep, Bash, Write, Edit, WebSearch, WebFetch
model: claude-opus-5-5
effort: high
```
Thân:
- **Đọc trước**: playbook `SERIES.md`, `REVIEW.md` (§ tập phim, P1–P8), sổ phim (BIBLE, SEASON, CONTINUITY, FACTS, characters, INDEX), `WEEKLY_REPORT.md ## Phim`, `creative/COMMENTS.md` (bình luận "tập sau", giả thuyết của người xem), `swipe/SWIPE.md` (mẫu phim ngắn dọc), STATE (`SERIES_*`, `IMG_BUDGET_MONTH`, `NƯỚC`, `NGÔN NGỮ`).
- **Chế độ** (điều phối ghi trong prompt):
  - `bootstrap` (series mới: BIBLE, SEASON-1, 2–4 nhân vật chính, casting + kho đầu tiên ~25–35 hình gồm 4–6 bối cảnh, WK-01);
  - `adopt` (sổ có sẵn: điền `FACTS.tsv` từ CONTINUITY, thêm dòng `ID:/Giọng:/Refs:`, khối Prompt khoá và mục `Cấm vẽ` vào hồ sơ cũ, tạo `weeks/WK-01.md` từ SEASON);
  - `week` (§7.1);
  - `fix F-xxx`;
  - `cast <id>`;
  - `season` (mùa mới).
- **Luật viết**: luật drama BIBLE §3b; mỗi tập tự đứng được; không tên app/CTA trong phim; chữ đủ dấu; số viết bằng chữ trong lời; thẻ cảm xúc tiếng Anh ở đầu câu; lời mỗi câu vừa khung (vi ~14 ký tự/s); ≤3 hình mới/tập, ưu tiên ghép từ kho; dài 38–46 s; sự thật mới ghi ở đầu SCRIPT.
- Ghi dàn và chi dự kiến; `series.py cost check` trước khi casting.
- **Không**: dựng phim, sửa `CONTINUITY.md`/`FACTS.tsv`/`INDEX.md`/`COST.md` bằng tay (chỉ qua `merge`), đăng bài, hỏi người.
- **Báo cáo** (≤20 dòng):
  ```
  STATUS: DONE | PARTIAL | BLOCKED
  WK_READY: WK-02 (tập 8–14) | none
  SCRIPTS: <scripted_ahead sau lượt>
  CASTING: <id> xong | chờ (<lý do>) | none
  SEASON_NEW: S2 | none
  COST: ảnh ₫<x> (<k> hình) · tháng ₫<y>/₫<z> | BUDGET_OVER: …
  CHECK: series.py check --script 7/7 sạch | <tập: lỗi>
  NEXT: localizer L1 F-008…F-014
  ```

### 9.2 `agents/director.md`
Frontmatter:
```
name: director
description: Đạo diễn dựng một tập phim manga lồng tiếng từ SCRIPT.md bằng engine mkt/bin/series (template Manga Panels trên lemo-opuscar): ghép khung từ kho hình, ≤3 hình mới qua Gemini Batch, lồng tiếng Gemini TTS theo giọng khoá (không edge-tts, model phụ chỉ cho tập đệm), nhạc + SFX bằng code, readcheck, Whisper, contact sheet soát bằng mắt, series.py check; xuất episode.mp4, poster, contact, srt, caption, render.json, ghi SERIES-NOTES.md (không ghi thẳng sổ phim). Mỗi agent một tập. Sửa theo reviewer.
tools: Read, Glob, Grep, Bash, Write, Edit
model: claude-sonnet-5-5
effort: medium
```
Thân:
- **Đọc trước**: `SCRIPT.md`, `loc.md`, `episode.json`, playbook `SERIES.md` (§ dựng), BIBLE §4 và §6, hồ sơ của nhân vật trong tập, `library/INDEX.md`, F-xxx tập trước (`beats.json`, `film.js` để nối hồi tưởng), `$LIB/styles/manga-panels/STYLE.md` (chỉ đọc).
- **Điều kiện vào**: thiếu điều kiện nào thì dừng và báo đúng tín hiệu: `NEED_CASTING`, `NEED_LOC`, dàn chưa duyệt, `TTS_QUOTA`, `BUDGET_OVER`.
- **Quy trình** (§7.2–7.7):
  1. `series.py scaffold`;
  2. `images.txt`;
  3. hình mới (`jobs.py` → `batch.py submit/poll/fetch` với `--notes`, soát, `reject` + sinh lại ≤2);
  4. `lines.tsv` từ SCRIPT §4 (đúng chữ đã soát) → `voice.sh` → `spans.py` → `tighten.py`;
  5. `beats.py`, `film.js` (cảnh theo bảng khung), `mix.py`;
  6. `sh build.sh`;
  7. mở `contact.jpg` và stills soát bằng mắt (nhân vật, chữ, nhịp), sửa ≤3 vòng;
  8. `series.py check <dir> --air <air>` sạch;
  9. ghi `caption.md`, `SERIES-NOTES.md`, `METRICS.md`, `CREDITS`, `TREATMENT.md` (khi có quyết định dựng đáng ghi);
  10. dòng POSTS → `review`.
- **Không**: viết lại cốt truyện (khác SCRIPT thì ghi lý do vào TREATMENT và báo), sửa file chung của sổ phim, dùng edge-tts, truyền `--style`, `FALLBACK=1` cho tập sắp đăng, vẽ hình thứ 4.
- **Báo cáo**:
  ```
  STATUS: DONE | PARTIAL | BLOCKED
  DID: F-007 (42,3 s, 18 câu, 2 hình mới, check sạch, 38 phút)
  NEED_LOC: F-007 caption | none
  FALLBACK_LINES: none | F-009 thu4 k2
  TTS_QUOTA / NEED_CASTING / BUDGET_OVER: none | …
  COST: ₫<x> (ảnh ₫, TTS ₫)
  NEXT: …
  ```

---

## 10. Agent cũ — đổi gì, giữ gì (gói D)

| Agent | Đổi | Giữ |
|---|---|---|
| `video` | Description và thân: chỉ dựng make-reel cho **store, landing, quay màn hình app** (V-xxx) và phim đinh lemo-opuscar (`L-xxx`, trước là F-xxx). Ở chế độ `SERIES: on` **không đăng make-reel lên kênh video MXH**. Bỏ các câu "1 video/ngày" | Toàn bộ quy trình make-reel, A1–A10, screenrec, b-roll |
| `reviewer` | Model `claude-sonnet-5-5` effort `medium` (đóng tuần do điều phối truyền opus). Thêm mục **Tập phim**: chạy `series.py check`, đọc `render.json`, mở `contact.jpg` + `refs/`, đọc SCRIPT, loc.md, `out/readcheck.txt`, `out/stt_final.txt`; chấm §8.1, trượt cứng P1–P8, mẫu §8.2. Thêm mục **Dàn tuần** (§8.3). Báo cáo thêm dòng `HARD:` | Thang 5 trục + A1–A10 cho make-reel và bài chữ |
| `publisher` | Model `claude-haiku-5-5` effort `medium`. Thêm mục **Tập phim**, viết từng bước máy móc: (1) chỉ đăng tập `approved` và `needs_human` = `no`, đúng thứ tự số tập; (2) `scheduled_at` = `SERIES_SLOT` (giờ địa phương `NƯỚC`, đổi sang UTC) trên **mọi** kênh video `đã nối` cùng lúc, cùng file `episode.mp4`, thumbnail `poster.jpg`; (3) caption theo mục từng kênh trong `caption.md`, YouTube title = `Tiêu đề`, cờ AI luôn true; (4) bình luận đầu chép nguyên `## Bình luận đầu` vào QUEUE (như cũ); (5) sau khi đăng, nếu có Quyền tự làm: thêm vào playlist YouTube và TikTok tên `<SERIES.title>` qua Chrome, không được thì `HUMAN_TODO` một lần/tuần; (6) không có kênh thì để `approved` và báo `chờ kênh`; (7) ngày trống thì dời lịch các tập sau +1 ngày và báo `SLOT_SHIFT`; (8) `BUFFER:` đếm theo tập. Không đổi giờ, không tự chọn tập | Mọi luật đăng, nối kênh, Chrome cũ cho bài chữ/khác |
| `analyst` | Thêm tool `mcp__claude-in-chrome__*` (retention ở TikTok Studio/YouTube Studio cần Chrome; bản cũ ghi "qua Chrome" mà thiếu tool). Thêm bảng **Phim theo tập** (§12.6), mục `## Phim` trong WEEKLY_REPORT (mốc quyết định, đề xuất `SLOT:`), dòng báo cáo `SERIES_DECISION:` và `SLOT:` | Mọi bảng cũ |
| `localizer` | Thêm **tập phim**: L1 trên SCRIPT §3 cột Chữ + §4 (giữ thẻ `[…]` tiếng Anh, số viết bằng chữ, xưng hô theo `characters/*.md`, độ dài câu vừa khung); L2 trên `caption.md`; ghi `loc.md` mẫu §4.3. Được sửa trực tiếp chữ và lời trong SCRIPT/caption, không đổi ý, không đổi khung | Mọi luật cũ |
| `creative` | Ở `SERIES: on`: SWIPE tuần nhắm **phim ngắn dọc, truyện tranh lồng tiếng, manga dub** đúng ngôn ngữ thị trường (khuôn ghi `phim`; cột "vì sao thắng" nói rõ cơ chế hook/cliffhanger) để showrunner dùng. Đọc COMMENTS và gom bình luận "tập sau"/giả thuyết cho showrunner. Brief `brief.md` chỉ còn cho make-reel V-xxx. Thư viện nhạc chỉ cần khi có make-reel (phim tự tổng hợp nhạc) | SWIPE, HOOKS, COMMENTS, luật bản quyền |
| `strategist` | STRATEGY `## Series` trỏ về `mkt/series/BIBLE.md` (showrunner là chủ). CALENDAR: kênh video mỗi ngày = tập phim lúc `SERIES_SLOT`, không lên lịch make-reel cho MXH. App trên tài khoản chung `tt:vn`: đọc `SERIES_SLOT` của các app khác (`../*/mkt/STATE.md`, chỉ đọc), đề xuất slot cách ≥30 phút qua dòng báo cáo `SLOT:` (điều phối ghi STATE). Tập phim tính vào nhóm giải trí của tỷ lệ nội dung | Mọi việc khác |
| `engager` | Không đổi | — |

Mọi agent khác không đổi.

---

## 11. Playbook

### 11.1 `skills/mkt-playbook/SERIES.md` (mới, gói B)
Mục lục bắt buộc:
1. Phim là gì và vì sao (quyết định của anh);
2. Cấu trúc `mkt/series/` + ai ghi gì (§3, bảng quyền ghi);
3. Định dạng: SERIES.json, BIBLE, SEASON, WK, characters (khuôn đủ), CONTINUITY + FACTS, INDEX, COST;
4. Thư mục tập + định dạng file (§4);
5. Luồng tuần/ngày, cổng duyệt, song song (§1, §7.1–7.3);
6. Casting (§7.4);
7. **Bài học vẽ ảnh**: ref chỉ của chính nhân vật; "MANGA INK, NOT a photograph"; nền xanh thuần cho nhân vật; vật màu điểm vẽ đỏ thuần; tối đa 2 lần sinh lại; ghép bằng code trước khi vẽ mới; Batch nửa giá; không đưa ref bối cảnh vào hình nhân vật;
8. Giọng: Gemini, khoá theo hồ sơ, thẻ inline, không `--style`, không edge, hạn mức, model phụ chỉ cho tập đệm (§7.7);
9. Luật chi tiền: trần ảnh tháng, ghi mọi lần gọi (§7.8);
10. App chưa có kênh, loại tập, lùi lịch (§7.9);
11. Lệnh engine (`series.py`, `batch.py`, `jobs.py`, `build.sh`, `voice.sh`) dạng bảng tra.

Không chép tài liệu lemo-opuscar.

### 11.2 Sửa playbook cũ (gói C)
- **`REVIEW.md`**: thêm phần "Tập phim" (§8.1, §8.2, mẫu `reviews/F-xxx.md`) và "Dàn tuần" (§8.3). Câu mở đầu ghi rõ: tập phim dùng thang này, make-reel và bài chữ dùng thang cũ.
- **`CHANNELS.md`**:
  - Mục "Nhịp video" thêm khối **Chế độ series**: 1 tập/ngày/app lúc `SERIES_SLOT` (mặc định 20:00 giờ địa phương), mọi kênh video cùng lúc, cùng file. Đây là **ngoại lệ** của luật "lệch ≥2 giờ / biến thể hook" (anh quyết 2026-12-06). Đệm ≥2, app không kênh thì đệm tối đa 3. Tiêu đề `<tên phim> #<n>: <hook>` + hashtag series. Link store ở bình luận đầu + bio, không ở phim và caption. Cờ AI luôn yes.
  - Mục tài khoản chung: slot phim của các app cách nhau ≥30 phút.
  - Mục "Giờ đăng mặc định": analyst đề xuất đổi `SERIES_SLOT` sau tuần 1.
  - Make-reel không đăng kênh video MXH khi `SERIES: on`.
- **`TRACKER.md`**:
  - Cây `mkt/` thêm `series/` (trỏ `SERIES.md`), `videos/F-xxx-<slug>/` (tập phim), `videos/L-xxx-<slug>/` (phim đinh).
  - Mẫu STATE thêm 6 khoá §12.1.
  - POSTS có dòng tập phim (§4.9).
  - Danh sách tín hiệu thêm các tín hiệu mới ở §2.
  - `.gitignore` thêm `mkt/videos/F-*/out/`, `mkt/videos/F-*/img/`, `mkt/videos/F-*/stills/`, `mkt/videos/F-*/fonts/`, `mkt/videos/F-*/voice/takes/`, `mkt/series/.lock`.
  - Kho `library/raw|cut|refs` **giữ trong git** (tài sản đã trả tiền).
- **`FORMATS.md`**: V10 "Series nhân vật" trỏ sang phim (`SERIES.md`); V1–V9 chỉ còn cho make-reel ngoài MXH khi `SERIES: on`. Tỷ lệ nội dung: tập phim tính vào giải trí. Mục "Series & nhân vật": series phim là nguồn duy nhất của nhân vật và giọng.
- **`SKILL.md`** (mkt-playbook): bảng vai thêm `showrunner` (SERIES.md, REVIEW.md tập phim, TRACKER.md) và `director` (SERIES.md, REVIEW.md P1–P8, CHANNELS.md công bố AI). Dòng `video`, `reviewer`, `publisher`, `analyst`, `localizer`, `creative`, `strategist` thêm SERIES.md khi `SERIES: on`. Description có thêm "phim nhiều tập (SERIES.md)".

---

## 12. Điều phối `/mkt` (gói E, `skills/mkt/SKILL.md`)

### 12.1 Khoá STATE mới (chỉ điều phối ghi)
```
SERIES: off | init | on            (on = video chính là tập phim; init = đã series init, chờ showrunner bootstrap/adopt)
SERIES_SLOT: 20:00                 (giờ địa phương NƯỚC; mọi kênh video cùng lúc)
SERIES_WEEK: WK-01                 (dàn đang lên sóng)
SERIES_HUMAN_UNTIL: WK-02          (dàn + tập thuộc WK ≤ giá trị này do anh duyệt; none = không; mùa mới luôn anh)
SERIES_STATUS: #7 13/12 20:00 · đệm 2 · kịch bản trước 8 · chờ anh: WK-02, F-007 · ảnh 12/2026 ₫42.000/₫300.000
IMG_BUDGET_MONTH: 300000           (₫/tháng, chỉ ảnh Gemini của phim; dưới trần tự chi, vượt → QUYẾT (G5))
```

### 12.2 Thay đổi skill
- Description và bảng team thêm `showrunner`, `director`. Bảng MODEL:
  - showrunner, localizer, strategist, designer, creative: Opus high;
  - director, writer, video, aso, researcher, community, koc, engager, analyst: Sonnet medium;
  - reviewer: Sonnet medium, **truyền `model: "opus"`** khi chấm dàn tuần và soát lại tuần;
  - publisher: Haiku.
- Tham số mới (§2): `series on|off`, `slot`, `budget`, `human-until`, `approve/reject WK-nn`, `approve/reject F-xxx`.
- **Luật nhịp** khi `SERIES: on`: "1 video/ngày/app" = 1 tập phim; luồng make-reel chỉ chạy khi CALENDAR ghi việc cho store/landing/quay màn hình app.
- **Bước S0 — Bootstrap phim** (`SERIES: init`): giao `showrunner` `bootstrap` (sổ mới) hoặc `adopt` (sổ có sẵn) → localizer L1 WK-01 → reviewer opus WK-01 → cổng anh (SEASON-1 + WK-01; adopt thì tập đã có cũng vào hàng đợi duyệt một lượt) → `SERIES: on`, `SERIES_WEEK: WK-01`.
- **Bước T (tick) khi `SERIES: on`**:
  1. `series.py status`;
  2. publisher (đăng/kiểm/BUFFER/SLOT_SHIFT);
  3. đệm thấp thì director (§7.2);
  4. `FALLBACK_LINES` của tập sắp vào cửa sổ 24 h thì director đọc lại;
  5. Chủ nhật hoặc `scripted_ahead < 4` thì chuỗi showrunner (§7.1);
  6. Chủ nhật: reviewer opus soát lại tuần + analyst phần `## Phim` (không chờ ngày đóng tuần lịch);
  7. engager/koc như cũ;
  8. cập nhật `SERIES_STATUS`.

  Tick không dừng khi director/showrunner còn chạy nền (`MODE: loop` cho tới khi xong, như luồng video cũ).
- **Cổng**:
  - dàn và tập thuộc WK ≤ `SERIES_HUMAN_UNTIL`, và mọi `SEASON-<s>` mới: Hàng đợi duyệt của anh. Chạy riêng thì in nhắc `/mkt approve`. Dưới công ty thì `NEED_HUMAN Loại: TAY`, `Lý do: anh duyệt phim (tuần phim 1–2): <IDs>`, `Cần làm: xem <đường dẫn SCRIPT/episode.mp4>, rồi /mkt approve <IDs> hoặc /mkt reject <ID> "lý do" (Trụ sở: Marketing · Duyệt)`, `Dự phòng: a) đăng tập đã duyệt; tập chờ duyệt không đăng, hết đệm thì lùi lịch`. Không bao giờ thành QUYẾT cho CEO.
  - Dàn từ WK sau đó: dưới công ty là `Loại: QUYẾT` với `Phương án: a) duyệt WK-nn (reviews/WK-nn.md <điểm>) · b) showrunner sửa theo "Phải sửa" rồi duyệt · c) viết lại dàn`, `Khuyên: a khi ≥80 và không tập nào <70`; chạy riêng thì tự duyệt theo khuyên.
  - Tập từ WK đó: `REVIEW_MODE: auto` thì tự đăng.
  - `BUDGET_OVER` theo §7.8.
- `approve WK-nn` → `weeks/WK-nn.md` `STATUS: approved`, `Duyệt: anh <ngày>`. `approve F-xxx` → POSTS `needs_human: no`. `reject` → §7.9.
- **Bước 5 (đóng tuần)**: analyst thêm phần phim; điều phối đọc `SERIES_DECISION:`/`SLOT:` → ghi `Quyết định tuần trước`. Đổi slot thì ghi STATE `SERIES_SLOT` (dưới công ty: QUYẾT với khuyên = đề xuất analyst). `2 tập/ngày` luôn là QUYẾT (chi phí gấp đôi), không tự bật.
- **Việc người thật** thêm: dòng duyệt phim tuần 1–2; `HUMAN_TODO` playlist (nếu Chrome không làm được).

### 12.3 Ghi sổ
Điều phối chạy `python3 mkt/bin/series/series.py merge --mkt mkt <notes>` ngay sau reviewer APPROVE (Bash, một lệnh). Đây là ngoại lệ được phép của luật "không tự làm", giống việc chép script.

### 12.4 Song song
- Một lượt giao tối đa 2 director mỗi khoá TTS. Hai app chung khoá thì tính chung, vì hạn mức là của khoá.
- Showrunner của app A chạy song song được với director của app B.
- Trong một app: showrunner không chạy cùng `merge` (§7.3).

### 12.5 Chạy không người / dưới công ty
- QUYẾT của phim gom vào khối hiện có.
- Mục duyệt phim tuần 1–2 dùng `Loại: TAY` như trên.
- Đầu lượt: anh đã `approve` qua Trụ sở (lệnh inject) thì xoá ID khỏi khối, hết ID thì về `RUNNING`.

### 12.6 Đo lường và mốc quyết định (analyst)
Bảng trong `mkt/METRICS.md`:
```
## Phim theo tập
| Tập | F-ID | Lên sóng | Kênh | View 48h | Qua 2s % | Qua 3s % | Xem TB (s) | Xem hết % | Tới cliffhanger % | Follow 48h | Lưu+chia sẻ /1k | Bình luận /1k | "Tập sau" | Click UTM | Chi Gemini ₫ | Phút máy | Claude % | Nguồn |
```
Cách lấy các cột:
- **Tới cliffhanger %** = retention tại `render.json.cliff_t`, đọc trên đường giữ chân của TikTok Studio / YouTube Studio / Instagram Insights qua Chrome. Không có thì `n/a`.
- **"Tập sau"** = số bình luận khớp regex theo ngôn ngữ: vi `tập (sau|tiếp|mới)|phần (2|tiếp)|hóng|khi nào ra`, ko `다음\s*(화|편)|언제 나와|빨리`, ja `続き|次回|次の話`, en `next (ep|episode|part)|part 2`.
- **Chi Gemini ₫**, **Phút máy**, **Claude %**: lấy từ `METRICS.md` của tập.

Mục `## Phim` trong WEEKLY_REPORT, mốc theo plan §7:
- Xem hết ≥35% và follow tăng đều (follow 48h của 3 tập gần nhất không giảm) → `SERIES_DECISION: giữ · cân nhắc 2 tập/ngày hoặc bản phát lại theo cụm`.
- Xem hết <20% → `SERIES_DECISION: đổi mở đầu + rút ~35 s` (showrunner áp cho tập chưa dựng).
- Có tập vượt trội (view hoặc xem hết ≥2× trung vị) → `SERIES_DECISION: tập phụ <char_id>`.
- Tới khoảng tập 10 → nhắc showrunner chuẩn bị `SEASON-2` (vào dàn có tập mở mùa, anh duyệt).
- Sau tuần 1: `SLOT: giữ 20:00 | đề xuất HH:MM (giờ có view 48h trung vị cao nhất theo dữ liệu nền tảng)`.

### 12.7 Hạn mức Claude
Không có API để agent đọc % hạn mức. **QUYẾT-ĐỊNH:** `Claude %` mặc định `n/a`. Điều phối điền khi phiên có số (anh dán từ `/usage`, hoặc sau này có file trạng thái). Số đo thay tự động là `Phút máy` + `Vòng build` (director ghi).

---

## 13. `/mkt-setup series init` (gói E, `skills/mkt-setup/SKILL.md`)
Thêm mục **Series** (chạy khi `$ARGUMENTS` có `series init`; setup lần đầu của app mới cũng chạy mặc định khi `Trả lời sẵn` có `Phim: on`):
1. Chép engine: `mkdir -p mkt/bin/series && cp -R "$P/scripts/series/." mkt/bin/series/`. Bước 4 cũ cũng chép thư mục này mỗi lần.
2. Kiểm lemo-opuscar:
   - `LIB` (env hoặc `~/lemo-opuscar`) có `core/render/video.mjs` và `.venv`;
   - thiếu thì chạy `sh <skill lemo-opuscar>/scripts/setup.sh` rồi `… deps voice` (nền). Không có skill thì ghi `Việc người thật` "cài lemo-opuscar: `claude plugin marketplace add lemomo-ai/lemo-opuscar`";
   - `check-tools.sh` in trạng thái.
3. `series.py init` (mới) hoặc `--adopt` (đã có `mkt/series/BIBLE.md`). Tham số lấy theo thứ tự: `$ARGUMENTS` → `Trả lời sẵn` (`Phim:`, `Tên phim:`, `Hashtag:`, `Màu điểm:`) → mặc định:
   - tên phim để showrunner đặt ở bootstrap;
   - màu điểm = màu chính trong `assets/BRAND.md`/`qa/DESIGN_SYSTEM.md`;
   - `sign` = tên app;
   - `app_names` = tên app + bản không dấu + tên package ngắn.
4. STATE: `SERIES: init`, `SERIES_SLOT: 20:00` (app thứ 2 trở đi trên `tt:vn`: slot trống kế tiếp cách ≥30 phút), `SERIES_WEEK: WK-01`, `SERIES_HUMAN_UNTIL: WK-02`, `IMG_BUDGET_MONTH: 300000`.
5. `.gitignore` thêm các dòng §11.2. Allowlist thêm `Bash(python3 mkt/bin/series/*)`, `Bash(sh mkt/videos/*)`, `Bash(python3 mkt/videos/*)`, `Bash(*lemo-opuscar/.venv/bin/python *)`, `Bash(node *)` (đã có).
6. **Kho đầu tiên + chọn giọng**: giao `showrunner` chế độ `bootstrap`/`adopt` (casting nhân vật chính, kho đầu tiên qua Batch, thử giọng và khoá giọng theo §7.4), chờ báo cáo, rồi để `/mkt` chạy Bước S0 phần còn lại. `GEMINI_API_KEY` không có quyền ảnh (tài khoản free) thì ghi `QUYẾT (G5)` "nạp tiền AI Studio cho ảnh phim", dự phòng: chưa bật phim (`SERIES: init`), make-reel chạy như 0.4.
7. In thêm một dòng: lệnh `/mkt series on|off`, `/mkt slot`, `/mkt budget`.

---

## 14. izi-company (gói F, repo `izi-company-plugin`)
`plugins/izi-company/skills/company-playbook/PIPELINE.md`:
1. **Bảng "Team con hỏi"** thêm:
   - `mkt: duyệt phim tuần 1–2 (Lý do "anh duyệt phim …": dàn WK-01/WK-02, tập thuộc hai dàn đó, dàn mùa mới)` → **TAY**: một dòng trong mục H "Việc tay cho <app>" (`Duyệt phim: <IDs> → Trụ sở Marketing · Duyệt hoặc /izi-marketing:mkt approve <IDs>` · `mở khoá: <app>.mkttick`), CEO ghi quyết định `dự phòng a` để mkt chạy tiếp. Không phải QUYẾT, CEO không duyệt thay.
   - `mkt: duyệt dàn tuần phim WK-nn (từ WK-03, QUYẾT)` → QUYẾT: chọn `a` khi `reviews/WK-nn.md` ≥80 và không tập nào <70; không thì `b`.
   - `mkt: BUDGET_OVER — ảnh phim vượt IMG_BUDGET_MONTH` → G5 (nâng trần tháng, số tiền), chạy dự phòng `b` (dựng bằng kho).
   - `mkt: số dư Gemini/AI Studio thấp, cần nạp` → G5.
2. **"Luôn cần anh"** thêm dòng: `Duyệt phim của series tuần phim 1–2 (dàn WK-01, WK-02 và các tập thuộc hai dàn đó) và dàn mùa mới (SEASON-<s>) — anh dặn 2026-12-06 | TAY (mục H "Việc tay cho <app>")`.
3. **"Quyền tự làm"** thêm:
   - **Chi Gemini cho phim** (izi-marketing chế độ series): ảnh Batch/thường + TTS dưới `IMG_BUDGET_MONTH` của app (`mkt/STATE.md`) là tự làm; mỗi lần gọi ghi `mkt/series/COST.md`; không G5, không LEDGER. Vượt trần → G5. Nạp tiền vào AI Studio hay bật billing mới → G5 (anh làm).
   - **Từ tuần phim 3**: CEO duyệt dàn tuần (QUYẾT trên), reviewer ≥80 thì tập tự đăng; anh xem báo cáo ngày, `reject F-xxx` qua Trụ sở bất cứ lúc nào.
   - Dòng "Khoá API miễn phí…" thêm câu: `GEMINI_API_KEY` dùng chung cho ảnh phim; ảnh cần tài khoản đã nạp tiền.
4. **Báo cáo ngày**: app có `SERIES: on` thì ô Marketing ghi nguyên dòng `SERIES_STATUS:` của `mkt/STATE.md`. Có tập/dàn chờ anh duyệt thì nhắc trong **Việc tay của anh**.
5. Phiên bản: `plugins/izi-company/.claude-plugin/plugin.json` và mục `izi-company` trong `/.claude-plugin/marketplace.json` tăng **minor** từ bản hiện có trên `origin/main` (hiện 0.6.4 → **0.7.0**; lúc làm `origin/main` đã khác thì bump minor từ bản đó).

---

## 15. Phiên bản, README (gói E)
- `izi-marketing` **0.5.0** ở `plugins/izi-marketing/.claude-plugin/plugin.json` và `/.claude-plugin/marketplace.json`. Description cả hai nơi: video chính là phim manga nhiều tập (showrunner viết, director dựng), make-reel cho store/landing; keywords thêm `series`, `manga`, `showrunner`.
- `README.md`:
  - "Team gồm ai" thêm showrunner, director (model);
  - sơ đồ luồng tuần/ngày (§1);
  - mục "Video" đổi thành "Phim nhiều tập cho MXH, make-reel cho store/landing";
  - tham số `/mkt` mới; `/mkt-setup series init`;
  - cấu trúc `mkt/series/` và `videos/F-xxx`;
  - phụ thuộc lemo-opuscar + ghi chú giấy phép (§5.4);
  - "Nên biết trước": tiền ảnh Gemini, trần tháng, hạn mức TTS 100 câu/ngày/khoá.

---

## 16. Vận hành sau khi cài (gói G — không phải code)
- **Vào Ca**:
  1. `/mkt-setup series init --adopt title="Chuyện làm ca" hashtag=chuyenlamca` → showrunner `adopt` (FACTS, hồ sơ, WK-01 = tập 1–7) rồi `week` (Tập 7 + WK-02 = 8–14).
  2. Anh duyệt một lượt F-001…F-006 (`/mkt approve F-001 … F-006`; F-002–F-004 đã lên lịch 20:00), duyệt WK-02 và từng tập 7–14.
  3. Đọc lại khoảng 13 câu model phụ của F-005/F-006 sau 07/12 15:00 trước khi lên sóng.
  4. Tập 7 (13/12) là bản đầu tiên dựng bằng 0.5.0.
  5. Họp tuần 1 ngày 14/12 (analyst `## Phim`).
- **Geomsu**: `/mkt-setup series init` (ko, kênh chưa có) → showrunner `bootstrap` ("N3 합격 일지", Kore + giọng nam chọn khi casting) → 3 tập đệm `approved`, `needs_human: yes — chờ người bản xứ`. Chờ kênh tiếng Hàn (H-016).

---

## 17. QUYẾT-ĐỊNH tự chốt trong SPEC
1. **Localizer soát SCRIPT trước khi lồng tiếng (L1) và soát caption sau khi dựng (L2)**. Plan đặt localizer sau director; đổi vậy để không tốn hạn mức TTS cho câu sẽ phải sửa. Chuỗi director → localizer (L2) → reviewer vẫn giữ.
2. **Dàn tuần = 7 số tập liên tiếp** (WK-01 = tập 1–7, WK-02 = 8–14…). Showrunner chạy Chủ nhật khi `scripted_ahead ≤ 7`, chạy ngay khi `< 4`. Lý do: tập phải có kịch bản trước 6–13 ngày để giữ đệm 2 tập mà vẫn dựng trước giờ đăng ≥1 ngày.
3. **Tuần phim 1–2: anh duyệt cả dàn lẫn từng tập**; từ WK-03 CEO duyệt dàn, tập tự đăng khi ≥80. Đổi được bằng `/mkt human-until`. **Mùa mới luôn anh duyệt**, vì quyết mùa 2 là quyết định lớn hơn một dàn tuần.
4. Dưới công ty, mục anh duyệt phim là `Loại: TAY` (mục H) có dự phòng, không phải QUYẾT. Nhờ vậy CEO không duyệt thay mà marketing vẫn không đứng.
5. **Trần `IMG_BUDGET_MONTH` chỉ áp cho ảnh**. TTS ghi COST nhưng không chặn. Mặc định ₫300.000/app/tháng. Vượt trần có dự phòng "dựng bằng kho, 0 hình mới".
6. **Một app một series phim; `F-xxx` = số tập tích luỹ qua các mùa**; tiêu đề `#n` cũng tích luỹ. Phim đinh lemo-opuscar đổi sang `L-xxx`.
7. **Một dòng POSTS mỗi tập** (Kênh `phim`, link từng kênh trong ô Link), khác bài thường (một dòng mỗi kênh), để đếm đệm và cổng duyệt theo tập.
8. **Mọi kênh cùng lúc, cùng file** cho tập phim: ngoại lệ có chủ ý của luật chống đăng hàng loạt (theo quyết định anh). Caption mỗi kênh vẫn khác.
9. **Make-reel không lên kênh video MXH khi `SERIES: on`**, chỉ cho store/landing/website.
10. **Caption không tên app**; tên app + link chỉ ở bình luận đầu và bio.
11. **Không có env tự lùi model TTS**: chỉ có cờ `--fallback-model`, và `voice.sh` chỉ truyền khi tập lên sóng ≥ hôm nay + 2. Câu model phụ phải đọc lại trước cửa sổ 24 h (P6).
12. Tập bị loại hoặc chưa duyệt tới giờ đăng → **ngày đó trống, lùi cả chuỗi +1 ngày**. Không đăng tập sau trước tập trước, không đăng bù.
13. **App không kênh: đệm tối đa 3 tập** rồi ngừng dựng.
14. **Chỉ `series.py merge` ghi CONTINUITY/FACTS/INDEX/COST** (có khoá); director ghi `SERIES-NOTES.md`; showrunner tự merge casting của mình; điều phối merge khi reviewer APPROVE. Nhờ vậy CONTINUITY chỉ chứa tập đã duyệt.
15. **Continuity tự động bằng `FACTS.tsv` (regex cấm)** cộng mục `Cấm vẽ` trong hồ sơ, không cố hiểu văn tự do.
16. **Plugin không chép tài liệu/prompt của lemo-opuscar (CC BY-NC)**. `style_suffix.txt` viết mới. Code phỏng theo demo giữ thông báo MIT. Engine gọi `$LIB/core` chứ không vendor.
17. **Tên file giao cố định** (`episode.mp4`, `poster.jpg`, `contact.jpg`, `subtitles.srt`, `render.json`). Tập cũ giữ tên slug, publisher lùi về file `.mp4` duy nhất.
18. Hạn mức TTS đếm theo ngày giờ `America/Los_Angeles` (reset 15:00 giờ VN), theo khoá băm + model, trong cache dùng chung giữa các app.
19. `reviewer` đổi frontmatter sang Sonnet cho mọi việc hằng ngày, kể cả bài chữ và make-reel (theo duyệt "Sonnet hằng ngày"). Opus chỉ khi điều phối truyền `model: "opus"`.
20. `analyst` thêm tool Chrome (cần để đọc retention, %-tới-cliffhanger).
21. Kho `library/raw|cut|refs` giữ trong git. Chỉ ignore phần dựng lại được của tập.
22. `Claude %` mặc định `n/a` (§12.7).

## 18. Ngoài phạm vi
Phong cách khác Manga Panels (SERIES.json `style` chỉ nhận `manga-panels` ở 0.5.0) · nhiều series một app · 2 tập/ngày (chỉ là QUYẾT sau tuần 1) · Trụ sở izi-company hiển thị riêng cho phim (chỉ dòng `SERIES_STATUS` trong báo cáo) · tự đọc % hạn mức Claude · playlist TikTok/YouTube qua API (chỉ Chrome hoặc người làm).

## 19. Rủi ro còn lại
- **Template tổng quát hoá từ một tập cụ thể**: `film.js` vẫn là code riêng từng tập. Chất lượng phụ thuộc director (Sonnet) viết cảnh. Giảm rủi ro bằng tập mẫu và helper cảnh chuẩn trong template, contact sheet và `check`.
- **Phụ thuộc lemo-opuscar** (đường dẫn `core/render`, `.venv`): bản lemo mới đổi API thì build gãy. Test (mục 10 §5.6) bắt được khi có LIB; README ghi phiên bản đã thử.
- **Hạn mức Gemini TTS chung một khoá** cho cả hai app; model phụ có thể nghe hơi khác. Chặn bằng P6 và chỉ cho tập đệm.
- **Haiku cho publisher**: thao tác Chrome (playlist) dễ lỗi. Phần chính đi Post for Me; playlist hỏng thì thành HUMAN_TODO.
- **Retention / %-tới-cliffhanger** chỉ đọc được qua Chrome Studio và phụ thuộc giao diện nền tảng; thiếu thì `n/a`.
- **Giấy phép**: sổ Vào Ca còn `_suffix.txt` chép từ lemo (dùng nội bộ hợp lệ). Không được đưa vào plugin.
- **Anh duyệt từng tập tuần 1–2** có thể làm chậm lịch nếu anh bận. Có dự phòng lùi lịch và đệm 2 tập.
