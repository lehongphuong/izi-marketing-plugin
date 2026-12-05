<div align="center">

# 📣 izi-marketing

**Một team marketing ảo chạy trong Claude Code — lên chiến lược, viết bài, dựng video, duyệt, đăng, đo rồi tự điều chỉnh tuần sau, cho app của bạn từ lúc đang build tới sau ra mắt.**

*A virtual marketing team for Claude Code: Strategist → Researcher → Writer / Video / Designer / ASO / Community → Reviewer → Publisher → Engager → Analyst, looping week after week.*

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
         ├─ 🔎 researcher  đối thủ, từ khoá, trend TikTok/Threads, câu người dùng đang hỏi
         ├─ ✍️ writer      bài FB/Threads/X, blog SEO/GEO, caption, chuỗi tin Zalo — bản VN và global viết riêng
         ├─ 🎬 video       clip dọc 15–45s bằng ffmpeg + ảnh app + giọng đọc; phim đinh bằng lemo-opuscar; xoay vòng phong cách
         ├─ 🎨 designer    bộ nhận diện kênh, ảnh bài, cover, ảnh chụp store (HTML → PNG)
         ├─ 🏪 aso         từ khoá, listing App Store/Google Play, CPP/CSL, đọc review store
         ├─ 🤝 community   nhóm FB/Zalo, Reddit, launch platform, KOC nhỏ — CHỈ SOẠN, người thật đăng
         ├─ 🧐 reviewer    cổng 100 điểm: đúng sản phẩm · đúng luật · đúng giọng & khác biệt · hiệu quả; ≥80 mới qua
         ├─ 🚀 publisher   lên lịch/đăng qua Post for Me (FB, TikTok, YouTube, Reels, Threads, X, LinkedIn)
         ├─ 💬 engager     trả lời bình luận/inbox/OA hằng ngày, gom feedback về cho /team
         └─ 📊 analyst     đóng tuần: số theo kênh × khuôn, top/bottom, đề xuất đổi gì tuần sau
```

Mỗi vai là một sub agent với context riêng. Điều phối chỉ giữ trạng thái trong `mkt/STATE.md` nên không bao giờ "đầy đầu".

## Vòng lặp tuần

```
Tuần 1   strategist ∥ researcher ∥ aso ∥ designer → STRATEGY + CALENDAR 12 tuần + từ khoá + nhận diện
         → hỏi bạn MỘT lần: chọn thông điệp + xác nhận bộ kênh
Mỗi tuần (chuyến C<n>)
  B1     mở chuyến từ CALENDAR + quyết định tuần trước + PRODUCT_FEEDBACK → cấp ID, giao song song
         writer ×2–3 ∥ video ×1–2 ∥ designer ∥ community ∥ (researcher, aso khi tới lượt)
  B2     reviewer duyệt cuốn chiếu (≥80 điểm) → approved / sửa (≤2 vòng) / HOLD chờ bạn (bài chạm giá, đối thủ, tiền)
  B3     publisher lên lịch cả chuyến MỘT lần qua Post for Me (mỗi kênh caption + giờ riêng)
  B4     engager chạy hằng ngày: trả lời, bình luận đầu chứa link, gom feedback
  B5     đóng tuần: analyst đo → WEEKLY_REPORT → điều phối ghi "Quyết định tuần trước" → quay B1
         ↳ pre → launch → live tự chuyển theo ngày ra mắt / qa/STATE.md của izi-team
