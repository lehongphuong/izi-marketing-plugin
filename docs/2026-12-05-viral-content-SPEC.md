# SPEC — izi-marketing 0.4.0: nội dung "không nhìn ra AI", đủ sức viral

Ngày: 2026-12-05 · Người duyệt: anh Phương (chủ công ty) · Phạm vi: plugin `izi-marketing` (+ 1 dòng PIPELINE của `izi-company`)

## 0. Vì sao làm

Anh review nội dung 2 app đang chạy (Vào Ca – VN, Geomsu JLPT – KR) và kết luận: nhìn kiểu AI, không sáng tạo, giọng đọc lạ, không giống các team pre-marketing khác. Soát thực tế (khung hình V-001/V-003 Vào Ca, V-003/V-008 Geomsu, bài P-001/P-003, thang chấm, script dựng) xác nhận **8 vấn đề**. Mỗi vấn đề có giải pháp riêng trong spec này:

| # | Vấn đề | Bằng chứng | Giải pháp (mục) |
|---|---|---|---|
| 1 | Video = slideshow ảnh tĩnh: điện thoại vẽ HTML + chữ to, không người, không chuyển động thật | `make-short.py` chỉ ghép ảnh + zoom; STYLE.md 5 phong cách đều là ảnh tĩnh | §2 engine `make-reel.py` (cắt ≤2s, quay màn hình thật, b-roll, footage người thật) · §6 khuôn video mới |
| 2 | Nhãn "MOCKUP / DỰNG LẠI" phủ mọi khung hình → tự báo "đồ giả" | frame V-001, V-003 Vào Ca | §5 luật A1 (đánh trượt) · §6 luật "không badge" · §7 công bố đúng chỗ (caption/cờ nền tảng) |
| 3 | Giọng edge-tts (+8…+12%), không nhạc, không âm thanh | script.md các clip | §2 `tts.py` nhiều engine miễn phí (Gemini TTS, Google Chirp 3 HD, FPT.AI) + nhạc có giấy phép + ducking + loudnorm · edge-tts chỉ là dự phòng có cờ |
| 4 | Reviewer chỉ chấm tuân thủ, không chấm "có dừng lướt không" → bài nhạt vẫn 83–91 điểm | REVIEW.md 4 trục | §5 thang mới: trục "Dừng lướt" 30đ + "Không nhìn ra AI" 20đ + danh sách trượt cứng A1–A10 |
| 5 | Góc nhìn của công ty ("Bọn mình đọc 1.607 review", "Bọn mình đang làm app…") thay vì của người xem; Geomsu mở bằng "AI가 쓴 초안" | P-001, P-003, V-003 Geomsu | §6 tỷ lệ pre 70/15/15, cấm câu brand ở 3s đầu, nhân vật/series · §4.3 agent `localizer` |
| 6 | Không ai xem video đang viral; researcher chỉ đọc review | researcher.md, FORMATS.md | §4.1 agent `creative` (kho mẫu SWIPE, brief cho từng video, thư viện nhạc) |
| 7 | Đăng sai kênh: Vào Ca lên @izisoft.official (tài khoản chung công ty) | POSTS.md Vào Ca | §7 **quyết định của anh**: app VN đăng tạm chung tài khoản VN; mỗi app một series/nhận diện riêng; điều kiện tách tài khoản riêng |
| 8 | Số lượng quá ít: 3 video/tuần/kênh | CALENDAR, CHANNELS | §7–§9 **1 video/ngày/app** (7/tuần), 3 biến thể hook, đệm ≥2 video approved, analyst giết/nhân bản định dạng sau 10 bài |

## 1. Quyết định của anh (2026-12-05) — ràng buộc thiết kế

1. **Dừng video kiểu cũ chưa đăng** của cả 2 app (đã giao publisher làm riêng, không thuộc code).
2. **Chỉ dùng công cụ miễn phí trước.** Không engine nào bắt buộc trả tiền. Thứ tự engine giọng: Gemini TTS (free tier, `GEMINI_API_KEY`) → Google Cloud TTS Chirp 3 HD (1M ký tự/tháng free, `GOOGLE_TTS_API_KEY`) → FPT.AI (chỉ vi, 100k ký tự/tháng free, `FPT_TTS_API_KEY`) → ElevenLabs (chỉ khi có `ELEVENLABS_API_KEY`, để sẵn cho sau) → edge-tts (dự phòng cuối, render.json ghi cờ `edge_tts_fallback`). B-roll: Pexels/Pixabay API (free key). Nhạc: Pixabay Music / YouTube Audio Library / FMA CC-BY (có giấy phép thương mại, ghi nguồn). **Không** dùng seedance.ai (không phải ByteDance), không Higgsfield/HeyGen/Arcads ở bản này.
3. **KOC không tốn tiền:** agent mới `koc` tự tìm nano KOC, tự liên hệ bằng tài khoản công ty/app (Chrome), đổi **tài khoản Pro miễn phí** lấy 1 video thật. KOC đòi phí → từ chối lịch sự, gom danh sách tuần thành một `QUYẾT (G5)` cho CEO/anh, không tự hứa tiền.
4. **Nhịp: 1 video/ngày/app.**
5. **Kênh (vấn đề 7):** app thị trường VN đăng **tạm chung** bộ kênh VN của công ty (`tt:vn` trong `company/BRAND.md`, hiện là @izisoft.official…). Khi một app "chạy ổn" (§7.2) thì tách tài khoản riêng.

