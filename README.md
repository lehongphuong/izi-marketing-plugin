<div align="center">

# 📣 izi-marketing

**Một team marketing ảo chạy trong Claude Code — lên chiến lược, viết bài, dựng video, duyệt, đăng, đo rồi tự điều chỉnh tuần sau, cho app của bạn từ lúc đang build tới sau ra mắt.**

*A virtual marketing team for Claude Code: Strategist → Researcher ∥ Creative → Writer / Video / Localizer / Designer / ASO / Community / KOC → Reviewer → Publisher → Engager → Analyst, looping week after week — plus a Showrunner and a Director who turn each app into a voiced manga series, one episode per app per day.*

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
         ├─ 📝 showrunner  (Opus high) sổ phim: BIBLE, mùa, dàn tuần WK-nn, SCRIPT từng tập; casting nhân vật (hồ sơ, kho hình Gemini, giọng khoá); giữ CONTINUITY/FACTS
         ├─ 🎞️ director    (Sonnet medium) dựng một tập phim manga lồng tiếng từ SCRIPT: ghép kho hình, ≤3 hình mới, Gemini TTS, nhạc + SFX bằng code, readcheck, Whisper, contact sheet
         ├─ 🎬 video       make-reel cho store, landing, quay màn hình app: quay màn hình thật, b-roll, footage, giọng, nhạc, phụ đề, 3 biến thể hook; phim đinh `L-xxx` bằng lemo-opuscar
         ├─ 🗣️ localizer   soát lời/chữ/caption như người bản xứ trước khi render, diệt "văn AI" (vi/ko/en/ja)
         ├─ 🎨 designer    bộ nhận diện kênh, ảnh bài, cover (không badge), ảnh chụp store (HTML → PNG)
         ├─ 🏪 aso         từ khoá, listing App Store/Google Play, CPP/CSL, đọc review store
         ├─ 🤝 community   nhóm FB/Zalo, Reddit, launch platform — CHỈ SOẠN, người thật đăng
         ├─ 🤳 koc         tìm nano KOC (1k–50k), tự nhắn bằng tài khoản app, đổi tài khoản Pro lấy 1 video thật — không tiền
         ├─ 🧐 reviewer    (Sonnet; Opus khi chấm dàn tuần) cổng 100 điểm: bài/make-reel theo A1–A10, tập phim theo hook 2s · hài · cliffhanger · nhất quán · không quảng cáo lộ liễu, trượt cứng P1–P8
         ├─ 🚀 publisher   (Haiku) lên lịch/đăng qua Post for Me (FB, TikTok, YouTube, Reels, Threads, X, LinkedIn); tập phim lúc SERIES_SLOT, mọi kênh cùng lúc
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

Chế độ series (`SERIES: on`, mặc định cho app mới từ 0.5.0) chạy song song với chuyến tuần, thay luồng video make-reel trên MXH:

```
CHỦ NHẬT (giờ địa phương) — hoặc bất cứ ngày nào "kịch bản trước" < 4 tập
  showrunner (Opus)    viết dàn tuần WK-nn (7 tập) + SCRIPT.md từng tập; casting nhân vật mới (hồ sơ + giọng + kho qua Batch)
  localizer (Opus)     L1: soát lời thoại + chữ trên hình của 7 SCRIPT → loc.md (TRƯỚC khi tốn TTS)
  reviewer (Opus)      chấm dàn tuần → reviews/WK-nn.md; soát lại các tập đã lên sóng trong tuần
  cổng dàn tuần        tuần phim 1–2 (SERIES_HUMAN_UNTIL): bạn · sau đó: CEO (dưới izi-company) / tự duyệt khi ≥80 · mùa mới: luôn bạn
  analyst              số theo tập + mốc quyết định (giữ, đổi mở đầu, tập phụ, đổi giờ)

MỖI NGÀY (tick) — giữ đệm ≥2 tập approved chưa đăng; dựng trước giờ đăng ≥1 ngày
  director (Sonnet) ×≤2 song song (mỗi agent một tập, ≤2 tập/ngày/khoá TTS) → episode.mp4, poster, contact, srt, render.json, caption, SERIES-NOTES
  localizer            L2: soát caption.md
  reviewer (Sonnet)    thang tập phim; trượt → director sửa (≤2 vòng)
  điều phối            series.py merge (SERIES-NOTES → sổ phim) khi APPROVE; áp cổng tập (bạn tới tuần phim 2, sau đó tự đăng)
  publisher (Haiku)    đăng lúc SERIES_SLOT (mặc định 20:00) trên mọi kênh video đã nối cùng lúc; app chưa có kênh → để approved chờ kênh
```

