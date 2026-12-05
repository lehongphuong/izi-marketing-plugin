# TRACKER — cấu trúc `mkt/`, định dạng bài, trạng thái, quy ước ID

Mọi agent đọc file này trước khi ghi vào `mkt/`. **Gốc `mkt/` chỉ chứa file có tên dưới đây**; kết quả theo chuyến vào thư mục con.

```
mkt/
  STATE.md              CHỈ điều phối ghi — trạng thái vòng lặp (xem mẫu dưới)
  STRATEGY.md           strategist: chân dung, nỗi đau, thông điệp, giọng, kênh, điều CẤM nói, từ cấm
  CALENDAR.md           strategist: lịch 12 tuần × kênh × định dạng × chủ đề; PM cập nhật tuần
  CHANNELS.md           mkt-setup/strategist: kênh, id tài khoản (KHÔNG token), giới hạn đăng/ngày, giờ đăng, quy tắc riêng
  POSTS.md              bảng tổng 1 dòng/bài (publisher cập nhật trạng thái)
  posts/P-001-<slug>.md writer: nội dung + hook + CTA + UTM + nhật ký review
  videos/V-001-<slug>/  video: scenes.json, script.md, out.mp4, cover.png, caption.md, các biến thể hook
  videos/STYLE.md       video: phong cách đã chốt cho kênh (bảng xoay vòng phong cách)
  assets/               designer: ảnh bài, thumbnail, ảnh store, logo; assets/SOURCES.md ghi nguồn + giấy phép
  aso/                  aso: KEYWORDS.md, listing-ios.md, listing-android.md, RANK_LOG.md
  community/            community: TARGETS.md (nhóm/diễn đàn/KOC), QUEUE.md (bài chờ người thật đăng)
  reviews/P-001.md      reviewer: điểm 4 trục + APPROVE/REQUEST_CHANGES
  research/<tuần>.md    researcher: đối thủ, trend, câu hỏi người dùng đang hỏi
  METRICS.md            analyst: số theo tuần theo kênh (bảng); WEEKLY_REPORT.md: báo cáo tuần gần nhất
  PRODUCT_FEEDBACK.md   engager/aso: câu hỏi/than phiền/yêu cầu tính năng từ người dùng → đầu vào cho /team (định dạng ở mục "Nối với izi-scout và izi-team")
  T0_RESULT.md          analyst (chỉ giai đoạn t0): kết quả thử ý tưởng theo IDEA-xxx → đầu vào cho validator của izi-scout
  BLOCKERS.md           kẹt gì cần người (token, bị hạn chế, chi tiền)
  evidence/             publisher: ảnh chụp bài đã đăng, response API (gitignore)
  bin/                  script chép từ plugin mỗi lần /mkt (gitignore)
  runs/<ngày>-tuan<n>/  lưu trữ tuần đã xong (reviews, report, research)
```

## `mkt/CHANNELS.md` — bảng "Bộ kênh"

Cột bắt buộc: `Vai | Kênh | Tài khoản | … | Đăng qua | Trạng thái | Kiểm lúc`. `Tài khoản` = `@handle · <id Post for Me>` của **đúng** tài khoản app này đăng (`—` khi chưa có); cùng nền tảng có thể có nhiều tài khoản của các app/nước khác trong Post for Me, publisher và Trụ sở chỉ nhận tài khoản khớp handle/id ở ô này. Workspace izi-company: handle lấy từ bộ kênh của app trong `company/BRAND.md`. Ô **Trạng thái mở đầu bằng đúng một từ khoá** dưới đây (Trụ sở izi-company và điều phối đọc từ khoá này; ghi chú để sau dấu ` — `):