## 2. Engine video mới (scripts/video/)

Giữ `make-short.py` (cũ, để dựng lại clip cũ). Thêm mới; mọi script chạy được trên macOS với ffmpeg Homebrew **không có** `drawtext`/`subtitles` (chữ vẽ bằng Pillow thành PNG rồi `overlay`). Python ≥3.9, chỉ stdlib + Pillow (+ `edge-tts` tuỳ chọn, `faster-whisper`/`mlx-whisper` tuỳ chọn). Không in giá trị khoá ra log.

### 2.1 `tts.py` — giọng đọc nhiều engine
```
python3 mkt/bin/video/tts.py --text "..." --lang vi|ko|en|ja|hi --out a.wav \
  [--engine auto|gemini|chirp|fpt|elevenlabs|edge] [--voice <tên>] [--style "<chỉ dẫn diễn xuất>"] [--rate 1.0]
→ stdout một dòng JSON: {"engine":"gemini","voice":"...","duration":2.41,"fallback":false,"tried":["gemini"]}
```
- `auto` = thứ tự §1.2, bỏ engine thiếu khoá hoặc không hỗ trợ ngôn ngữ (FPT chỉ vi). Engine lỗi (mạng/quota/4xx) → thử engine kế, ghi `tried`. Đến edge → `fallback:true`.
- Gemini: REST `generativelanguage.googleapis.com/v1beta/models/<model>:generateContent`, `responseModalities:["AUDIO"]`, `speechConfig.voiceConfig.prebuiltVoiceConfig.voiceName`; model lấy từ env `GEMINI_TTS_MODEL`, không có thì gọi `ListModels` chọn model có `tts` trong tên (mới nhất), cache vào `~/.cache/izi-mkt/gemini-tts-model`. Trả PCM 24kHz → ghi WAV. `--style` đưa vào prompt dạng "Say in a <style> tone: <text>" (prompt theo ngôn ngữ). Voice mặc định theo ngôn ngữ trong bảng `VOICES` ở đầu file (sửa được).
- Chirp 3 HD: `texttospeech.googleapis.com/v1/text:synthesize?key=` với voice `vi-VN-Chirp3-HD-<Name>` / `ko-KR-Chirp3-HD-<Name>`; LINEAR16.
- FPT.AI: `api.fpt.ai/hmi/tts/v5` (header `api_key`, `voice` banmai/leminh/…), tải file mp3 trả về (có thể phải đợi vài giây tới khi URL sẵn sàng — thử lại ≤10 lần × 1s).
- ElevenLabs: `/v1/text-to-speech/<voice_id>` model `eleven_v3` (hoặc env `ELEVENLABS_MODEL`).
- edge: như cũ nhưng **rate mặc định +0%** (không tăng tốc).
- Mọi engine: chuẩn hoá ra WAV 48kHz mono, cắt lặng đầu/cuối (`silenceremove`), `--rate` áp bằng `atempo` (0.9–1.1).
- Khoá đọc từ env, không có thì từ `.env` ở thư mục hiện tại hoặc cha gần nhất (dòng `KEY=value`).