Một tập mất 25–45 phút máy khi không có nhân vật mới, khoảng 60 phút khi có casting. Hai app, hoặc hai tập của cùng app, dựng song song được.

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
- **Phim có cốt truyện, không phải clip quảng cáo**: mỗi app một series manga lồng tiếng, hook 2 s, cliffhanger bắt buộc, nhân vật và sự thật giữ nguyên giữa các tập nhờ sổ phim (`FACTS.tsv` + `series.py check`); tên app chỉ ở con dấu cuối và bình luận đầu.
- **Không nhìn ra AI**: make-reel theo 10 khuôn V1–V10 lấy từ video đang viral thật (chuyện tin nhắn, POV, trả lời bình luận, quiz, danh sách đáng lưu, khoảnh khắc ăn tiền, remix trend, founder, trước/sau, series nhân vật), ≤2 liên tiếp cùng khuôn, ≤40%/tuần; cắt ≤2s, không badge "MOCKUP" trên hình, giọng Gemini/Chirp/FPT thay edge-tts, nhạc có giấy phép; bài chữ 9 khuôn, ≤30%/tuần; cùng video khác kênh phải khác hook, caption, cover — né luật "nội dung hàng loạt" của Facebook/YouTube.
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

**Yêu cầu:** [Claude Code](https://code.claude.com) · Node ≥ 20 · ffmpeg (≥ 7 nếu dùng lemo-opuscar; bản Homebrew không cần `drawtext`) · lemo-opuscar + `.venv` của nó cho phim nhiều tập · `GEMINI_API_KEY` (ảnh phim cần tài khoản đã nạp tiền) · Python 3 + `pip3 install Pillow` (+ `edge-tts` làm giọng dự phòng, `faster-whisper`/`mlx-whisper` tuỳ chọn cho phụ đề khớp từ) · Xcode simulator hoặc `adb` để quay màn hình app · tài khoản [Post for Me](https://postforme.dev) đã nối các kênh (có gói free) · khoá miễn phí ở bảng dưới (mục Video).

**1. Cài plugin**
```
/plugin marketplace add lehongphuong/izi-marketing-plugin
/plugin install izi-marketing@izi-marketing
```
Plugin mang theo MCP `post-for-me` (đọc `POST_FOR_ME_API_KEY` từ môi trường). Phim nhiều tập và phim đinh cần thêm [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) (thư viện ở `~/lemo-opuscar`, `/mkt-setup series init` tự chạy `setup.sh deps voice` khi đã có skill):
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

**3. Chuẩn bị một lần:** `/mkt-setup` — hỏi đúng một lần (app, giai đoạn, thị trường, kênh, chế độ duyệt, ngân sách, giọng thương hiệu, KOC on/off, phim nhiều tập on/off), tạo `mkt/`, allowlist, chép script + tải font, lấy khoá miễn phí (dưới izi-company tự lấy qua Chrome, không bật billing), chạy `voice-test` để bạn nghe và chọn giọng, kiểm token/ffmpeg/Pillow/lemo-opuscar.

**4. Bật phim (một lần):** `/mkt-setup series init [--adopt] [title="Chuyện làm ca"] [hashtag=chuyenlamca]` — chép engine `scripts/series/` vào `mkt/bin/series/`, kiểm lemo-opuscar, tạo sổ phim `mkt/series/` (`--adopt` khi đã có `mkt/series/BIBLE.md`: không ghi đè), ghi khoá STATE phim (`SERIES: init`, giờ đăng 20:00, bạn duyệt tới WK-02, trần ảnh ₫300.000/tháng), rồi giao showrunner dựng kho hình đầu tiên và chọn giọng từng nhân vật. Setup lần đầu với `Phim: on` trong `## Trả lời sẵn` chạy bước này luôn.

**5. Chạy:** `/mkt` — tuần 1 lên chiến lược rồi hỏi bạn chọn thông điệp một lần, sau đó tự chạy. Có phim thì bạn duyệt SEASON-1 + WK-01 một lượt, từ đó mỗi ngày một tập.

## Tham số `/mkt`

| | |
|---|---|
| `/mkt` | chạy / chạy tiếp vòng lặp |
| `/mkt t0` · `pre` · `launch` · `live` | đổi giai đoạn (bình thường tự chuyển theo ngày ra mắt) |
| `/mkt vn` · `global` · `both` | thị trường → bộ kênh, ngôn ngữ, múi giờ |
| `/mkt review-all` · `auto` | mọi bài chờ bạn duyệt / reviewer ≥80 là đăng (mặc định `auto`; bài chạm giá, đối thủ, tiền luôn chờ) |
| `/mkt approve P-012 V-003` · `/mkt reject P-012 "lý do"` | xử lý hàng đợi duyệt |
| `/mkt approve WK-02` · `/mkt reject WK-02 "lý do"` | duyệt / trả dàn tuần phim (showrunner sửa rồi chấm lại) |
| `/mkt approve F-007 F-008` · `/mkt reject F-007 "lý do"` | duyệt / loại tập phim (làm lại cùng F-ID; slot trống thì lùi cả chuỗi +1 ngày) |
| `/mkt series on` · `off` | bật/tắt chế độ phim (`off` → video MXH quay về make-reel, sổ phim giữ nguyên) |
| `/mkt slot 20:30` | đổi giờ đăng tập phim (giờ địa phương, mọi kênh cùng lúc) |
| `/mkt budget 500000` | trần tiền ảnh Gemini của phim mỗi tháng (₫); dưới trần tự chi, vượt thì hỏi |
| `/mkt human-until WK-03` · `none` | dàn + tập tới tuần phim này do bạn duyệt (mặc định WK-02; mùa mới luôn bạn duyệt) |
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
  videos/V-xxx-<slug>/  make-reel: brief.md · script.md · loc.md · reel.json · rec/ · out.mp4 (+ out-h2/h3) · contact.png · render.json · caption.md
  videos/F-xxx-<slug>/  tập phim (F-xxx = số tập tích luỹ): episode.json · SCRIPT.md · loc.md · voice/lines.tsv · tools/ · film.js · kit.js · mix.py · build.sh
                        → episode.mp4 · poster.jpg · contact.jpg · subtitles.srt · caption.md · render.json · SERIES-NOTES.md · METRICS.md · CREDITS
  videos/L-xxx-<slug>/  phim đinh lemo-opuscar cho store/landing
  series/               sổ phim (chỉ một series mỗi app):
                        SERIES.json (tên, hashtag, màu, font, model TTS/ảnh, đơn giá) · BIBLE.md · SEASON-<s>.md · weeks/WK-nn.md (dàn tuần = đơn vị duyệt)
                        characters/<id>.md (ngoại hình, trang phục khoá, prompt khoá, cấm vẽ, giọng) · CONTINUITY.md · FACTS.tsv · COST.md
                        library/ (INDEX.md, raw/ cut/ refs/ prompts/ rejected/ — giữ trong git) · casting/ · voice-cast/ · archive/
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

## Phim nhiều tập cho MXH, make-reel cho store/landing

### Phim manga nhiều tập (video chính, 1 tập/ngày/app)

Mỗi app một series: showrunner viết, director dựng bằng engine `mkt/bin/series/` (khung Manga Panels chạy trên lemo-opuscar). Hình theo cách **kho hình**: vẽ kho nhân vật và bối cảnh bằng Gemini image một lần (Batch, nửa giá), mỗi tập ghép bằng code, thêm tối đa 3 hình mới, mỗi hình sinh lại tối đa 2 lần. Giọng là Gemini TTS, mỗi nhân vật một giọng khoá trong hồ sơ (không edge-tts/Microsoft), cảm xúc bằng thẻ inline `[laughing]`. Nhạc và SFX tổng hợp bằng code, không mẫu âm thanh bên thứ ba.

```
python3 mkt/bin/series/series.py status --mkt mkt --json          # điều phối quyết từ đây: đệm, kịch bản trước, tập cần dựng, chi tiền
python3 mkt/bin/series/series.py new --mkt mkt --n 7 --slug doi-ca --title "Đổi ca" --wk WK-01
python3 mkt/bin/series/series.py scaffold mkt/videos/F-007-doi-ca && (cd mkt/videos/F-007-doi-ca && sh build.sh)
python3 mkt/bin/series/series.py check mkt/videos/F-007-doi-ca --air 2026-12-13T20:00:00+07:00   # P1–P8 tự động; trượt cứng → exit 6
python3 mkt/bin/series/series.py merge --mkt mkt mkt/videos/F-007-doi-ca/SERIES-NOTES.md        # chỉ merge ghi CONTINUITY/FACTS/INDEX/COST
python3 mkt/bin/video/tts.py --usage --model <model>                                               # hạn mức TTS hôm nay
```

- **Cổng duyệt**: tuần phim 1–2 bạn duyệt cả dàn lẫn từng tập; từ tuần 3 CEO izi-company duyệt dàn (chạy riêng: tự duyệt khi reviewer ≥80), tập reviewer ≥80 là tự đăng; mùa mới luôn bạn duyệt. `/mkt reject F-xxx` được bất cứ lúc nào.
- **Đăng**: tiêu đề `<tên phim> #<n>: <câu hook>` + hashtag series; mọi kênh video cùng giờ, cùng file (ngoại lệ có chủ ý của luật "lệch giờ / khác hook"); tên app + link chỉ ở bình luận đầu và bio; cờ nội dung AI luôn bật. Tập chưa duyệt tới giờ thì ngày đó trống, cả chuỗi lùi +1 ngày; không đăng bù.
- **App chưa có kênh** (vd app tiếng Hàn chờ kênh): tập vẫn dựng và duyệt, để `approved` chờ kênh, đệm tối đa 3 tập.
- **Đo**: analyst ghi bảng `## Phim theo tập` (qua 2s/3s, xem hết, tới cliffhanger, follow 48h, bình luận "tập sau", chi Gemini, phút máy) và mốc quyết định `SERIES_DECISION` (giữ / đổi mở đầu / tập phụ / chuẩn bị mùa 2), đề xuất đổi giờ đăng sau tuần 1.

**Phụ thuộc lemo-opuscar và giấy phép.** Engine **gọi** `$LIB/core/render/{events,video,readcheck,still}.mjs`, `mux.sh`, `srt.py`, `sheet.py`, `$LIB/core/audio/sfx.py` và `$LIB/.venv/bin/python` (numpy, scipy, soundfile, faster-whisper); `LIB` mặc định `~/lemo-opuscar`. Plugin không chép `core/` của lemo. Phần chép vào plugin chỉ là **code** phỏng theo demo Manga Panels (MIT, thông báo giữ trong `template/CREDITS`). Tài liệu, `STYLE.md`, prompt demo và style suffix của lemo là **CC BY-NC**, nên không có trong plugin: `library/style_suffix.txt` viết mới; director chỉ đọc `$LIB/styles/manga-panels/STYLE.md` lúc làm phim. Bản lemo mới đổi API có thể làm build gãy — `scripts/series/tests/run.sh` (render `QUICK=1`) bắt được khi máy có LIB.

### make-reel cho store, landing, quay màn hình app

Khi `SERIES: on`, make-reel **không đăng lên kênh video MXH** — chỉ dựng khi lịch có việc cho store, landing, website hoặc video quay màn hình app. App chưa bật phim (`SERIES: off`/`init`) vẫn chạy nhịp 1 video make-reel/ngày như 0.4.

Luồng một video make-reel:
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

- [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) — 99 phong cách phim vẽ hoàn toàn bằng code (canvas/WebGL + TTS). Ngoài engine phim nhiều tập ở trên, dùng cho 1–2 phim đinh `L-xxx` mỗi app (giới thiệu, trailer, video store) — chỉ cho blog/landing/store.
- Nếu đã có pipeline video riêng (Video Factory…), sửa `agents/video.md` để gọi nó thay vì script.

## Nó chỉ dừng hỏi bạn khi

Duyệt thông điệp tuần 1 · duyệt phim tuần phim 1–2 và mùa mới (không chặn: tập đã duyệt vẫn đăng, chưa duyệt thì lùi lịch) · ảnh phim vượt trần tháng · bài `needs_human` (giá, khuyến mãi, so sánh đối thủ bằng tên, y tế/tài chính/pháp lý) · bất kỳ việc chi tiền (Spark Ads, ZNS; KOC đòi phí gom một lần cuối tuần, mặc định không chi) · tài khoản bị hạn chế / token hết hạn / Post for Me lỗi 3 lần · tín hiệu đỏ (3 tuần số không tăng, nhóm dùng thử < 50 người sau 2 tuần, nhóm → cài < 20%). Khi đó `mkt/STATE.md` ghi `STATUS: NEED_HUMAN` + `Lý do` + `Cần làm`.

### Chạy không người

Đặt `IZI_UNATTENDED=1` (cron, `claude -p`) hoặc để [izi-company](https://github.com/lehongphuong/izi-company-plugin) mở phiên (`IZI_COMPANY=1`): hook `unattended.sh` chặn mọi hộp hỏi, và điều phối lấy câu trả lời từ tham số lệnh, rồi mục `## Trả lời sẵn` trong `CLAUDE.md` của dự án, rồi phương án được khuyên (ghi giả định vào `mkt/STATE.md`). Việc chỉ người thật làm được thì ghi `STATUS: NEED_HUMAN` kèm `Lý do` và `Cần làm` rồi dừng. Ví dụ: `IZI_UNATTENDED=1 claude -p "/mkt tick"`.

Dưới izi-company (0.2.0): `NEED_HUMAN` ghi thêm `Loại: QUYẾT | TAY`, `Phương án`, `Khuyên`, `Dự phòng` — CEO của công ty trả lời câu `QUYẾT` (thông điệp tuần 1, bài held, tín hiệu đỏ, đổi kênh) ngay trong lượt và ghi vào mục `## Quyết định của CEO (izi-company)` của `CLAUDE.md`; chi tiền đi cổng G5 của công ty; chỉ `TAY` (kênh mới, mã 2 bước) tới bạn. `CLAUDE.md` có `## Quyền tự làm (izi-company)` thì publisher và mkt-setup tự nối kênh, tự lấy API key Post for Me qua Chrome profile công ty.

0.3.0 — **một tài khoản = một nước**: publisher và mkt-setup chỉ dùng tài khoản đúng handle/id của app (bộ kênh trong `company/BRAND.md` của izi-company), không gắn theo tên nền tảng; STATE có `NƯỚC`/`NGÔN NGỮ`, giờ đăng theo múi giờ nước; reviewer trả bài sai ngôn ngữ/nước của kênh; analyst báo đỏ khi người xem đúng nước < 50%; strategist ưu tiên Shorts/Reels khi TikTok không tạo ở nước đó.

0.5.0 — **phim manga nhiều tập thay video make-reel trên MXH**: 2 vai mới `showrunner` (Opus) và `director` (Sonnet); `publisher` chạy Haiku, `reviewer` chạy Sonnet hằng ngày (Opus khi chấm dàn tuần); engine `scripts/series/` (`series.py init|new|scaffold|check|merge|cost|status`, kho hình Gemini Batch, khung tập Manga Panels); `tts.py --model`, hạn mức ngày (exit 4 `quota_day`), `--fallback-model` chỉ cho tập đệm, sửa `--style` bị đọc thành lời; thang chấm tập phim + trượt cứng P1–P8; cổng duyệt tuần phim 1–2 qua bạn (dưới izi-company là mục TAY, CEO không duyệt thay), từ tuần 3 CEO duyệt dàn; trần tiền ảnh tháng `IMG_BUDGET_MONTH`; `/mkt-setup series init`. make-reel giữ cho store/landing/quay màn hình; phim đinh đổi ID sang `L-xxx`.

0.4.0 — **nội dung không nhìn ra AI, đủ sức viral**: 3 vai mới `creative` (kho video đang viral SWIPE, brief từng video, thư viện nhạc), `localizer` (soát lời như người bản xứ trước render), `koc` (nano KOC đổi tài khoản Pro lấy video thật, không tiền; KOC đòi phí → gom tuần thành một QUYẾT G5); engine `make-reel` (quay màn hình thật, b-roll, giọng Gemini/Chirp/FPT, nhạc có giấy phép, cắt ≤2s) thay slideshow ảnh tĩnh; reviewer chấm "dừng lướt" + "không nhìn ra AI" và đánh trượt cứng A1–A10 (badge MOCKUP, giọng edge, không nhạc, ảnh tĩnh >30%…); nhịp **1 video/ngày/app**, đệm ≥2 video approved; app VN đăng tạm chung bộ kênh `tt:vn` của công ty (mỗi app một series), đủ điều kiện thì đề xuất tách tài khoản riêng; analyst đo theo khuôn × hook, giết/nhân bản khuôn sau 10 video. Mỗi tuần bạn chỉ cần thả 1–2 clip thật vào `mkt/footage/INBOX/`.

## ⚠️ Nên biết trước khi bật

- `publisher` **đăng thật** lên tài khoản của bạn qua Post for Me. Tuần đầu nên chạy `/mkt review-all` để xem bài trước; đổi sang `auto` khi tin reviewer.
- Nhóm Facebook/Reddit/diễn đàn của người khác: plugin **không đăng**, chỉ soạn vào `mkt/community/QUEUE.md`. Dùng phần mềm nuôi nick/seeding tự động là cách nhanh nhất mất tài khoản.
- TikTok Content Posting API cần app Post for Me được TikTok duyệt mới đăng public; trước đó bài vào dạng draft trong app.
- Model đã đặt theo vai: showrunner/strategist/designer/creative/localizer Opus · director/writer/video/aso/researcher/community/koc/engager/analyst Sonnet · reviewer Sonnet (Opus khi chấm dàn tuần) · publisher Haiku. Đổi trong frontmatter `agents/*.md`.
- **Tiền ảnh Gemini của phim**: ảnh nhân vật/bối cảnh cần tài khoản AI Studio **đã nạp tiền** (free tier không vẽ ảnh). Mỗi lần gọi ghi `mkt/series/COST.md`. Trần tháng `IMG_BUDGET_MONTH` (mặc định ₫300.000/app, đổi bằng `/mkt budget`): dưới trần agent tự chi; vượt trần thì hỏi bạn (dưới izi-company là cổng G5), trong lúc chờ director dựng bằng kho có sẵn. Trần chỉ áp cho ảnh; TTS ghi sổ (≈₫100/câu) nhưng không chặn.
- **Hạn mức Gemini TTS khoảng 100 câu/ngày/khoá** (đếm theo ngày giờ Mỹ, mở lại 15:00 giờ VN; `GEMINI_TTS_DAILY_LIMIT`). Một tập dùng 20–30 câu, nên tối đa 2 tập/ngày/khoá, hai app chung khoá tính chung. Tập sắp đăng chỉ dùng model chính; model phụ chỉ cho tập đệm và phải đọc lại bằng model chính trước 24 h lên sóng.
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
| Luật phim, sổ phim, casting, chi tiền ảnh | `…/mkt-playbook/SERIES.md` |
| Engine phim (khung tập, công cụ kho) | `plugins/izi-marketing/scripts/series/` |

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
  skills/mkt-playbook/               TRACKER · CHANNELS · FORMATS · REVIEW · SERIES (phim nhiều tập)
  agents/                            strategist · researcher · creative · writer · video · localizer · designer · aso · community · koc · showrunner · director · reviewer · publisher · engager · analyst
  hooks/hooks.json                   Stop (giữ vòng lặp) · UserPromptSubmit/SubagentStart/Stop (sổ phiên, sổ agent) · PreToolUse (secret-guard)
  scripts/                           keep-going.sh · agent-track.sh · secret-guard.sh · state-trim.sh · pfm.sh
  scripts/video/                     make-reel.py · tts.py · broll.py · screenrec.sh · fetch-assets.sh · voice-test.sh · check-tools.sh · make-short.py (cũ) · tests/
  scripts/series/                    series.py · library/ (batch.py · jobs.py · cutout.py · style_suffix.txt) · template/ (khung tập Manga Panels + CREDITS) · tests/
```

## Lộ trình

- [x] 0.1 — khung team, vòng lặp tuần, Post for Me, video ffmpeg, playbook VN + global
- [x] 0.2 — chạy dưới CEO izi-company: `NEED_HUMAN` kèm `Loại: QUYẾT | TAY` + phương án; publisher tự nối/nối lại kênh qua Chrome; mkt-setup tự lấy `POST_FOR_ME_API_KEY` từ dashboard
- [x] 0.3 — một tài khoản = một nước; đăng từ ngày 0
- [x] 0.4 — nội dung không nhìn ra AI: creative · localizer · koc, make-reel, thang review mới A1–A10, 1 video/ngày/app, 3 biến thể hook
- [x] 0.5 — phim manga nhiều tập: showrunner · director, engine `scripts/series/`, thang tập phim P1–P8, cổng duyệt tuần phim, trần tiền ảnh tháng, hạn mức TTS
- [ ] 0.6 — văn phòng theo dõi (`/mkt-office`, Kanban lịch content + số tuần này, tái dùng office của izi-team) · phong cách phim khác Manga Panels
- [ ] 0.7 — Zalo OA/ZNS và Meta Graph trực tiếp cho engager (bình luận đầu, inbox) · đọc store console tự động
- [ ] 0.8 — ElevenLabs/video AI/KOC trả phí khi có ngân sách · Spark Ads cho clip thắng

## Đóng góp

Issue và PR đều hoan nghênh — đặc biệt là luật kênh cho thị trường khác, khuôn content theo ngành, và bản tiếng Anh của playbook.

MIT © [IZI Software](https://izisoft.io) · Đà Nẵng, Việt Nam