| Từ khoá | Nghĩa | Ai đăng |
|---|---|---|
| `đã nối (<id>)` | tài khoản `connected` trong Post for Me | publisher qua Post for Me |
| `đăng qua Chrome` | kênh của mình không có API, đã đăng nhập trong profile Chrome công ty | publisher qua Chrome |
| `người đăng` | nhóm/diễn đàn của người khác (`community/QUEUE.md`) | người thật |
| `console` | App Store Connect / Play Console (ASO) | aso soạn, release/ops/người thật nộp |
| `chờ tài khoản` · `chờ kênh` · `chờ nối` | chưa có tài khoản/kênh, hoặc có mà chưa nối | — (publisher kiểm lại mỗi lượt và tick) |
| `chờ duyệt chi` | cần tiền (G5) | — |
| `bỏ` | không dùng nữa (chỉ khi quyết định bỏ hẳn, không dùng cho "tạm chờ tài khoản") | — |

Ví dụ: `chờ tài khoản — Naver cần xác minh SĐT KR (H-016 mục 3); kho 3 bài`. Không ghi trạng thái build/review của app vào ô này (`1.0(2) WAITING_FOR_REVIEW` → ghi `console — 1.0(2) WAITING_FOR_REVIEW`). `Kiểm lúc` = lần publisher kiểm gần nhất (`YYYY-MM-DD HH:MM`). Publisher ghi kết quả `pfm.sh accounts` vào `mkt/evidence/accounts-<ngày>.json` mỗi lượt; Trụ sở coi kênh Post for Me có tài khoản `connected` trong file đó là đã nối dù chữ chưa sửa.

## ID và trạng thái

- Bài chữ: `P-001` …; video: `V-001` …; ảnh/asset: `A-001`; bài cộng đồng (người thật đăng): `C-001`. Cấp ID = số lớn nhất trong `POSTS.md` + 1 (grep trước khi cấp).
- Trạng thái bài (cột `status` trong POSTS.md): `idea` → `draft` → `review` → `approved` → `scheduled` → `published` → `measured`; nhánh phụ: `changes` (reviewer trả), `rejected` (người dùng từ chối, ghi lý do), `failed` (đăng lỗi), `held` (chờ người: giá, đối thủ, tiền).
- Chế độ duyệt (`REVIEW_MODE` trong STATE): `review-all` = approved vẫn chờ người gõ `/mkt approve`; `auto` = reviewer APPROVE là publisher đăng, trừ bài có cờ `needs_human: yes` (chạm giá/khuyến mãi, so sánh đối thủ bằng tên, chi tiền, nội dung y tế/tài chính/pháp lý).

## `POSTS.md`

```
| ID | Kênh | Định dạng | Chủ đề | Giai đoạn | Tuần | Status | Đăng lúc | Link | UTM | needs_human |
|---|---|---|---|---|---|---|---|---|---|---|
| P-001 | fb-page | bài ảnh | nỗi đau #1 | pre | C1 | published | 2026-12-02 19:00 | https://… | utm_campaign=c1_pain1 | no |
```

## `posts/P-xxx-<slug>.md`

```
---
id: P-001
channel: fb-page | threads | tiktok | youtube | reels | zalo-oa | blog | x | reddit | linkedin
format: bài ảnh | bài chữ | carousel | video ngắn | blog | chuỗi tin | reply
topic: <chủ đề từ CALENDAR>
phase: pre | launch | live
week: C1
hook_type: vấn đề | con số | câu hỏi | before-after | sai lầm | mẹo | hậu trường
cta: tải app | vào nhóm | bình luận | lưu bài | xem video
link: <link + UTM, hoặc "bình luận đầu">
needs_human: no | yes (<lý do>)
status: draft
---
## Nội dung
<đúng bản sẽ đăng, đúng giới hạn ký tự của kênh>

## Bình luận đầu (nếu link để ở bình luận)

## Hashtag

## Nguồn / dữ kiện đã kiểm (mọi con số, tính năng → trỏ về qa/SPEC.md, FEATURES.md hoặc URL)

## Nhật ký
- 2026-12-01 writer: nháp v1
- 2026-12-01 reviewer: 84/100 APPROVE — reviews/P-001.md
```