### 2.2 `make-reel.py` — dựng video kiểu người làm
```
python3 mkt/bin/video/make-reel.py reel.json out.mp4 [--dry-run] [--no-tts] [--hook-variants]
→ out.mp4, out.srt, out.txt (lời đọc), contact.png (1 khung/giây, lưới), render.json (siêu dữ liệu)
```
`reel.json`:
```json
{
  "lang": "vi",
  "size": [1080, 1920], "fps": 30,
  "voice": {"engine": "auto", "voice": "", "style": "nữ miền Nam, kể chuyện với bạn, tự nhiên, hơi cười", "rate": 1.0},
  "music": {"file": "mkt/assets/music/upbeat-01.mp3", "volume_db": -20, "duck": true},
  "captions": {"mode": "words", "max_words": 3, "pos": "center", "font": "BeVietnamPro-ExtraBold", "size": 84, "color": "#FFFFFF", "highlight": "#FFD400", "stroke": 8},
  "max_shot": 2.0,
  "scenes": [
    {"src": "mkt/footage/clip-01.mp4", "in": 1.2, "out": 4.0, "say": "Bảy giờ năm chín, chạy vào quán.", "text": "", "fit": "cover", "zoom": "in", "speed": 1.0},
    {"src": "mkt/videos/V-010-x/rec/checkin.mp4", "say": "Bấm một cái, xong.", "text": "1 chạm là vào ca"},
    {"src": "mkt/assets/screens/salary.png", "say": "Cuối tháng lương tự ra.", "zoom": "out"},
    {"card": {"bg": "#111111", "text": "Bạn bị trừ lương oan bao giờ chưa?"}, "dur": 1.6}
  ],
  "hooks": [
    {"text": "Tới sớm vẫn bị ghi trễ?", "say": "Tới sớm mà vẫn bị ghi trễ?"},
    {"text": "Chủ quán ơi, coi cái này", "say": "Chủ quán ơi, coi cái này."}
  ]
}
```
Hành vi:
- Thời lượng cảnh = max(lời đọc + 0,15s, `dur` nếu có, 0,8s). Nguồn video: cắt `in`/`out`, ngắn hơn thì lặp/chậm nhẹ (≥0,8×), `speed` áp `setpts`. Ảnh tĩnh: luôn có chuyển động (zoom in/out 100→110% hoặc pan), **và** cảnh dài hơn `max_shot` (mặc định 2,0s) tự tách thành nhiều cú (đổi khung cắt/độ zoom xen kẽ) → mắt thấy cắt ≤2s. `fit`: `cover` (cắt đầy khung) | `blur` (nền mờ cho nguồn ngang).
- `card` (chữ trên nền màu) được phép nhưng render.json đếm tỉ lệ thời lượng card.
- Phụ đề: tách lời đọc thành cụm ≤`max_words` từ, hiển thị lần lượt (kiểu CapCut), chữ to, viền, từ khoá đầu cụm tô `highlight`; mốc thời gian theo whisper nếu cài (`faster-whisper`/`mlx-whisper`, word timestamps), không thì chia theo số ký tự trong thời lượng audio của cảnh. `text` của cảnh (nếu có) là chữ tiêu đề đặt ở trên (pos `top`) suốt cảnh. Vẽ PNG bằng Pillow với font ở `mkt/assets/fonts/` (do `fetch-assets.sh` tải; thiếu thì dùng font hệ thống có dấu tiếng Việt/Hàn: `/System/Library/Fonts/Supplemental/Arial Unicode.ttf`, `AppleSDGothicNeo.ttc`). Không dùng drawtext.
- Âm thanh: ghép lời đọc theo cảnh; nhạc lặp đủ dài, `volume_db`, `duck:true` → `sidechaincompress` theo giọng; cuối `loudnorm` I=−14 LUFS, TP −1,5. Không có nhạc → render.json cờ `no_music`.
- Hook: cảnh 1 phải xuất hiện ở frame 0 (không fade-in). `--hook-variants` → với mỗi phần tử `hooks[i]` dựng thêm `out-h<i+2>.mp4` chỉ thay chữ + lời của cảnh 1 (phần sau giữ nguyên, dùng lại phần đã render).
- `contact.png`: 1 khung/giây, lưới 6 cột, rộng 1620px — cho reviewer xem.
- `render.json`: `{"duration","scenes":[{"src_type":"video|image|card","dur","shots"}],"max_shot_len","static_ratio","card_ratio","tts":{"engine","voices","fallback"},"music":{"file"|null},"captions_mode","flags":[...]}` với `flags` ⊂ {`edge_tts_fallback`,`no_music`,`static_ratio>0.3`,`card_ratio>0.25`,`shot>2.5s`,`no_real_footage`,`over_45s`}. `no_real_footage` = không cảnh nào là nguồn video (footage/quay màn hình/b-roll).
- `--dry-run`: không gọi TTS/không render, in kế hoạch cắt + thời lượng ước tính + flags dự kiến.
- `--no-tts`: dùng audio im lặng theo ước lượng 14 ký tự/giây (để test).
- Kiểm cuối: 1080×1920, H.264 yuv420p, AAC 48kHz, ≤60s; sai → exit ≠0.

### 2.3 `broll.py` — cảnh nền miễn phí có giấy phép
```
python3 mkt/bin/video/broll.py search --q "barista coffee shop morning" [--provider pexels|pixabay|auto] [--n 5] [--orientation portrait] [--min-dur 4] --out mkt/assets/broll/
python3 mkt/bin/video/broll.py list mkt/assets/broll/
```
Tải mp4 (độ phân giải gần 1080×1920 nhất ≤ 1080p), tên `<provider>-<id>.mp4`; mỗi file thêm một dòng vào `mkt/assets/SOURCES.md`: `| <file> | <provider> | <url trang> | <tác giả> | Pexels License / Pixabay Content License | <ngày> |`. Không trùng (bỏ id đã có). Thiếu khoá → exit 3 với thông báo tên biến.

### 2.4 `screenrec.sh` — quay màn hình app thật
```
bash mkt/bin/video/screenrec.sh start ios|android <out.mp4>   # chạy nền, ghi pid vào <out>.pid
bash mkt/bin/video/screenrec.sh stop <out.mp4>                # dừng gọn (SIGINT), kéo file về (android)
bash mkt/bin/video/screenrec.sh frame <out.mp4> <giây> <out.png>
```
iOS: `xcrun simctl io booted recordVideo --codec=h264 --force`. Android: `adb shell screenrecord --bit-rate 8000000 /sdcard/izi-rec.mp4` rồi `adb pull`. Sau khi dừng: chuyển 30fps, giữ nguyên tỉ lệ. Agent `video` dùng cùng mobile-mcp để thao tác app trong lúc quay ("khoảnh khắc ăn tiền").

### 2.5 `fetch-assets.sh`, `voice-test.sh`, `check-tools.sh`
- `fetch-assets.sh [mkt/assets]`: tải font OFL từ repo google/fonts trên GitHub (raw): Be Vietnam Pro (ExtraBold, Bold), Noto Sans KR (ExtraBold), Noto Sans JP (Bold), Inter (ExtraBold) → `mkt/assets/fonts/`; ghi `mkt/assets/fonts/LICENSES.md`. Có rồi thì bỏ qua. Lỗi mạng không làm exit ≠0 (in cảnh báo).
- `voice-test.sh <lang> <outdir>`: đọc 3 câu mẫu theo ngôn ngữ bằng **mọi engine đang có khoá** (+ edge), mỗi engine 2 giọng → `outdir/<engine>-<voice>.wav` + `outdir/index.html` (bảng nghe thử, ghi engine/giọng/thời lượng). Để anh nghe và chọn giọng thương hiệu.
- `check-tools.sh`: thêm dòng cho Pillow, font trong `mkt/assets/fonts`, whisper (tuỳ chọn), `xcrun simctl`/`adb`, và **tên khoá** nào có (GEMINI_API_KEY, GOOGLE_TTS_API_KEY, FPT_TTS_API_KEY, ELEVENLABS_API_KEY, PEXELS_API_KEY, PIXABAY_API_KEY: `có`/`chưa`), không in giá trị. Luôn exit 0.

