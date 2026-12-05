<div align="center">

# 📣 izi-marketing

**Một team marketing ảo chạy trong Claude Code — lên chiến lược, viết bài, dựng video, duyệt, đăng, đo rồi tự điều chỉnh tuần sau, cho app của bạn từ lúc đang build tới sau ra mắt.**

*A virtual marketing team for Claude Code: Strategist → Researcher ∥ Creative → Writer / Video / Localizer / Designer / ASO / Community / KOC → Reviewer → Publisher → Engager → Analyst, looping week after week — one human-looking short video per app per day.*

[![Claude Code Plugin](https://img.shields.io/badge/Claude%20Code-plugin-5A45FF)](https://code.claude.com/docs/en/plugins)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Made by IZI Software](https://img.shields.io/badge/made%20by-IZI%20Software-ff6b35)](https://izisoft.io)

Anh em của [izi-scout](https://github.com/lehongphuong/izi-scout-plugin) và [izi-team](https://github.com/lehongphuong/izi-team-plugin) — izi-scout chọn app nên làm, izi-team làm app, izi-marketing kéo người dùng.

</div>

---

## Vấn đề nó giải quyết

Bạn làm app bằng AI, 1–2 tuần là có bản để cài. Nhưng:

- không có người nào làm marketing, mà **chạy quảng cáo thì đốt tiền** và tắt là hết khách;
- biết là nên đăng content **trước khi app ra** và đăng đều **sau khi ra**, nhưng viết bài, dựng video, đăng 5 kênh, trả lời bình luận, đọc số… mỗi ngày là một việc toàn thời gian;
- bảo Claude "viết content đi" thì được một mớ bài giống nhau, không ai duyệt, không ai đăng, không ai biết bài nào hiệu quả.

`izi-marketing` biến một phiên Claude Code thành **một team marketing đủ vai**, chạy theo **vòng lặp tuần**: nghiên cứu → sản xuất → duyệt → đăng → đo → học → tuần sau làm khác đi. Nó không dừng cho tới khi bạn gõ `/mkt stop`.

## Team gồm ai

```
/mkt  ─ ĐIỀU PHỐI (Head of Marketing) — giao việc, đọc báo cáo ≤20 dòng, giữ vòng lặp tuần
         │
         ├─ 🧭 strategist  chân dung, nỗi đau có nguồn, thông điệp, giọng, bộ kênh, lịch 12 tuần
         ├─ 🔎 researcher  đối thủ, từ khoá, câu người dùng đang hỏi, chính sách nền tảng
         ├─ 💡 creative    kho mẫu SWIPE (≥20 video đang viral/tuần), brief từng video (khuôn V1–V10, 3 hook, shot list ≤2s), thư viện nhạc có giấy phép
         ├─ ✍️ writer      bài FB/Threads/X, blog SEO/GEO, caption, chuỗi tin Zalo — bản VN và global viết riêng
         ├─ 🎬 video       make-reel: quay màn hình app thật, b-roll, footage người thật, giọng tự nhiên, nhạc, phụ đề kiểu CapCut, 3 biến thể hook; phim đinh bằng lemo-opuscar
         ├─ 🗣️ localizer   soát lời/chữ/caption như người bản xứ trước khi render, diệt "văn AI" (vi/ko/en/ja)
         ├─ 🎨 designer    bộ nhận diện kênh, ảnh bài, cover (không badge), ảnh chụp store (HTML → PNG)
         ├─ 🏪 aso         từ khoá, listing App Store/Google Play, CPP/CSL, đọc review store
         ├─ 🤝 community   nhóm FB/Zalo, Reddit, launch platform — CHỈ SOẠN, người thật đăng
         ├─ 🤳 koc         tìm nano KOC (1k–50k), tự nhắn bằng tài khoản app, đổi tài khoản Pro lấy 1 video thật — không tiền
         ├─ 🧐 reviewer    cổng 100 điểm: dừng lướt 30 · không nhìn ra AI 20 · sản phẩm 15 · luật 20 · hiệu quả 15; ≥80 và không dính A1–A10 mới qua
         ├─ 🚀 publisher   lên lịch/đăng qua Post for Me (FB, TikTok, YouTube, Reels, Threads, X, LinkedIn)
         ├─ 💬 engager     trả lời bình luận/inbox/OA hằng ngày, gom feedback về cho /team
         └─ 📊 analyst     đóng tuần: số theo kênh × khuôn, top/bottom, đề xuất đổi gì tuần sau
```

Mỗi vai là một sub agent với context riêng. Điều phối chỉ giữ trạng thái trong `mkt/STATE.md` nên không bao giờ "đầy đầu".

## Vòng lặp tuần

```
Tuần 1   strategist ∥ creative ∥ researcher ∥ aso ∥ designer ∥ koc → STRATEGY + CALENDAR 12 tuần + SWIPE + nhạc
         + từ khoá + nhận diện + 20 KOC đầu; ngày 0 creative brief nhanh 1 video → video đầu lên ngay trong ngày
         → hỏi bạn MỘT lần: chọn thông điệp + xác nhận bộ kênh
Mỗi tuần (chuyến C<n>)
  B1     mở chuyến từ CALENDAR + quyết định tuần trước + PRODUCT_FEEDBACK → cấp ID, giao song song
         writer ×2–3 ∥ creative (brief 7 video/app) ∥ designer ∥ community ∥ koc ∥ (researcher, aso khi tới lượt)
         video: brief → video ×n (≤3 clip/agent, dry-run) → localizer → render → reviewer → publisher
  B2     reviewer duyệt cuốn chiếu (≥80 điểm, trượt cứng A1–A10) → approved / sửa (≤2 vòng) / HOLD chờ bạn
  B3     publisher lên lịch cả chuyến MỘT lần qua Post for Me (mỗi kênh caption + giờ riêng)
  B4     engager chạy hằng ngày: trả lời, bình luận đầu chứa link, gom feedback + bình luận hay cho creative
  B5     đóng tuần: analyst đo theo khuôn × hook → giết/nhân bản khuôn → WEEKLY_REPORT → "Quyết định tuần trước" → quay B1
  tick   publisher ∥ engager ∥ koc (hộp thư, nhắc, đo) · đệm video approved < 2/app → mở sản xuất ngay
         ↳ pre → launch → live tự chuyển theo ngày ra mắt / qa/STATE.md của izi-team
```

Giai đoạn và tỷ lệ nội dung (xem `skills/mkt-playbook/FORMATS.md`):

| Giai đoạn | Khi nào | Nội dung | Số chính |
|---|---|---|---|
| `t0` | chưa quyết build, thử 2–3 ý tưởng | 100% về vấn đề, mỗi ý tưởng 3–5 bài | xem hết, bình luận, lưu → chọn ý tưởng |
| `pre` | đang build (1–2 tuần với app AI) | 70% giải trí/đồng cảm/giá trị · 15% về app · 15% hội thoại; video nhắc app ≤1/4, không ở 3s đầu | người vào nhóm dùng thử |
| `launch` | tuần 0–2 | 45% giải trí/giá trị · 40% app · 15% hội thoại · launch platform (global) | cài tuần đầu, rating |
| `live` | sau ra mắt, không dừng | 55% giải trí/giá trị · 30% app · 15% hội thoại · SEO/GEO · Zalo OA | cài organic/tuần, giữ chân, referral |

## Vì sao nó khác "bộ skill marketing"

- **Chạy tuần, không chạy một lệnh**: Stop hook + `mkt/STATE.md` giữ vòng lặp; cron `/mkt tick` mỗi sáng đăng bài đến hạn và trả lời bình luận không cần bạn mở máy.
- **Đo rồi mới đổi**: analyst kéo số thật (Post for Me results, insights, store console, UTM) theo kênh × khuôn; tuần sau tăng khuôn thắng, bỏ khuôn thua. Content không đo = không học.
- **Nối thẳng với code**: đọc `qa/SPEC.md`, `FEATURES.md`, `RELEASE_NOTES`, ảnh chụp, mockup của izi-team làm nguyên liệu; trả lại `mkt/PRODUCT_FEEDBACK.md` (người dùng hỏi gì, than gì) để `/team` đưa vào đợt sau. Reviewer chặn mọi câu hứa tính năng chưa `merged`.
- **Kênh Việt Nam lẫn global**: Facebook Page/Group, Zalo OA/ZNS, Threads, TikTok Shop; và TikTok/Shorts/Reels/X/Reddit/Product Hunt cho app bán ra thế giới. `both` = hai bản viết riêng, không dịch máy.
- **Không nhìn ra AI**: video theo 10 khuôn V1–V10 lấy từ video đang viral thật (chuyện tin nhắn, POV, trả lời bình luận, quiz, danh sách đáng lưu, khoảnh khắc ăn tiền, remix trend, founder, trước/sau, series nhân vật), ≤2 liên tiếp cùng khuôn, ≤40%/tuần; cắt ≤2s, không badge "MOCKUP" trên hình, giọng Gemini/Chirp/FPT thay edge-tts, nhạc có giấy phép; bài chữ 9 khuôn, ≤30%/tuần; cùng video khác kênh phải khác hook, caption, cover — né luật "nội dung hàng loạt" của Facebook/YouTube.
- **An toàn tài khoản**: không agent nào đăng khi chưa qua reviewer; community và launch platform chỉ soạn, người thật đăng; chi tiền luôn hỏi; token chỉ ở `.env`, hook chặn ghi token vào `mkt/`.

## Nối với izi-scout và izi-team

Ba plugin chạy độc lập và chỉ trao đổi bằng file trong repo dự án:

| Chiều | File | Ai dùng |
|---|---|---|
| izi-scout → marketing | `handoff/MARKETING_BRIEF.md` (hoặc `scout/handoff/IDEA-xxx/`) | `/mkt-setup` ghi `BRIEF:` vào STATE; strategist và aso bắt đầu từ brief thay vì nghiên cứu lại; KPI và mốc dừng lấy nguyên từ brief |
| izi-scout → marketing (`t0`) | `VALIDATION.md` mục "Test nội dung t0" | strategist chia bài thử cho từng ý tưởng |
| marketing → izi-scout (`t0`) | `mkt/T0_RESULT.md` | validator cập nhật kết luận kiểm chứng |
| marketing → izi-team | `mkt/PRODUCT_FEEDBACK.md` (mỗi dòng một `FB-xxx`) | `/team feedback` biến lỗi thành bug, yêu cầu tính năng thành gợi ý |
| izi-team → marketing | `qa/FEEDBACK_INTAKE.md`, `qa/release/RELEASE_NOTES.md` | engager báo lại người dùng khi bản sửa đã ra |
| marketing → izi-scout | `mkt/METRICS.md` mục `Phễu sản phẩm` | `/scout-review` ngày 14 và 30 không phải hỏi bạn số liệu |

Mang brief sang dự án app: `mkdir -p handoff && cp ../scout/handoff/IDEA-007/*.md handoff/` rồi `/mkt-setup`.

## Cài đặt (5 phút)

**Yêu cầu:** [Claude Code](https://code.claude.com) · Node ≥ 20 · ffmpeg (≥ 7 nếu dùng lemo-opuscar; bản Homebrew không cần `drawtext`) · Python 3 + `pip3 install Pillow` (+ `edge-tts` làm giọng dự phòng, `faster-whisper`/`mlx-whisper` tuỳ chọn cho phụ đề khớp từ) · Xcode simulator hoặc `adb` để quay màn hình app · tài khoản [Post for Me](https://postforme.dev) đã nối các kênh (có gói free) · khoá miễn phí ở bảng dưới (mục Video).

**1. Cài plugin**
```
/plugin marketplace add lehongphuong/izi-marketing-plugin
/plugin install izi-marketing@izi-marketing
```
Plugin mang theo MCP `post-for-me` (đọc `POST_FOR_ME_API_KEY` từ môi trường). Phim đinh cần thêm:
```
claude plugin marketplace add lemomo-ai/lemo-opuscar && claude plugin install lemo-opuscar@lemolab
```

**2. Mở Claude Code ở thư mục dự án** (cùng chỗ với `qa/` của izi-team nếu có — team đọc được SPEC, ảnh chụp, listing):
```
my-project/
  mobile-app/  web-admin/  backend/
  qa/        ← izi-team
  mkt/       ← izi-marketing tạo
  .env       ← POST_FOR_ME_API_KEY=… (gitignore)
```

**3. Chuẩn bị một lần:** `/mkt-setup` — hỏi đúng một lần (app, giai đoạn, thị trường, kênh, chế độ duyệt, ngân sách, giọng thương hiệu, KOC on/off), tạo `mkt/`, allowlist, chép script + tải font, lấy khoá miễn phí (dưới izi-company tự lấy qua Chrome, không bật billing), chạy `voice-test` để bạn nghe và chọn giọng, kiểm token/ffmpeg/Pillow/lemo-opuscar.

**4. Chạy:** `/mkt` — tuần 1 lên chiến lược rồi hỏi bạn chọn thông điệp một lần, sau đó tự chạy.

## Tham số `/mkt`

| | |
|---|---|
| `/mkt` | chạy / chạy tiếp vòng lặp |
| `/mkt t0` · `pre` · `launch` · `live` | đổi giai đoạn (bình thường tự chuyển theo ngày ra mắt) |
| `/mkt vn` · `global` · `both` | thị trường → bộ kênh, ngôn ngữ, múi giờ |
| `/mkt review-all` · `auto` | mọi bài chờ bạn duyệt / reviewer ≥80 là đăng (mặc định `auto`; bài chạm giá, đối thủ, tiền luôn chờ) |
| `/mkt approve P-012 V-003` · `/mkt reject P-012 "lý do"` | xử lý hàng đợi duyệt |
| `/mkt giọng gemini/Kore "nữ miền Nam, kể chuyện"` | đổi giọng thương hiệu (sau khi nghe `mkt/evidence/voice-test/index.html`) |
| `/mkt koc on` · `off` | bật/tắt agent koc liên hệ KOC |
| `/mkt tick` | một lượt ngắn cho cron: đăng bài đến hạn, engager, số liệu, rồi dừng |
| `/mkt week` | ép đóng tuần ngay |
| `/mkt plan` | chỉ chạy strategist + researcher + creative (lên chiến lược, lịch, kho mẫu SWIPE, brief), không sản xuất |
| `/mkt "chủ đề…"` | ưu tiên chủ đề/chiến dịch tuần này |
| `/mkt stop` | tạm dừng (STATUS: PAUSED) |

Cron trên Mac mini (team chạy khi bạn ngủ): `0 8 * * * cd /path/du-an && claude -p "/mkt tick" --dangerously-skip-permissions >> mkt/evidence/tick.log 2>&1`

## Mọi thứ nằm trong `mkt/` của repo

```
mkt/
  STATE.md            tuần, giai đoạn, chuyến, hàng đợi duyệt, đã lên lịch, việc người thật — phiên ngắt, gõ /mkt là chạy tiếp
  STRATEGY.md         chân dung · nỗi đau có nguồn · thông điệp · giọng · kênh · từ cấm · KPI
  CALENDAR.md         12 tuần × kênh × khuôn × chủ đề
  CHANNELS.md         kênh, id tài khoản, giờ đăng, giới hạn (không token)
  POSTS.md            1 dòng/bài: ID · kênh · khuôn · status · giờ · link · UTM · needs_human
  posts/ videos/ assets/ aso/ community/ reviews/ research/ engage/
  videos/V-xxx-<slug>/  brief.md · script.md · loc.md · reel.json · rec/ · out.mp4 (+ out-h2/h3) · contact.png · render.json · caption.md
  swipe/ creative/      SWIPE.md + frames/ (kho video mẫu) · HOOKS.md · COMMENTS.md
  koc/                  PIPELINE.md · CODES.md (mã Pro) · BRIEF.md · TEMPLATES.md · msgs/
  footage/INBOX/        bạn/nhân viên thả clip thật 20–40s vào đây mỗi tuần, kèm tên người quay + người trong hình đã đồng ý (gitignore)
  assets/music|fonts|broll/  nhạc có giấy phép + LIBRARY.md · font OFL · b-roll Pexels/Pixabay; nguồn ghi ở assets/SOURCES.md
  METRICS.md · WEEKLY_REPORT.md   số theo tuần × kênh × khuôn, báo cáo tuần
  PRODUCT_FEEDBACK.md             câu hỏi/than phiền/yêu cầu từ người dùng → đầu vào cho /team
  BLOCKERS.md                     token, tài khoản bị hạn chế, cần người đăng
  runs/<ngày>-tuan<n>/            tuần đã xong
```

Trạng thái bài: `idea → draft → review → approved → scheduled → published → measured`, nhánh `changes` / `held` (chờ người) / `rejected` / `failed`.

## Video: make-reel cho hằng ngày, lemo-opuscar cho phim đinh

Luồng một video (mỗi app 1 video/ngày, luôn đệm ≥2 video approved):
```
creative  brief.md   mẫu SW-xxx đang viral · khuôn V1–V10 · 3 hook · shot list ≤2s/cú · nhạc · giọng · "ai gửi cho ai, vì sao"
  → video     script.md + reel.json — quay màn hình app thật (screenrec + mobile-mcp) > footage INBOX > b-roll > ảnh app > card; make-reel --dry-run
  → localizer loc.md — sửa lời/chữ/caption cho tự nhiên như người bản xứ (bắt buộc trước render)
  → video     make-reel --hook-variants → out.mp4 + out-h2/h3, contact.png, render.json (flags: static_ratio, no_music, edge_tts_fallback…)
  → reviewer  thang mới + trượt cứng A1–A10 → publisher (kênh chính + biến thể hook lên kênh phụ, cờ AI đúng nền tảng)
```

- `python3 mkt/bin/video/make-reel.py mkt/videos/V-xxx-<slug>/reel.json mkt/videos/V-xxx-<slug>/out.mp4 [--dry-run|--hook-variants]` (chạy từ gốc dự án) — dựng video kiểu người làm: cắt ≤2s, ảnh tĩnh luôn chuyển động, phụ đề từng cụm 3 từ có highlight (vẽ bằng Pillow, không cần `drawtext`), nhạc ducking theo giọng, loudnorm −14 LUFS, hook ở frame 0. `tts.py` (giọng nhiều engine), `broll.py` (Pexels/Pixabay, ghi giấy phép), `screenrec.sh` (simulator/adb), `fetch-assets.sh` (font), `voice-test.sh` (nghe thử giọng), `check-tools.sh`. `make-short.py` cũ giữ để dựng lại clip cũ.

Công cụ miễn phí trước — không engine nào bắt buộc trả tiền:

| Việc | Công cụ | Khoá (`.env` / `company.sh secret-set`) | Ghi chú |
|---|---|---|---|
| Giọng đọc | Gemini TTS → Google Chirp 3 HD → FPT.AI (vi) → ElevenLabs → edge-tts | `GEMINI_API_KEY` · `GOOGLE_TTS_API_KEY` · `FPT_TTS_API_KEY` · `ELEVENLABS_API_KEY` | `auto` thử lần lượt; Gemini free tier, Chirp 1M ký tự/tháng, FPT 100k/tháng; edge-tts là dự phòng cuối (cờ `edge_tts_fallback`) |
| B-roll | Pexels / Pixabay API | `PEXELS_API_KEY` · `PIXABAY_API_KEY` | ghi tác giả + giấy phép vào `assets/SOURCES.md` |
| Nhạc | Pixabay Music · YouTube Audio Library | — | creative tải thủ công có giấy phép thương mại; không dùng nhạc trend có bản quyền |
| Font | Be Vietnam Pro · Noto Sans KR/JP · Inter (OFL) | — | `fetch-assets.sh` |
| Quay màn hình | `xcrun simctl` · `adb screenrecord` | — | thao tác app bằng mobile-mcp |
| Phụ đề khớp từ | faster-whisper / mlx-whisper | — | tuỳ chọn |

Lấy khoá không bật billing: `/mkt-setup` dưới izi-company có `## Quyền tự làm` thì tự lấy qua Chrome profile công ty; chạy riêng thì in một dòng hướng dẫn cho mỗi khoá. `check-tools.sh` in khoá nào `có`/`chưa`, không in giá trị.

- [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) — 99 phong cách phim vẽ hoàn toàn bằng code (canvas/WebGL + TTS), cho 1–2 phim đinh mỗi app (giới thiệu, trailer, video store); 30–60 phút và khá nhiều token mỗi phim, nên không dùng cho clip hằng ngày.
- Nếu đã có pipeline video riêng (Video Factory…), sửa `agents/video.md` để gọi nó thay vì script.

## Nó chỉ dừng hỏi bạn khi

Duyệt thông điệp tuần 1 · bài `needs_human` (giá, khuyến mãi, so sánh đối thủ bằng tên, y tế/tài chính/pháp lý) · bất kỳ việc chi tiền (Spark Ads, ZNS; KOC đòi phí gom một lần cuối tuần, mặc định không chi) · tài khoản bị hạn chế / token hết hạn / Post for Me lỗi 3 lần · tín hiệu đỏ (3 tuần số không tăng, nhóm dùng thử < 50 người sau 2 tuần, nhóm → cài < 20%). Khi đó `mkt/STATE.md` ghi `STATUS: NEED_HUMAN` + `Lý do` + `Cần làm`.

### Chạy không người

Đặt `IZI_UNATTENDED=1` (cron, `claude -p`) hoặc để [izi-company](https://github.com/lehongphuong/izi-company-plugin) mở phiên (`IZI_COMPANY=1`): hook `unattended.sh` chặn mọi hộp hỏi, và điều phối lấy câu trả lời từ tham số lệnh, rồi mục `## Trả lời sẵn` trong `CLAUDE.md` của dự án, rồi phương án được khuyên (ghi giả định vào `mkt/STATE.md`). Việc chỉ người thật làm được thì ghi `STATUS: NEED_HUMAN` kèm `Lý do` và `Cần làm` rồi dừng. Ví dụ: `IZI_UNATTENDED=1 claude -p "/mkt tick"`.

Dưới izi-company (0.2.0): `NEED_HUMAN` ghi thêm `Loại: QUYẾT | TAY`, `Phương án`, `Khuyên`, `Dự phòng` — CEO của công ty trả lời câu `QUYẾT` (thông điệp tuần 1, bài held, tín hiệu đỏ, đổi kênh) ngay trong lượt và ghi vào mục `## Quyết định của CEO (izi-company)` của `CLAUDE.md`; chi tiền đi cổng G5 của công ty; chỉ `TAY` (kênh mới, mã 2 bước) tới bạn. `CLAUDE.md` có `## Quyền tự làm (izi-company)` thì publisher và mkt-setup tự nối kênh, tự lấy API key Post for Me qua Chrome profile công ty.

0.3.0 — **một tài khoản = một nước**: publisher và mkt-setup chỉ dùng tài khoản đúng handle/id của app (bộ kênh trong `company/BRAND.md` của izi-company), không gắn theo tên nền tảng; STATE có `NƯỚC`/`NGÔN NGỮ`, giờ đăng theo múi giờ nước; reviewer trả bài sai ngôn ngữ/nước của kênh; analyst báo đỏ khi người xem đúng nước < 50%; strategist ưu tiên Shorts/Reels khi TikTok không tạo ở nước đó.

0.4.0 — **nội dung không nhìn ra AI, đủ sức viral**: 3 vai mới `creative` (kho video đang viral SWIPE, brief từng video, thư viện nhạc), `localizer` (soát lời như người bản xứ trước render), `koc` (nano KOC đổi tài khoản Pro lấy video thật, không tiền; KOC đòi phí → gom tuần thành một QUYẾT G5); engine `make-reel` (quay màn hình thật, b-roll, giọng Gemini/Chirp/FPT, nhạc có giấy phép, cắt ≤2s) thay slideshow ảnh tĩnh; reviewer chấm "dừng lướt" + "không nhìn ra AI" và đánh trượt cứng A1–A10 (badge MOCKUP, giọng edge, không nhạc, ảnh tĩnh >30%…); nhịp **1 video/ngày/app**, đệm ≥2 video approved; app VN đăng tạm chung bộ kênh `tt:vn` của công ty (mỗi app một series), đủ điều kiện thì đề xuất tách tài khoản riêng; analyst đo theo khuôn × hook, giết/nhân bản khuôn sau 10 video. Mỗi tuần bạn chỉ cần thả 1–2 clip thật vào `mkt/footage/INBOX/`.

## ⚠️ Nên biết trước khi bật

- `publisher` **đăng thật** lên tài khoản của bạn qua Post for Me. Tuần đầu nên chạy `/mkt review-all` để xem bài trước; đổi sang `auto` khi tin reviewer.
- Nhóm Facebook/Reddit/diễn đàn của người khác: plugin **không đăng**, chỉ soạn vào `mkt/community/QUEUE.md`. Dùng phần mềm nuôi nick/seeding tự động là cách nhanh nhất mất tài khoản.
- TikTok Content Posting API cần app Post for Me được TikTok duyệt mới đăng public; trước đó bài vào dạng draft trong app.
- Model đã đặt theo vai: strategist/reviewer/designer/creative/localizer Opus · còn lại Sonnet. Đổi trong frontmatter `agents/*.md`.
- `koc` **nhắn thật** cho KOC bằng tài khoản app (≤10 liên hệ mới/ngày/nền tảng, ≤30/tuần/app, nhắc tối đa 1 lần, không hứa tiền, bắt buộc nhãn quảng cáo) qua Claude in Chrome đã nối; không có Chrome thì koc chỉ soạn tin vào `mkt/community/QUEUE.md` cho bạn gửi. Tắt bằng `/mkt koc off` (luôn chặn nhắn).
- Giọng TTS giống người → bài gắn cờ nội dung AI trên TikTok/YouTube (tự gắn nhãn không giảm phân phối; Luật AI VN 134/2025/QH15).

## Tuỳ biến

| Muốn đổi | Sửa ở |
|---|---|
| Kênh, giờ đăng, giới hạn, điều cấm | `plugins/izi-marketing/skills/mkt-playbook/CHANNELS.md` |
| Khuôn bài, tỷ lệ theo giai đoạn, hook/CTA | `…/mkt-playbook/FORMATS.md` |
| Thang chấm reviewer | `…/mkt-playbook/REVIEW.md` |
| Cấu trúc `mkt/`, trạng thái, mẫu file | `…/mkt-playbook/TRACKER.md` |
| Quy trình tuần, số bài mỗi lượt | `…/skills/mkt/SKILL.md` |
| Hành vi từng vai, model | `plugins/izi-marketing/agents/*.md` |
| Script video / Post for Me | `plugins/izi-marketing/scripts/` |

Phát triển local:
```bash
git clone https://github.com/lehongphuong/izi-marketing-plugin && cd izi-marketing-plugin
claude plugin validate .
claude --plugin-dir ./plugins/izi-marketing
```

## Cấu trúc repo

```
.claude-plugin/marketplace.json      ← /plugin marketplace add
plugins/izi-marketing/
  .claude-plugin/plugin.json
  .mcp.json                          post-for-me (MCP chính thức của Post for Me)
  skills/mkt/                        /mkt — điều phối vòng lặp tuần
  skills/mkt-setup/                  /mkt-setup
  skills/mkt-playbook/               TRACKER · CHANNELS · FORMATS · REVIEW
  agents/                            strategist · researcher · creative · writer · video · localizer · designer · aso · community · koc · reviewer · publisher · engager · analyst
  hooks/hooks.json                   Stop (giữ vòng lặp) · UserPromptSubmit/SubagentStart/Stop (sổ phiên, sổ agent) · PreToolUse (secret-guard)
  scripts/                           keep-going.sh · agent-track.sh · secret-guard.sh · state-trim.sh · pfm.sh
  scripts/video/                     make-reel.py · tts.py · broll.py · screenrec.sh · fetch-assets.sh · voice-test.sh · check-tools.sh · make-short.py (cũ) · tests/
```

## Lộ trình

- [x] 0.1 — khung team, vòng lặp tuần, Post for Me, video ffmpeg, playbook VN + global
- [x] 0.2 — chạy dưới CEO izi-company: `NEED_HUMAN` kèm `Loại: QUYẾT | TAY` + phương án; publisher tự nối/nối lại kênh qua Chrome; mkt-setup tự lấy `POST_FOR_ME_API_KEY` từ dashboard
- [x] 0.3 — một tài khoản = một nước; đăng từ ngày 0
- [x] 0.4 — nội dung không nhìn ra AI: creative · localizer · koc, make-reel, thang review mới A1–A10, 1 video/ngày/app, 3 biến thể hook
- [ ] 0.5 — văn phòng theo dõi (`/mkt-office`, Kanban lịch content + số tuần này, tái dùng office của izi-team)
- [ ] 0.6 — Zalo OA/ZNS và Meta Graph trực tiếp cho engager (bình luận đầu, inbox) · đọc store console tự động
- [ ] 0.7 — ElevenLabs/video AI/KOC trả phí khi có ngân sách · Spark Ads cho clip thắng

## Đóng góp

Issue và PR đều hoan nghênh — đặc biệt là luật kênh cho thị trường khác, khuôn content theo ngành, và bản tiếng Anh của playbook.

MIT © [IZI Software](https://izisoft.io) · Đà Nẵng, Việt Nam