## `videos/V-xxx-<slug>/`

`script.md` (hook ≤3s, 3–6 cảnh, CTA cuối, lời đọc từng cảnh, ảnh cần) · `scenes.json` (đầu vào cho `mkt/bin/video/make-short.py`) · `out.mp4` + `out.srt` · `cover.png` · `caption.md` (caption riêng từng kênh: tiktok/reels/shorts/fb khác nhau, không copy y hệt) · `hooks.md` (2–3 biến thể hook để A/B). Phim đinh làm bằng lemo-opuscar nằm ở `videos/F-xxx-<slug>/` kèm `STYLE` đã dùng.

## `STATE.md` (mẫu — văn phòng/PM đọc; dòng đơn `Khóa: giá trị` ở đầu, mục nhiều dòng là `## Tên mục` + `- …`, mục rỗng ghi `(trống)`)

```
STATUS: RUNNING | WAITING | NEED_HUMAN | PAUSED | DONE
MODE: loop | tick
GIAI ĐOẠN: t0 | pre | launch | live
THỊ TRƯỜNG: vn | global | both
NƯỚC: vn          (mã ISO 2 chữ của nước chính: vn, us, kr, in…; ngôn ngữ và giờ đăng theo CHANNELS.md)
NGÔN NGỮ: vi      (vi, en, ko, ja, hi…; mọi bài kênh chính viết bằng ngôn ngữ này)
REVIEW_MODE: review-all | auto
TUẦN: 3            (tuần thứ n của lịch)
CHUYẾN: C3
APP: <tên> · <package/bundle> · <store URL nếu có>
QA_DIR: qa/ | none
BRIEF: <đường dẫn MARKETING_BRIEF.md của izi-scout> | none
IDEA: IDEA-007      (chỉ khi có BRIEF)
T0_IDEAS: IDEA-007, IDEA-011   (chỉ giai đoạn t0)
NGÀY RA MẮT: 2026-12-12 (dự kiến)
Lý do: <chỉ khi NEED_HUMAN>
Cần làm: <chỉ khi NEED_HUMAN>
Lúc: <YYYY-MM-DD HH:MM>               (năm dòng này chỉ khi NEED_HUMAN và IZI_COMPANY=1; giờ ghi NEED_HUMAN)
Loại: QUYẾT | TAY
Phương án: a) <…> · b) <…> · c) <…>   (bắt buộc khi QUYẾT)
Khuyên: <chữ cái> — <một câu vì sao>
Dự phòng: <chữ cái tự làm được>        (bắt buộc khi TAY)

## Chuyến hiện tại
- C3: writer#1 P-012 P-013 · writer#2 P-014 · video#1 V-005 · designer A-009 · community C-004 · base CALENDAR tuần 3
## Hàng đợi duyệt (review-all / needs_human)
- (trống)
## Đã lên lịch (chờ đăng)
- P-010 fb-page 12-03 19:00 · V-004 tiktok 12-03 20:00
## Agent đang chạy
- writer: <id> — P-012
## Nhàn rỗi
- aso: (c) hết việc tuần này
## Quyết định tuần trước (từ WEEKLY_REPORT)
- tăng video "sai lầm thường gặp" (xem hết 61%), bỏ carousel trên Threads (0 reply)
## Nhật ký
- 2026-12-01 10:02 mở C3, giao 5 agent
```

## Nối với izi-scout và izi-team

Ba plugin chỉ nói chuyện với nhau bằng file. `mkt/` chỉ team marketing ghi; `qa/` và `scout/` chỉ đọc.