### 2.6 Test
`scripts/video/tests/run.sh`: không mạng, không khoá — tạo ảnh/video giả bằng ffmpeg `testsrc`, chạy `make-reel.py --no-tts` với 4 cảnh (video, ảnh, card, video ngang `fit:blur`) + nhạc giả (`sine`), kiểm: 1080×1920, thời lượng đúng ±0,3s, có audio, `contact.png` tồn tại, `render.json` có `max_shot_len ≤ 2.05`, flags đúng (`no_music` vắng khi có nhạc; có khi bỏ nhạc), `--hook-variants` sinh `out-h2.mp4`, `--dry-run` không tạo mp4. `tts.py --engine edge` chỉ chạy khi có mạng (bỏ qua nếu không). `broll.py` thiếu khoá → exit 3. In `PASS n/n`.

## 3. Luồng sản xuất một video (mới)

```
creative: brief.md (mẫu SW-xxx, khái niệm, hook ×3, shot list, nhạc)
  → video: script.md + reel.json (quay màn hình / b-roll / footage / ảnh app)
  → localizer: loc.md (sửa lời/chữ cho tự nhiên như người bản xứ) — bắt buộc trước render
  → video: make-reel.py → out.mp4 (+ out-h2/h3), contact.png, render.json, caption.md
  → reviewer (thang mới) → publisher (1/ngày/app)
```
Thư mục: `mkt/videos/V-xxx-<slug>/` gồm `brief.md`, `script.md`, `loc.md`, `reel.json`, `rec/` (quay màn hình), `out.mp4`, `out-h2.mp4`, `out-h3.mp4`, `out.srt`, `contact.png`, `render.json`, `cover.png`, `caption.md`, `hooks.md`.

## 4. Agent mới

### 4.1 `creative` — Creative Director / Trend scout (`agents/creative.md`, Opus high)
Tools: Read, Glob, Grep, Bash, Write, Edit, WebSearch, WebFetch, `mcp__claude-in-chrome__*`.
Việc:
1. **Kho mẫu (SWIPE)** — tuần 1 và mỗi tuần: mở TikTok search / YouTube Shorts search / Instagram Reels (Chrome profile công ty, đã đăng nhập) theo từ khoá ngách + ngôn ngữ thị trường, lấy **≥20 video top 30 ngày** (ưu tiên tài khoản nhỏ có view cao bất thường). Ghi `mkt/swipe/SWIPE.md`: `| SW-xxx | nền tảng | link | tài khoản (follower) | view | ngày | hook 3s đầu (nguyên văn chữ + lời) | khuôn (V1–V10) | âm thanh/nhạc | vì sao thắng (1 câu) | remix cho app (1 câu) |`. Chụp 1 khung hook → `mkt/swipe/frames/SW-xxx.jpg`. Không tải lại video người khác, không đăng lại nội dung người khác. Cập nhật `mkt/creative/HOOKS.md` (kho hook theo mẫu, đánh dấu cái đã thắng theo METRICS).
2. **Brief cho từng video** được cấp ID (`mkt/videos/V-xxx-<slug>/brief.md`): tham chiếu ≥1 `SW-xxx`; khái niệm 1 câu; khuôn V1–V10 (FORMATS.md); 3 hook (chữ ≤8 từ + lời ≤1,5s + hình frame 0); shot list (mỗi cú: nguồn `screenrec|broll:<từ khoá>|footage:<file>|screen:<ảnh>|card`, ≤2s, nội dung); nhạc (file trong LIBRARY hoặc mood); giọng (engine/giọng/style); nhân vật/series (§6.3); CTA; "Ai sẽ gửi cho ai, vì sao" (bắt buộc — trả lời không được thì đổi khái niệm).
3. **Thư viện nhạc** — tuần 1 rồi bổ sung khi thiếu: ≥15 bài theo mood (vui/nhanh, chill, kịch tính, hài, cảm động) từ Pixabay Music (Pixabay Content License) hoặc YouTube Audio Library (loại không cần ghi công) → `mkt/assets/music/<mood>-<nn>.mp3` + `mkt/assets/music/LIBRARY.md` (`file | mood | bpm ước | độ dài | link | giấy phép | ngày`) và dòng trong `assets/SOURCES.md`. Không dùng nhạc trend có bản quyền.
4. Đọc `mkt/creative/COMMENTS.md` (engager gom bình luận hay) → ý tưởng "trả lời bình luận" (V3).
Báo cáo: `STATUS · SWIPE: +n (tổng) · BRIEFS: V-xxx… · MUSIC: n bài · TOP_PATTERNS: 3 dòng · BLOCKERS · NEXT`.