```

Giai đoạn và tỷ lệ nội dung (xem `skills/mkt-playbook/FORMATS.md`):

| Giai đoạn | Khi nào | Nội dung | Số chính |
|---|---|---|---|
| `t0` | chưa quyết build, thử 2–3 ý tưởng | 100% về vấn đề, mỗi ý tưởng 3–5 bài | xem hết, bình luận, lưu → chọn ý tưởng |
| `pre` | đang build (1–2 tuần với app AI) | 50% vấn đề · 30% hậu trường từ `qa/` · 20% hội thoại | người vào nhóm dùng thử |
| `launch` | tuần 0–2 | 40% app · 25% vấn đề · launch platform (global) | cài tuần đầu, rating |
| `live` | sau ra mắt, không dừng | 35% vấn đề · 30% app · 25% hội thoại · SEO/GEO · Zalo OA | cài organic/tuần, giữ chân, referral |

## Vì sao nó khác "bộ skill marketing"

- **Chạy tuần, không chạy một lệnh**: Stop hook + `mkt/STATE.md` giữ vòng lặp; cron `/mkt tick` mỗi sáng đăng bài đến hạn và trả lời bình luận không cần bạn mở máy.
- **Đo rồi mới đổi**: analyst kéo số thật (Post for Me results, insights, store console, UTM) theo kênh × khuôn; tuần sau tăng khuôn thắng, bỏ khuôn thua. Content không đo = không học.
- **Nối thẳng với code**: đọc `qa/SPEC.md`, `FEATURES.md`, `RELEASE_NOTES`, ảnh chụp, mockup của izi-team làm nguyên liệu; trả lại `mkt/PRODUCT_FEEDBACK.md` (người dùng hỏi gì, than gì) để `/team` đưa vào đợt sau. Reviewer chặn mọi câu hứa tính năng chưa `merged`.
- **Kênh Việt Nam lẫn global**: Facebook Page/Group, Zalo OA/ZNS, Threads, TikTok Shop; và TikTok/Shorts/Reels/X/Reddit/Product Hunt cho app bán ra thế giới. `both` = hai bản viết riêng, không dịch máy.
- **Không nhàm**: 12 khuôn bài xoay vòng, ≤30%/tuần cùng khuôn; video đổi phong cách từng clip (zoom · pan · slideshow · chat mockup · before/after · phim lemo-opuscar); cùng video khác kênh phải khác hook, caption, cover — né luật "nội dung hàng loạt" của Facebook/YouTube.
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

**Yêu cầu:** [Claude Code](https://code.claude.com) · Node ≥ 20 · ffmpeg (≥ 7 nếu dùng lemo-opuscar) · Python 3 + `pip3 install edge-tts` (giọng đọc vi/en miễn phí) · tài khoản [Post for Me](https://postforme.dev) đã nối các kênh (có gói free).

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

**3. Chuẩn bị một lần:** `/mkt-setup` — hỏi đúng một lần (app, giai đoạn, thị trường, kênh, chế độ duyệt, ngân sách), tạo `mkt/`, allowlist, kiểm token/ffmpeg/edge-tts/lemo-opuscar.

**4. Chạy:** `/mkt` — tuần 1 lên chiến lược rồi hỏi bạn chọn thông điệp một lần, sau đó tự chạy.

## Tham số `/mkt`

| | |
|---|---|
| `/mkt` | chạy / chạy tiếp vòng lặp |
| `/mkt t0` · `pre` · `launch` · `live` | đổi giai đoạn (bình thường tự chuyển theo ngày ra mắt) |
| `/mkt vn` · `global` · `both` | thị trường → bộ kênh, ngôn ngữ, múi giờ |
| `/mkt review-all` · `auto` | mọi bài chờ bạn duyệt / reviewer ≥80 là đăng (mặc định `auto`; bài chạm giá, đối thủ, tiền luôn chờ) |
| `/mkt approve P-012 V-003` · `/mkt reject P-012 "lý do"` | xử lý hàng đợi duyệt |
| `/mkt tick` | một lượt ngắn cho cron: đăng bài đến hạn, engager, số liệu, rồi dừng |
| `/mkt week` | ép đóng tuần ngay |
| `/mkt plan` | chỉ chạy strategist + researcher |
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
  METRICS.md · WEEKLY_REPORT.md   số theo tuần × kênh × khuôn, báo cáo tuần
  PRODUCT_FEEDBACK.md             câu hỏi/than phiền/yêu cầu từ người dùng → đầu vào cho /team
  BLOCKERS.md                     token, tài khoản bị hạn chế, cần người đăng
  runs/<ngày>-tuan<n>/            tuần đã xong
```

Trạng thái bài: `idea → draft → review → approved → scheduled → published → measured`, nhánh `changes` / `held` (chờ người) / `rejected` / `failed`.

## Video: ffmpeg cho hằng ngày, lemo-opuscar cho phim đinh

- `mkt/bin/video/make-short.py scenes.json out.mp4` — từ ảnh chụp app + chữ + giọng đọc (edge-tts) ra clip 1080×1920 có phụ đề, nhạc nền tuỳ chọn, phong cách `zoom | pan | static`; vài phút một clip, không dịch vụ ngoài.
- [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) — 99 phong cách phim vẽ hoàn toàn bằng code (canvas/WebGL + TTS), cho 1–2 phim đinh mỗi app (giới thiệu, trailer, video store); 30–60 phút và khá nhiều token mỗi phim, nên không dùng cho clip hằng ngày.
- Nếu đã có pipeline video riêng (Video Factory…), sửa `agents/video.md` để gọi nó thay vì script.

## Nó chỉ dừng hỏi bạn khi

Duyệt thông điệp tuần 1 · bài `needs_human` (giá, khuyến mãi, so sánh đối thủ bằng tên, y tế/tài chính/pháp lý) · bất kỳ việc chi tiền (Spark Ads, KOC, ZNS) · tài khoản bị hạn chế / token hết hạn / Post for Me lỗi 3 lần · tín hiệu đỏ (3 tuần số không tăng, nhóm dùng thử < 50 người sau 2 tuần, nhóm → cài < 20%). Khi đó `mkt/STATE.md` ghi `STATUS: NEED_HUMAN` + `Lý do` + `Cần làm`.