- **`BRIEF` (izi-scout → mkt)**: `MARKETING_BRIEF.md` là điểm xuất phát của STRATEGY, CALENDAR, KEYWORDS và listing. Agent kiểm lại rồi mới dùng (brief viết trước khi có app); chỗ nào làm khác brief thì ghi một dòng lý do ở mục `Khác brief` cuối `STRATEGY.md`. Mục 8 của brief (KPI, mốc D14/D30, mốc dừng chi) chép nguyên vào `STRATEGY.md`, không tự đặt mốc dễ hơn.
- **`PRODUCT_FEEDBACK.md` (mkt → izi-team)**: một bảng, mỗi dòng một ý, câu lặp thì tăng đếm:
  ```
  | ID | Ngày đầu | Kênh | Link | Loại | Nội dung ≤1 dòng | Số lần |
  | FB-012 | 2026-12-03 | tiktok | <url> | lỗi | Bấm lưu ảnh xong app thoát (Android 14) | 4 |
  ```
  Loại: `lỗi` · `than phiền` · `câu hỏi` · `yêu cầu tính năng`. ID cấp tăng dần, không dùng lại. `/team` của izi-team đọc bảng này và ghi kết quả vào `qa/FEEDBACK_INTAKE.md` (FB-xxx → BUG-xxx / gợi ý / bỏ qua); engager đọc file đó để báo lại người dùng khi bản sửa đã phát hành. Không ai sửa cột trạng thái trong `mkt/` thay cho izi-team.
- **`METRICS.md` mục `## Phễu sản phẩm` (mkt → /scout-review)**: analyst giữ một bảng theo tuần với đúng các cột `/scout-review` cần, số nào chưa lấy được ghi `n/a`:
  ```
  ## Phễu sản phẩm
  NGÀY PHÁT HÀNH: 2026-12-12
  | Tuần | Lượt cài | Chi quảng cáo | Xong onboarding % | Xem paywall % | Trial | Trả tiền | Giữ chân D1 % | D7 % | Doanh thu | Điểm · số đánh giá | Nguồn |
  ```
- **`T0_RESULT.md` (mkt → validator của izi-scout)**: giai đoạn `t0`, mỗi ý tưởng trong `T0_IDEAS` một dòng:
  ```
  | IDEA | Bài/video đã đo | View | Xem hết % | Bình luận | Lưu | Follow | Ngưỡng trong VALIDATION | Đạt? | Nguồn |
  ```
  Kèm 3–5 bình luận nguyên văn mỗi ý tưởng (≤25 từ, có link) cho thấy người xem có hay không có nỗi đau đó.

## Quy tắc dữ liệu

- Mọi con số về app (số người dùng, thời gian tiết kiệm, giá) phải có nguồn trong mục "Nguồn / dữ kiện đã kiểm"; không có nguồn → không viết (reviewer chặn).
- Token/API key: chỉ ở `.env` gốc dự án (`POST_FOR_ME_API_KEY`, `ZALO_OA_ACCESS_TOKEN`…); `CHANNELS.md` ghi tên biến, không ghi giá trị. Hook `secret-guard` chặn ghi token vào `mkt/`.
- Ảnh: chỉ ảnh chụp app của mình, ảnh designer tự làm, hoặc Unsplash/Pexels/Pixabay có ghi nguồn trong `assets/SOURCES.md`. Không lấy ảnh người thật, ảnh thương hiệu khác, ảnh từ Google Images.
- Nhạc: chỉ thư viện miễn phí có giấy phép (YouTube Audio Library, Pixabay Music) hoặc nhạc nền của nền tảng khi đăng; ghi nguồn.
- Nội dung do AI tạo: TikTok bật `is_ai_generated` khi video có AI avatar/giọng tổng hợp đóng vai người; YouTube bật `contains_synthetic_media` cùng điều kiện. Video chỉ có ảnh chụp app + chữ + giọng đọc thuyết minh không cần cờ.
- Lưu trữ cuối tuần: `reviews/`, `research/<tuần>`, `WEEKLY_REPORT.md` bản tuần → `runs/<ngày>-tuan<n>/`; `posts/`, `videos/`, `POSTS.md`, `METRICS.md` giữ nguyên (lịch sử để analyst so sánh).