### 4.2 `koc` — tìm và hợp tác KOC nano bằng tài khoản Pro (`agents/koc.md`, Sonnet medium)
Tools: Read, Glob, Grep, Bash, Write, Edit, WebSearch, WebFetch, `mcp__claude-in-chrome__*`.
- **Tìm**: TikTok/Instagram/YouTube (VN: TikTok + Facebook; KR: YouTube + Instagram, TikTok phụ) theo hashtag/từ khoá ngách. Tiêu chí: 1k–50k follower; đăng trong 14 ngày qua; view TB ≥10% follower; khán giả đúng nước (bình luận cùng ngôn ngữ); nội dung đúng ngách; không quá nhiều bài tài trợ gần đây; không nội dung nhạy cảm; **không phải trẻ vị thành niên**. Chấm hợp 0–10.
- **Sổ** `mkt/koc/PIPELINE.md`: `| K-xxx | nền tảng | @handle + link | follower | view TB | ngách | điểm | trạng thái | lần liên hệ | ngày | mã Pro | link video | view 48h | view 7d | quyền dùng lại | ghi chú |`. Trạng thái: `found → contacted → replied → agreed → code_sent → posted → measured`; nhánh: `declined` (không bao giờ liên hệ lại), `no_reply` (sau 1 lần nhắc), `wants_fee`, `skip`.
- **Liên hệ** (chỉ khi `CLAUDE.md` có `## Quyền tự làm (izi-company)` hoặc chạy riêng không công ty và STATE có `KOC: on`): DM bằng tài khoản công ty/app đúng nước qua Chrome. Câu đầu nhắc **một video cụ thể** của họ; nói rõ mình là ai (tên app/công ty), đề nghị: tặng Pro (thời hạn theo `koc/CODES.md`) + dùng sớm, đổi lấy 1 video thật lòng trong 14 ngày, tự do sáng tạo, **bắt buộc ghi nhãn quảng cáo** (VN `#quangcao`/`#hợptác`; KR `광고`/`협찬` theo hướng dẫn 공정위; global `#ad`). Mẫu tin trong `mkt/koc/TEMPLATES.md` theo ngôn ngữ (localizer soát). Giới hạn: ≤10 liên hệ mới/ngày/nền tảng, ≤30/tuần/app; nhắc lại tối đa 1 lần sau ≥4 ngày; không gửi tin hàng loạt giống nhau (mỗi tin có câu riêng).
- **Đọc trả lời** mỗi lượt/tick (hộp thư DM qua Chrome): đồng ý → gửi `koc/BRIEF.md` + mã + link UTM riêng (`utm_source=koc&utm_medium=creator&utm_campaign=<chuyến>&utm_content=K-xxx`); đòi phí → trả lời "hiện chỉ hợp tác bằng Pro" lịch sự, ghi `wants_fee` + mức giá → cuối tuần gom 1 `QUYẾT (G5)`; từ chối → `declined`.
- **Mã Pro**: lấy từ `mkt/koc/CODES.md` (`| mã/cách cấp | nền tảng | thời hạn | trạng thái free/sent:K-xxx |`). Hết mã → báo `NEED_CODES: n` (điều phối giao ops/dev tạo: App Store offer/promo code, Play promo code, hoặc cờ Pro trên backend).
- **Đo**: video đã đăng → view 48h/7d, bình luận; video tốt → xin quyền đăng lại/chạy quảng cáo sau (ghi `quyền dùng lại`).
- `mkt/koc/BRIEF.md`: app 1 câu, 3 điểm thật (chỉ tính năng `merged`), điều không được nói (từ STRATEGY), nhãn quảng cáo bắt buộc, gợi ý 3 khái niệm (không ép kịch bản), hashtag, cách nhận mã.
- Không hứa tiền, không mua follower/view, không giả làm fan, không lưu thông tin riêng ngoài thông tin công khai, dừng ngay khi bị từ chối.
Báo cáo: `STATUS · FOUND +n · CONTACTED +n · REPLIED n · AGREED n · POSTED n · WANTS_FEE n (giá) · NEED_CODES n · BLOCKERS · NEXT`.

### 4.3 `localizer` — soát ngôn ngữ như người bản xứ (`agents/localizer.md`, Opus high)
Tools: Read, Glob, Grep, Write, Edit, WebSearch.
- Chạy cho **mọi** video trước render (`script.md` + chữ/lời trong `reel.json`), caption, bài chữ, tin KOC. Bắt buộc với ngôn ngữ ≠ vi; với vi để diệt "văn AI".
- Kiểm: văn nói chứ không văn viết; đúng vai nói (VN: xưng hô theo chân dung, giọng Bắc/Nam nhất quán với giọng đọc; KR: 해요체/반말 theo kênh, không 번역투; JA/EN tương tự); từ lóng/từ trend đúng thời điểm (WebSearch kiểm khi nghi); cụm "văn AI" cấm (vi: "giải pháp", "tối ưu", "trải nghiệm liền mạch", "bọn mình đang làm app" ở đầu, "đừng bỏ lỡ", "hãy cùng"…; ko: "솔루션", "최적화", "혁신적인", "~하는 것이 중요합니다"…; en: "game-changer", "seamless", "unlock", "elevate"…) — danh sách đầy đủ trong FORMATS.md §6.5; độ dài lời đọc khớp thời lượng cảnh (vi ~14 ký tự/s, ko ~8 âm tiết/s); TTS đọc được (số, ký hiệu, tên riêng → viết lại cách đọc trong `say`).
- **Được sửa trực tiếp** trường `say`/`text`/`hooks` trong `reel.json`, dòng tương ứng `script.md`, `caption.md`; ghi `loc.md`: `VERDICT: NATURAL | REWRITTEN`, bảng `cũ → mới → lý do`, ghi chú phát âm.
Báo cáo: `STATUS · CHECKED: V-xxx REWRITTEN (n dòng) · P-xxx NATURAL · PATTERN: <lỗi lặp> · NEXT`.