### Chạy không người

Đặt `IZI_UNATTENDED=1` (cron, `claude -p`) hoặc để [izi-company](https://github.com/lehongphuong/izi-company-plugin) mở phiên (`IZI_COMPANY=1`): hook `unattended.sh` chặn mọi hộp hỏi, và điều phối lấy câu trả lời từ tham số lệnh, rồi mục `## Trả lời sẵn` trong `CLAUDE.md` của dự án, rồi phương án được khuyên (ghi giả định vào `mkt/STATE.md`). Việc chỉ người thật làm được thì ghi `STATUS: NEED_HUMAN` kèm `Lý do` và `Cần làm` rồi dừng. Ví dụ: `IZI_UNATTENDED=1 claude -p "/mkt tick"`.

Dưới izi-company (0.2.0): `NEED_HUMAN` ghi thêm `Loại: QUYẾT | TAY`, `Phương án`, `Khuyên`, `Dự phòng` — CEO của công ty trả lời câu `QUYẾT` (thông điệp tuần 1, bài held, tín hiệu đỏ, đổi kênh) ngay trong lượt và ghi vào mục `## Quyết định của CEO (izi-company)` của `CLAUDE.md`; chi tiền đi cổng G5 của công ty; chỉ `TAY` (kênh mới, mã 2 bước) tới bạn. `CLAUDE.md` có `## Quyền tự làm (izi-company)` thì publisher và mkt-setup tự nối kênh, tự lấy API key Post for Me qua Chrome profile công ty.

0.3.0 — **một tài khoản = một nước**: publisher và mkt-setup chỉ dùng tài khoản đúng handle/id của app (bộ kênh trong `company/BRAND.md` của izi-company), không gắn theo tên nền tảng; STATE có `NƯỚC`/`NGÔN NGỮ`, giờ đăng theo múi giờ nước; reviewer trả bài sai ngôn ngữ/nước của kênh; analyst báo đỏ khi người xem đúng nước < 50%; strategist ưu tiên Shorts/Reels khi TikTok không tạo ở nước đó.

## ⚠️ Nên biết trước khi bật

- `publisher` **đăng thật** lên tài khoản của bạn qua Post for Me. Tuần đầu nên chạy `/mkt review-all` để xem bài trước; đổi sang `auto` khi tin reviewer.
- Nhóm Facebook/Reddit/diễn đàn của người khác: plugin **không đăng**, chỉ soạn vào `mkt/community/QUEUE.md`. Dùng phần mềm nuôi nick/seeding tự động là cách nhanh nhất mất tài khoản.
- TikTok Content Posting API cần app Post for Me được TikTok duyệt mới đăng public; trước đó bài vào dạng draft trong app.
- Model đã đặt theo vai: strategist/reviewer/designer Opus · còn lại Sonnet. Đổi trong frontmatter `agents/*.md`.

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
  agents/                            strategist · researcher · writer · video · designer · aso · community · reviewer · publisher · engager · analyst
  hooks/hooks.json                   Stop (giữ vòng lặp) · UserPromptSubmit/SubagentStart/Stop (sổ phiên, sổ agent) · PreToolUse (secret-guard)
  scripts/                           keep-going.sh · agent-track.sh · secret-guard.sh · state-trim.sh · pfm.sh · video/make-short.py · video/check-tools.sh
```

## Lộ trình

- [x] 0.1 — khung team, vòng lặp tuần, Post for Me, video ffmpeg, playbook VN + global
- [x] 0.2 — chạy dưới CEO izi-company: `NEED_HUMAN` kèm `Loại: QUYẾT | TAY` + phương án; publisher tự nối/nối lại kênh qua Chrome; mkt-setup tự lấy `POST_FOR_ME_API_KEY` từ dashboard
- [ ] 0.3 — văn phòng theo dõi (`/mkt-office`, Kanban lịch content + số tuần này, tái dùng office của izi-team)
- [ ] 0.4 — Zalo OA/ZNS và Meta Graph trực tiếp cho engager (bình luận đầu, inbox) · đọc store console tự động
- [ ] 0.5 — A/B hook tự động (2 bản cùng clip, analyst chọn) · Spark Ads cho clip thắng khi có ngân sách

## Đóng góp

Issue và PR đều hoan nghênh — đặc biệt là luật kênh cho thị trường khác, khuôn content theo ngành, và bản tiếng Anh của playbook.

MIT © [IZI Software](https://izisoft.io) · Đà Nẵng, Việt Nam