## 5. Reviewer + `REVIEW.md` (thang mới, 100 điểm, ngưỡng 80)

| Trục | Điểm | Kiểm |
|---|---|---|
| **Dừng lướt** | 30 | frame 0 có hook (chữ ≤8 từ, hình gây tò mò/đồng cảm); lời ≤1,5s đầu nêu tình huống của người xem; cắt ≤2s (render.json `max_shot_len`); có chuyển động/thao tác thật; mang lại giải trí **hoặc** giá trị đáng lưu; trả lời được "ai gửi cho ai, vì sao" (brief.md) — bài chữ: dòng 1 dừng được, giọng người chứ không giọng brand, mở ra reply |
| **Không nhìn ra AI** | 20 | không dính A1–A10; giọng engine ≠ edge (hoặc cờ fallback đã được điều phối chấp nhận); có nhạc; ảnh tĩnh ≤30% thời lượng; localizer đã `NATURAL/REWRITTEN` |
| **Đúng sản phẩm** | 15 | như cũ (tính năng `merged`, số có nguồn, pre ghi "sắp có") |
| **Đúng luật** | 20 | như cũ (ngôn ngữ/nước/kênh, điều cấm, giới hạn, nguồn ảnh/nhạc/b-roll trong SOURCES.md, cờ AI đúng §7.4, nhãn quảng cáo KOC) |
| **Hiệu quả** | 15 | một CTA đúng giai đoạn, UTM, caption từng kênh khác nhau, cover có chữ, ≤45s (Shorts ≤60s), có ≥2 biến thể hook |

Không trục nào < 50% số điểm của trục. **Trượt cứng (REQUEST_CHANGES bất kể điểm):** vi phạm luật/điều cấm (như cũ) và các dấu hiệu "nhìn ra AI":
- **A1** nhãn/badge "MOCKUP", "DỰNG LẠI", "개발 중 화면", "예시 상황이에요"… nằm trên khung hình (công bố đúng chỗ: caption/cờ nền tảng — §7.4).
- **A2** giọng edge-tts không có dòng chấp nhận của điều phối trong `script.md`.
- **A3** `static_ratio > 0.3` hoặc `shot>2.5s`.
- **A4** `no_music` (trừ khuôn V8 founder nói thẳng có âm thanh gốc).
- **A5** video giai đoạn pre có câu brand ("bọn mình/chúng tôi đang làm app…", tên app) trong 3s đầu; hoặc tuần đó >1/4 video nhắc app.
- **A6** thiếu `brief.md` hoặc brief không có `SW-xxx`.
- **A7** thiếu `loc.md` (localizer chưa soát).
- **A8** `no_real_footage` (toàn card/ảnh, không cảnh video nào).
- **A9** `card_ratio > 0.25`.
- **A10** cụm "văn AI" trong danh sách FORMATS.md §6.5 còn trong lời/chữ/caption.

Reviewer mở `contact.png`, đọc `render.json`, trích frame 0, đọc `loc.md`, `brief.md`. Ghi `reviews/<ID>.md`:
```
ID: V-012 · Kênh: tiktok · Điểm: 84 (Dừng 25 · AI 17 · SP 13 · Luật 18 · HQ 11)
AI_LOOK: none | A3, A4
VERDICT: APPROVE | REQUEST_CHANGES | HOLD (needs_human)
Phải sửa: …
Nên sửa: …
```

## 6. FORMATS.md (khuôn, tỷ lệ, hook, nhân vật, từ cấm)

### 6.1 Tỷ lệ nội dung
| Giai đoạn | Giải trí / đồng cảm / giá trị (không nói app, hoặc 1 câu cuối) | Về app (demo khoảnh khắc ăn tiền, hậu trường, ra mắt) | Hội thoại |
|---|---|---|---|
| pre | 70% | 15% | 15% |
| launch | 45% | 40% | 15% |
| live | 55% | 30% | 15% |
Quy tắc: video pre nhắc app ≤1/4 video/tuần và không ở 3s đầu.

### 6.2 10 khuôn video (thay "phong cách xoay vòng" cũ)
V1 **Chuyện tin nhắn** (chat chủ–nhân viên / bạn bè, chữ hiện từng tin trên b-roll thật, nhạc) · V2 **POV trên cảnh thật** (footage/b-roll + chữ POV + lời) · V3 **Trả lời bình luận** (sticker bình luận + cảnh thật/demo) · V4 **Đố / quiz** (đếm ngược 3s, đáp án, "được mấy câu?") · V5 **Danh sách đáng lưu** (3 mẹo/3 câu/3 sai lầm, mỗi ý ≤4s) · V6 **Khoảnh khắc ăn tiền** (quay màn hình app thật có thao tác → kết quả, ≤15s) · V7 **Remix trend** (cấu trúc từ SW-xxx, nội dung của mình) · V8 **Founder/team** (clip người thật trong `mkt/footage/INBOX/`, giữ âm gốc + phụ đề) · V9 **Trước/sau thật** (cách cũ quay thật vs app) · V10 **Series nhân vật** (nhân vật cố định của app, số tập).
Không quá 2 video liên tiếp cùng khuôn; không khuôn nào >40%/tuần. `videos/STYLE.md` đổi thành bảng `ID | khuôn | SW tham chiếu | nhạc | engine giọng | ngày`.

### 6.3 Series & nhân vật
Mỗi app có ≥1 series có tên + nhân vật/giọng cố định (vd Vào Ca: "Chuyện làm ca #n" với chị chủ quán + bạn part-time; Geomsu: "N3 1분 퀴즈 #n" với giọng 쌤 cố định). Ghi trong STRATEGY. Trên tài khoản VN dùng chung (§7.1), series là cách người xem nhận ra app.

### 6.4 Hook
3 biến thể/video, khác nhau thật (tình huống / câu hỏi / con số / phản đề). Frame 0 có chữ + hình động. Lời hook ≤1,5s. Lấy cảm hứng từ `creative/HOOKS.md` + SWIPE; không mở bằng tên app, logo, "Xin chào", "Hôm nay".

### 6.5 Cụm "văn AI" cấm (reviewer A10, localizer)
Liệt kê đầy đủ cho vi / ko / en (≥15 cụm mỗi ngôn ngữ), cập nhật khi analyst/reviewer thấy mẫu mới.

### 6.6 Luật hình ảnh
Không badge phủ khung (A1). Ưu tiên: quay màn hình app thật > footage người thật > b-roll có giấy phép > ảnh chụp app thật > mockup designer. Mockup chỉ khi app chưa có màn đó, không đặt nhãn trên hình, ghi một câu trong caption ("giao diện đang hoàn thiện"). Cấm dựng ảnh giả giao diện app khác/đối thủ.

### 6.7 Bài chữ (Threads/X/FB)
Giọng một người (nhân vật/founder), không "bọn mình đọc n review". Dòng 1 là tình huống/ý kiến gây phản hồi; ≤1/4 bài nhắc app trong pre.

## 7. CHANNELS.md + nhịp

### 7.1 Tài khoản dùng chung cho app VN (quyết định anh)
App `NƯỚC: vn` đăng vào bộ kênh `tt:vn` của công ty khi app chưa có bộ kênh riêng. Mỗi app có khung giờ riêng trong ngày (strategist chia và ghi mục `## Khung giờ trên tài khoản chung` trong `mkt/CHANNELS.md`, publisher chỉ đọc: app thứ 1 → 12:00 và 19:00, app thứ 2 → 12:30 và 21:00…), series + hashtag riêng, caption có tên series ở dòng 1. Không đăng 2 video cùng app liên tiếp trong 3 giờ.

### 7.2 Điều kiện tách tài khoản riêng
Khi app đạt **một** trong: ≥14 video đã đăng trên tài khoản chung **và** view trung vị của app ≥1,5× trung vị tài khoản; hoặc ≥500 follower mới quy cho series của app; hoặc app `launch` có ngân sách ads → analyst ghi đề xuất trong WEEKLY_REPORT, điều phối ghi `NEED_HUMAN Loại: TAY` ("tạo tài khoản TikTok/IG riêng cho <app>", brand soạn SIGNUP), dự phòng = tiếp tục tài khoản chung.

### 7.3 Nhịp
Mỗi app **1 video/ngày** trên kênh video chính (TikTok VN / Shorts KR…), cùng video lên kênh phụ với hook/caption khác (biến thể `out-h2`), lệch ≥2 giờ. Đệm: luôn ≥2 video `approved` chưa đăng mỗi app; dưới đệm → điều phối mở sản xuất ngay. Bài chữ theo CHANNELS cũ.

### 7.4 Công bố AI & quảng cáo
Giọng AI giống người thật (Gemini/Chirp/ElevenLabs) hoặc hình AI trông như thật → `is_ai_generated: yes` (TikTok) / `contains_synthetic_media: true` (YouTube) — tự gắn nhãn không làm giảm phân phối (TikTok), bỏ nhãn có thể bị gỡ; VN Luật AI 134/2025/QH15 (hiệu lực 01/3/2026). Giọng người thật + quay màn hình → `no`. Không có badge trên hình. KOC: nhãn quảng cáo bắt buộc (§4.2). Tài khoản TikTok Business chỉ dùng Commercial Music Library → nhạc nhúng trong file phải từ thư viện có giấy phép thương mại (§2, §4.1).

## 8. TRACKER.md — thư mục/định dạng mới
`mkt/swipe/SWIPE.md` + `swipe/frames/` · `mkt/creative/HOOKS.md`, `creative/COMMENTS.md` · `mkt/koc/PIPELINE.md`, `koc/CODES.md`, `koc/BRIEF.md`, `koc/TEMPLATES.md`, `koc/msgs/K-xxx.md` (nhật ký hội thoại, chỉ nội dung cần) · `mkt/footage/INBOX/` (anh/nhân viên thả clip thật) + `footage/LOG.md` (clip → đã dùng ở V-xxx) · `mkt/assets/music/` + `LIBRARY.md` · `mkt/assets/fonts/` · `mkt/assets/broll/` · cấu trúc `videos/V-xxx-<slug>/` §3. `.gitignore` thêm `mkt/assets/broll/`, `mkt/assets/music/*.mp3`, `mkt/footage/INBOX/`, `mkt/videos/**/rec/`. Trạng thái POSTS thêm ghi chú chuẩn cho bài dừng theo lệnh: `rejected` + "dừng <ngày> theo lệnh anh".

## 9. Sửa agent cũ
- `video`: dùng `make-reel.py` (không dùng make-short cho clip mới); đọc `brief.md`; quay màn hình bằng `screenrec.sh` + mobile-mcp (thêm tools `mcp__mobile-mcp__*`, `mcp__plugin_izi-team_mobile-mcp__*`); b-roll bằng `broll.py`; footage từ INBOX; giọng `auto`, style theo brief; nhạc từ LIBRARY; luôn `--hook-variants`; tự kiểm render.json flags trước khi giao reviewer (có flag A-x → sửa trước); giao localizer qua điều phối trước render (`--dry-run` để ra kế hoạch); ≤3 clip/lượt; không badge; cờ AI theo §7.4.
- `reviewer`: thang §5.
- `researcher`: bỏ phần trend định dạng/âm thanh (chuyển `creative`); giữ đối thủ, từ khoá, câu hỏi người dùng, chính sách.
- `community`: bỏ mục KOC (chuyển `koc`); giữ còn lại.
- `strategist`: tỷ lệ §6.1, series & nhân vật §6.3, tài khoản chung VN §7.1 + điều kiện tách §7.2, nhịp §7.3, CALENDAR ghi khuôn V1–V10 thay phong cách cũ, giọng thương hiệu (engine + giọng + style) cho từng app.
- `writer`: §6.5, §6.7; caption video phải qua localizer.
- `analyst`: thêm số: tỉ lệ xem qua 2s/3s (hook rate), thời gian xem TB, % xem hết, lưu + chia sẻ /1.000 view, follower mới; theo **khuôn × hook**; luật giết/nhân bản: mỗi khuôn sau 10 video — dưới trung vị 2 tuần liền → giảm còn ≤10%, top → tăng lên ≤40% và creative làm 3 remix; KOC (view/K-xxx); đề xuất tách tài khoản §7.2.
- `publisher`: nhịp §7.3, khung giờ theo app trên tài khoản chung §7.1, cờ AI theo `render.json` + §7.4, đăng biến thể hook khác nhau ở các kênh; không đăng bài `rejected`.
- `engager`: bình luận hay/câu hỏi lặp → `mkt/creative/COMMENTS.md` (nguồn cho V3).
- `designer`: cover không badge; khung chữ phụ đề theo BRAND (font, màu highlight).

## 10. Điều phối `/mkt` (skills/mkt/SKILL.md)
- Team thêm `creative`, `koc`, `localizer`; bảng model (creative/localizer Opus high, koc Sonnet).
- Bước 0 thêm: `creative` (SWIPE + thư viện nhạc) song song strategist; `koc` (tìm 20 KOC đầu, chưa liên hệ khi chưa có `koc/BRIEF.md` + `CODES.md`).
- Bước 1 mỗi chuyến: mỗi app 7 video/tuần — cấp ID → `creative` brief cả lô → `video` (≤3 clip/lượt, nhiều video agent song song) → `localizer` → render → reviewer; đệm §7.3.
- Bước T (tick): thêm `koc` đọc hộp thư/nhắc/đo; nếu đệm video < 2 → mở sản xuất.
- `Việc người thật` hằng tuần (không chặn): "quay 1–2 clip thật 20–40s (founder/nhân viên/quán thật) thả vào `mkt/footage/INBOX/`" + `NEED_CODES` khi koc báo.
- QUYẾT G5 gom tuần cho KOC `wants_fee`.

## 11. `/mkt-setup`
- Chép script mới (đã chép `scripts/video/*`), chạy `fetch-assets.sh`, tạo thư mục §8, cập nhật `.gitignore`, allowlist thêm `Bash(xcrun simctl *)`, `Bash(adb *)`, `Bash(python3 mkt/bin/video/*)`, `Bash(bash mkt/bin/video/*)`.
- **Khoá miễn phí** (có `## Quyền tự làm (izi-company)` → tự lấy qua Chrome profile công ty, lưu `company.sh secret-set` + `.env`; không thì hướng dẫn 1 dòng): `GEMINI_API_KEY` (aistudio.google.com/apikey bằng tài khoản Google công ty, free tier — **không bật billing**), `PEXELS_API_KEY` (pexels.com/api), tuỳ chọn `PIXABAY_API_KEY`, `FPT_TTS_API_KEY` (console.fpt.ai), `GOOGLE_TTS_API_KEY` (chỉ khi project GCP công ty đã có billing; không tự bật billing). Ghi OPS_LOG.
- Chạy `voice-test.sh <ngôn ngữ app> mkt/evidence/voice-test/` và thêm `Việc người thật`: "nghe `mkt/evidence/voice-test/index.html`, chọn giọng" (dưới công ty: `QUYẾT` với phương án mặc định = engine/giọng đầu tiên không phải edge).

## 12. izi-company
`PIPELINE.md`: dòng "mkt: KOC đổi Pro (không tiền) → tự làm; KOC đòi phí → G5" và "mkt-setup: lấy khoá miễn phí (Gemini/Pexels/FPT) qua Chrome → tự làm, không bật billing".

## 13. Phiên bản
`izi-marketing` 0.4.0 (plugin.json + marketplace.json), README thêm 3 vai mới + sơ đồ luồng video mới.

## 14. Ngoài phạm vi (để sau, khi anh duyệt chi)
ElevenLabs trả phí, video AI (Veo/Kling/Seedance qua fal.ai), avatar UGC, Epidemic Sound, KOC trả phí, nhiều tài khoản/app (đã có điều kiện tách §7.2).
