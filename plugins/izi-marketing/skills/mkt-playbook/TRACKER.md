# TRACKER — cấu trúc `mkt/`, định dạng bài, trạng thái, quy ước ID

Mọi agent đọc file này trước khi ghi vào `mkt/`. **Gốc `mkt/` chỉ chứa file có tên dưới đây**; kết quả theo chuyến vào thư mục con.

```
mkt/
  STATE.md              CHỈ điều phối ghi — trạng thái vòng lặp (xem mẫu dưới)
  STRATEGY.md           strategist: chân dung, nỗi đau, thông điệp, giọng, kênh, điều CẤM nói, từ cấm
  CALENDAR.md           strategist: lịch 12 tuần × kênh × định dạng × chủ đề; PM cập nhật tuần
  CHANNELS.md           mkt-setup/strategist: kênh, id tài khoản (KHÔNG token), giới hạn đăng/ngày, giờ đăng, quy tắc riêng; mục `## Khung giờ trên tài khoản chung` chỉ strategist ghi (mkt-setup tạo/khởi tạo, publisher chỉ đọc)
  POSTS.md              bảng tổng 1 dòng/bài (publisher cập nhật trạng thái)
  posts/P-001-<slug>.md writer: nội dung + hook + CTA + UTM + nhật ký review (+ mục `## Loc` của localizer)
  videos/V-001-<slug>/  creative/video/localizer: brief.md, script.md, loc.md, reel.json, rec/, out*.mp4, contact.png, render.json… (mục videos/ dưới)
  videos/F-007-<slug>/  tập phim (chế độ series): director dựng, showrunner viết SCRIPT.md — file và định dạng ở SERIES.md (mục thư mục tập); tóm tắt ở mục `videos/F-xxx-<slug>/` dưới
  videos/L-001-<slug>/  phim đinh lemo-opuscar cho blog/landing/store (video): kèm `STYLE` (trước 0.5.0 dùng `F-xxx`, nay đổi để không trùng tập phim)
  videos/STYLE.md       creative/video: bảng khuôn V1–V10 đã dùng (xoay khuôn — chỉ make-reel, không ghi tập phim)
  series/               sổ phim (chế độ series): SERIES.json, BIBLE.md, SEASON-<s>.md, weeks/WK-<nn>.md, characters/<id>.md, CONTINUITY.md, FACTS.tsv, COST.md, library/, casting/, voice-cast/, archive/ — ai ghi gì và định dạng: SERIES.md (CONTINUITY/FACTS/INDEX/COST chỉ `series.py merge` ghi)
  swipe/                creative: SWIPE.md (kho mẫu video đang thắng SW-xxx) + frames/SW-xxx.jpg
  creative/             creative: HOOKS.md (kho hook), COMMENTS.md (engager gom bình luận hay → V3)
  koc/                  koc: PIPELINE.md, CODES.md, BRIEF.md, TEMPLATES.md, msgs/K-xxx.md
  footage/              INBOX/ (anh/nhân viên thả clip thật, gitignore) + LOG.md (clip → đã dùng ở V-xxx)
  assets/               designer: ảnh bài, thumbnail, ảnh store, logo, BRAND.md; assets/SOURCES.md ghi nguồn + giấy phép
  assets/music/         creative: <mood>-<nn>.mp3 (gitignore) + LIBRARY.md
  assets/fonts/         fetch-assets.sh: font OFL + LICENSES.md
  assets/broll/         broll.py: <provider>-<id>.mp4 (gitignore; nguồn ghi assets/SOURCES.md)
  aso/                  aso: KEYWORDS.md, listing-ios.md, listing-android.md, RANK_LOG.md
  community/            community: TARGETS.md (nhóm/diễn đàn), QUEUE.md (bài chờ người thật đăng)
  reviews/P-001.md      reviewer: điểm 5 trục + AI_LOOK + APPROVE/REQUEST_CHANGES (REVIEW.md); tập phim `reviews/F-007.md` (5 trục tập phim + HARD P1–P8), dàn tuần `reviews/WK-02.md` (REVIEW.md mục Tập phim, Dàn tuần)
  research/<tuần>.md    researcher: đối thủ, từ khoá, câu hỏi người dùng đang hỏi, chính sách (trend định dạng/âm thanh → swipe/)
  METRICS.md            analyst: số theo tuần theo kênh (bảng) + `## Phim theo tập` (chế độ series); WEEKLY_REPORT.md: báo cáo tuần gần nhất (+ `## Phim`)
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

- Bài chữ: `P-001` …; video: `V-001` …; ảnh/asset: `A-001`; bài cộng đồng (người thật đăng): `C-001`. Cấp ID = số lớn nhất trong `POSTS.md` + 1 (grep trước khi cấp). Mẫu swipe: `SW-001` (số lớn nhất trong `swipe/SWIPE.md` + 1); KOC: `K-001` (số lớn nhất trong `koc/PIPELINE.md` + 1). Không dùng lại ID.
- Chế độ series: tập phim `F-001` … = **số tập tích luỹ của series** (3 chữ số, tăng liên tục qua các mùa, không cấp theo POSTS — `series.py new --n <n>` tạo); dàn tuần `WK-01` … (WK-01 = tập 1–7, WK-02 = 8–14, đánh số liên tục qua các mùa); phim đinh lemo-opuscar `L-001` … (số lớn nhất trong `videos/L-*` + 1). Mỗi app một series.
- Trạng thái bài (cột `status` trong POSTS.md): `idea` → `draft` → `review` → `approved` → `scheduled` → `published` → `measured`; nhánh phụ: `changes` (reviewer trả), `rejected` (người dùng từ chối hoặc trượt 2 vòng review, ghi lý do), `failed` (đăng lỗi), `held` (chờ người: giá, đối thủ, tiền).
- Bài dừng theo lệnh của anh/người dùng (vd dừng video kiểu cũ chưa đăng): ô Status ghi `rejected — dừng <YYYY-MM-DD> theo lệnh anh` (từ khoá trước, ghi chú sau ` — `), thêm một dòng Nhật ký trong file bài; bài đã `scheduled` thì publisher huỷ lịch trước. Publisher **không bao giờ đăng** bài `rejected`.
- Tập phim đi cùng chuỗi trạng thái: dàn `WK-nn` được duyệt → điều phối thêm dòng POSTS `draft` cho từng tập; director xong → `review`; reviewer APPROVE → `approved`; publisher lên lịch → `scheduled` → `published`. Dàn tuần có trạng thái riêng ở dòng `STATUS: draft | review | approved | changes` của `weeks/WK-nn.md` (không vào POSTS). `/mkt reject F-xxx` → `rejected`, làm lại **cùng F-ID** rồi quay về `review` (ngoại lệ duy nhất của luật "không dùng lại ID").
- Chế độ duyệt (`REVIEW_MODE` trong STATE): `review-all` = approved vẫn chờ người gõ `/mkt approve`; `auto` = reviewer APPROVE là publisher đăng, trừ bài có cờ `needs_human: yes` (chạm giá/khuyến mãi, so sánh đối thủ bằng tên, chi tiền, nội dung y tế/tài chính/pháp lý).

## `POSTS.md`

```
| ID | Kênh | Định dạng | Chủ đề | Giai đoạn | Tuần | Status | Đăng lúc | Link | UTM | needs_human |
|---|---|---|---|---|---|---|---|---|---|---|
| P-001 | fb-page | bài ảnh | nỗi đau #1 | pre | C1 | published | 2026-12-02 19:00 | https://… | utm_campaign=c1_pain1 | no |
| V-012 | tiktok | video V2 | trễ ca 1 phút | pre | C2 | approved | | | utm_campaign=c2_late | no |
```

Video: cột `Định dạng` ghi `video <khuôn>` (vd `video V2`) để analyst đo theo khuôn × hook.

**Tập phim: một dòng mỗi tập** (khác bài thường một dòng mỗi kênh — để đếm đệm và cổng duyệt theo tập):
```
| F-007 | phim | phim S1E7 | Đổi ca | live | WK-01 | approved | 2026-12-13 20:00 | tiktok:<url> · youtube:<url> · instagram:<url> · facebook:failed | utm_campaign=phim | no |
```
- `Kênh` = `phim`; `Định dạng` = `phim S<s>E<e>` (mùa, tập trong mùa); `Chủ đề` = tên tập; `Tuần` = `WK-nn` của dàn.
- `Đăng lúc` = `SERIES_SLOT` của ngày lên sóng (giờ địa phương `NƯỚC`); thời điểm thật nằm ở đây, `episode.json.air` chỉ là dự kiến.
- `Link` = `<kênh>:<url>` từng kênh video đã đăng, cách nhau ` · `; kênh lỗi ghi `<kênh>:failed` (publisher thử lại đúng kênh đó, không đăng lại kênh đã lên). Status `published` khi mọi kênh đã có URL hoặc `failed` và ≥1 kênh đã lên (mọi kênh `failed` → `failed`). App chưa có kênh video `đã nối`: Status giữ `approved`, Link trống, publisher báo `chờ kênh`.
- `needs_human` = `no` | `yes — duyệt phim` (tuần phim 1–2, điều phối đặt) | `yes — chờ người bản xứ` (điều phối đặt ở cổng tập, Status vẫn `approved`) | `yes (<lý do>)`. `/mkt approve F-xxx` đổi thành `no`.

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

## Loc
(localizer ghi, cùng định dạng `loc.md` của video: `VERDICT: NATURAL | REWRITTEN` + bảng cũ → mới → lý do)

## Nhật ký
- 2026-12-01 writer: nháp v1
- 2026-12-01 reviewer: 84/100 APPROVE — reviews/P-001.md
```

## `videos/V-xxx-<slug>/`

Luồng: `creative` brief.md → `video` script.md + reel.json (`make-reel.py --dry-run`) → `localizer` loc.md (bắt buộc trước render) → `video` `make-reel.py --hook-variants` → reviewer → publisher. Video báo `NEED_BRIEF` khi thiếu brief, `NEED_LOC` khi chưa có loc.md.

| File | Ai ghi | Nội dung |
|---|---|---|
| `brief.md` | creative | mẫu dưới; bắt buộc có `SW-xxx` (REVIEW.md A6) |
| `script.md` | video | khuôn, lời đọc + chữ từng cảnh, nguồn hình từng cú, CTA, nhật ký sửa; dòng `EDGE_OK: <ngày> — <lý do>` (chấp nhận giọng edge — A2): điều phối quyết, video ghi theo lời dặn của điều phối, không tự ghi |
| `loc.md` | localizer | mẫu dưới (A7) |
| `reel.json` | video (localizer sửa `say`/`text`/`hooks`) | đầu vào `mkt/bin/video/make-reel.py` (định dạng trong script: lang, size, voice, voices, music, captions, max_shot, scenes, hooks). Giọng theo cảnh: map `voices` của reel (`{"<vai>": {"gemini": …, "chirp": …, "fpt": …, "elevenlabs": …, "edge": …, "style": …, "rate": …}}` — engine chung cả reel) + cảnh có lời `"voice": {"role": "<vai>", "voice": …, "style": …, "rate": …}` (khoá tuỳ chọn; chuỗi `"<vai>"` = `{"role": "<vai>"}`) — cú pháp đủ ở FORMATS.md mục Series & nhân vật; cảnh footage người nói `"keep_audio": true` (giữ âm gốc, `say` chỉ làm phụ đề). Chữ cảnh: `"text_style": "title"` (mặc định, tiêu đề nhỏ trên) `| "big"` (to ~1,6× phụ đề, giữa khung), `"text_pos": "top|center|bottom"`, `"text_size": <px>`; `captions.hook_style: "big"` áp cho cảnh 1 + biến thể hook. `hooks[i]` = `{"text", "say", "src", "in", "out", "fit", "zoom", "text_pos", "text_size", "text_style"}` (ngoài text/say đều tuỳ chọn; có `src` → biến thể có hình cảnh 1 riêng). `render.json` ghi `scenes[].text_style`, `hook_frame0_big`, `variants[].src` |
| `rec/` | video | quay màn hình app thật (`screenrec.sh`), gitignore |
| `out.mp4`, `out-h2.mp4`, `out-h3.mp4` | make-reel.py | bản chính + biến thể hook 2, 3 (chỉ thay cảnh 1) |
| `out.srt`, `out.txt` | make-reel.py | phụ đề, lời đọc |
| `contact.png` | make-reel.py | 1 khung/giây, lưới 6 cột — reviewer xem |
| `render.json` | make-reel.py | `duration`, `scenes[]` (`src_type` video/image/card, `dur`, `shots`), `max_shot_len`, `static_ratio`, `card_ratio`, `tts` (`engine`, `voices` = giọng thực dùng, `roles` = `{vai: giọng}`, `fallback`), `music.file`, `captions_mode`, `flags` ⊂ {`edge_tts_fallback`, `no_music`, `static_ratio>0.3`, `card_ratio>0.25`, `shot>2.5s`, `no_real_footage`, `over_45s`} — video tự kiểm trước khi giao reviewer |
| `cover.png` | video/designer | frame có chữ hook to, không badge |
| `caption.md` | video (localizer soát) | caption riêng từng kênh: tiktok/reels/shorts (title ≤100)/fb khác nhau; dòng 1 = tên series + số tập khi đăng tài khoản chung; cờ AI theo CHANNELS.md |
| `hooks.md` | video | 3 hook (chữ + lời + hình frame 0), hook nào ở file nào (`out` / `out-h2` / `out-h3`) |

Lệnh (chạy từ gốc dự án): `python3 mkt/bin/video/make-reel.py mkt/videos/V-xxx-<slug>/reel.json mkt/videos/V-xxx-<slug>/out.mp4 [--dry-run|--hook-variants]`. Clip cũ dựng bằng `make-short.py` còn `scenes.json` — chỉ để dựng lại, clip mới không dùng. Phim đinh lemo-opuscar ở `videos/L-xxx-<slug>/` kèm `STYLE` (không cho TikTok/Reels/Shorts/kênh video chính — FORMATS.md). Khi `SERIES: on`, make-reel `V-xxx` chỉ dựng cho store, landing, website và quay màn hình app — không đăng kênh video MXH (CHANNELS.md).

`brief.md` (creative — mẫu duy nhất, agent khác dẫn về đây):
```
# V-012 · brief
App: <tên> · Ngôn ngữ: vi · Giai đoạn: pre · Nhóm: giải trí (không nhắc app) | về app | hội thoại
Khuôn: V2 POV trên cảnh thật · Series: Chuyện làm ca #7 | —
SW: SW-031 (giữ: nhịp cắt 1s + chữ POV · đổi: bối cảnh quán, lời) · SW-027 (nhịp cắt)
Khái niệm: <1 câu — chuyện gì xảy ra, với ai>
Ai sẽ gửi cho ai, vì sao: <vd "nhân viên ca gửi cho đồng nghiệp — ai cũng từng bị ghi trễ oan">  (không trả lời được → đổi khái niệm)
## Hook (3 biến thể, khác loại thật)
| # | loại | chữ frame 0 (≤8 từ) | lời (≤1,5s) | hình frame 0 (đang chuyển động) |
| h1 | tình huống | … | … | … |
| h2 | câu hỏi | … | … | … |
| h3 | con số / phản đề | … | … | … |
## Shot list (mỗi cú ≤2s · tổng 20–40s · ≥1 cú nguồn video)
| # | nguồn | nội dung | vai (cú có lời) | lời | chữ trên hình | giây |
| 1 | footage:mkt/footage/INBOX/quan-01.mp4@1.2-3.0 | … | chị chủ | (hook) | (hook) | 1.8 |
| 2 | broll:barista coffee shop morning | … | kể | … | — | 1.5 |
| 3 | screenrec: mở app → bấm "Vào ca" → hiện "Đúng giờ" | khoảnh khắc ăn tiền | bạn part-time | … | … | 2.0 |
| 4 | screen:qa/evidence/screens/mobile/salary.png | … | — | — | … | 1.6 |
| 5 | card | … | — | — | … | 1.2 |
Nguồn hợp lệ: screenrec | broll:<từ khoá> | footage:<file>[@in-out] | screen:<ảnh> | card
Tỉ lệ dự kiến: video <x>% · ảnh <y>% (≤30) · card <z>% (≤25)
## Âm thanh
Nhạc: mkt/assets/music/chill-03.mp3 (chill, ~95 bpm)  | chưa có: mood <…> → NEED_MUSIC
Giọng: engine auto · người kể = dòng `GIỌNG:` của STATE · vai nhân vật: chị chủ, bạn part-time (giọng từng vai theo `## Series` trong STRATEGY) · style "<chỉ dẫn diễn xuất>"  (V8: giữ âm gốc)
## CTA
<một CTA đúng giai đoạn | không — vòng lặp> · vị trí: lời cuối | chữ cuối | caption
## Ghi chú cho video
Cần quay: <thao tác app> · b-roll: <từ khoá tiếng Anh> · tính năng nhắc tới (phải merged): … · không badge/nhãn trên hình
```
Cột "vai": mỗi cú có lời ghi một vai (`kể` = người kể, giọng `GIỌNG:`; hoặc tên nhân vật series) — video chép thành `"voice": {"role": "<vai>"}` trong `reel.json`.

`loc.md` (localizer):
```
ID: V-012 · Ngôn ngữ: vi · VERDICT: NATURAL | REWRITTEN
| Chỗ (cảnh/hook/caption) | Cũ | Mới | Lý do |
Phát âm: <số/ký hiệu/tên riêng đã viết lại cách đọc trong `say`>
```

`videos/STYLE.md` (một dòng mỗi video, xoay khuôn — FORMATS.md):
```
| ID | khuôn | SW tham chiếu | nhạc | engine giọng | ngày |
| V-012 | V2 | SW-014 | upbeat-03 | gemini | 2026-12-06 |
```

## `videos/F-xxx-<slug>/` — tập phim (chế độ series)

Nguồn chuẩn định dạng: **SERIES.md** (mục thư mục tập). Tóm tắt để agent khác biết file nào ở đâu:

| File | Ai ghi | Nội dung |
|---|---|---|
| `episode.json` | `series.py new` / `scaffold` | id, n, mùa, tập, tên, tập kế, WK, `air` dự kiến, bản chụp `SERIES.json` |
| `SCRIPT.md` | showrunner (localizer sửa lời/chữ) | đầu tập, bảng khung, lời thoại, caption gợi ý |
| `loc.md` | localizer | `VERDICT` L1 (SCRIPT, trước lồng tiếng) + mục `## Caption` `VERDICT` L2 (sau dựng) — thiếu một là P5 |
| `voice/lines.tsv`, `tools/`, `film.js`, `kit.js`, `mix.py`, `build.sh` | director (khung từ `series.py scaffold`) | engine dựng (SERIES.md) |
| `episode.mp4`, `poster.jpg`, `contact.jpg`, `subtitles.srt`, `render.json` | `build.sh` | sản phẩm giao, tên cố định (tập cũ F-001…F-006 giữ tên theo slug — publisher lấy file `.mp4` duy nhất ở gốc thư mục) |
| `caption.md` | director (localizer L2) | `Tiêu đề: <tên phim> #<n>: <hook>`, mục từng kênh, `## Bình luận đầu` (tên app + link, nơi duy nhất có tên app), `## Cờ` `AI: yes` |
| `SERIES-NOTES.md` | director | đề nghị gộp vào sổ phim (`MERGED: no`), điều phối chạy `series.py merge` khi reviewer APPROVE |
| `METRICS.md` | director | chỉ số sản xuất: phút máy, vòng build, TTS câu, ảnh mới, chi ₫, `Claude %` (mặc định `n/a`) |

Luồng: showrunner SCRIPT → localizer L1 → reviewer (dàn tuần) → cổng dàn → director dựng → localizer L2 → reviewer (REVIEW.md mục Tập phim) → `series.py merge` → cổng tập → publisher. Tín hiệu thiếu điều kiện: `NEED_CASTING`, `NEED_LOC`, `TTS_QUOTA`, `BUDGET_OVER` (mục Tín hiệu dưới).

## `swipe/` và `creative/` (creative ghi)

`swipe/SWIPE.md` — ≥20 video top 30 ngày mỗi tuần; khung hook chụp vào `swipe/frames/SW-xxx.jpg`. Không tải lại, không đăng lại video người khác.
```
| SW | nền tảng | link | tài khoản (follower) | view | ngày | hook 3s đầu (nguyên văn chữ + lời) | khuôn (V1–V10) | âm thanh/nhạc | vì sao thắng (1 câu) | remix cho app (1 câu) |
```

`creative/HOOKS.md` — kho hook theo mẫu (ID `H-xxx` tiếp số lớn nhất trong file):
```
| H-xxx | công thức (chỗ trống {…}) | ví dụ nguyên văn | loại: tình huống | câu hỏi | con số | phản đề | ngôn ngữ | nguồn (SW-xxx) | đã dùng (V-xxx) | hook rate 3s · view | trạng thái: mới | đang thử | thắng | thua |
```

`creative/COMMENTS.md` — engager gom bình luận hay/câu hỏi lặp (nguồn cho V3); câu lặp thì tăng `số lần`, không thêm dòng; creative dùng xong ghi V-xxx vào cột cuối:
```
| ngày | kênh | link bình luận | @người (công khai) | nguyên văn (≤30 từ) | loại: câu hỏi | than phiền | hài | tranh luận | hay | số lần | gợi ý V3 (1 dòng) | dùng ở (V-xxx) |
```

## `koc/` (koc ghi)

`koc/PIPELINE.md`:
```
| K | nền tảng | @handle + link | follower | view TB | ngách | điểm | trạng thái | lần liên hệ | ngày | mã Pro | link video | view 48h | view 7d | quyền dùng lại | ghi chú |
```
Trạng thái: `found` → `contacted` → `replied` → `agreed` → `code_sent` → `posted` → `measured`; nhánh: `declined` (không bao giờ liên hệ lại), `no_reply` (sau 1 lần nhắc), `wants_fee` (ghi mức giá ở ghi chú), `skip`.

- `koc/CODES.md` (người thật/ops thêm mã, koc không tự tạo mã):
  ```
  | mã/cách cấp | nền tảng (ios | android | web) | thời hạn | trạng thái: free | sent:K-xxx | ngày gửi |
  ```
  Mã Pro = App Store offer/promo code, Play promo code, cờ Pro backend; hết mã → koc báo `NEED_CODES: n`.
- `koc/BRIEF.md`: app 1 câu, 3 điểm thật (chỉ tính năng `merged`), điều không được nói (từ STRATEGY), nhãn quảng cáo bắt buộc (CHANNELS.md), 3 khái niệm gợi ý (không ép kịch bản), hashtag, cách nhận mã.
- `koc/TEMPLATES.md`: mẫu tin theo ngôn ngữ, chỗ trống bắt buộc cho câu riêng nhắc **một video cụ thể** của KOC; dòng đầu `LOC: <ngày> NATURAL|REWRITTEN` **chỉ localizer ghi** (koc không tự ghi/sửa dòng này). Koc chỉ nhắn khi dòng đầu khớp `LOC: <ngày> NATURAL|REWRITTEN` + có `koc/BRIEF.md` + ≥1 mã `free` trong CODES.md + `KOC: on` + Chrome đã nối (không có Chrome → chỉ soạn tin vào `community/QUEUE.md` cho người thật gửi).
- `koc/msgs/K-xxx.md`: nhật ký hội thoại, chỉ nội dung cần (ngày, ai nói, tóm tắt/nguyên văn điều đã thoả thuận); không lưu thông tin riêng ngoài thông tin công khai.

## `footage/` và `assets/music/`

- `footage/INBOX/`: anh/nhân viên thả clip thật 20–40s (founder, nhân viên, quán/lớp thật) kèm tên người quay + người trong hình đã đồng ý (ghi vào `footage/LOG.md` hoặc tên file, vd `quan-01_quay-Lan_dongy-chiHoa.mp4`). Video agent dùng xong không xoá file.
- `footage/LOG.md`:
  ```
  | file | ngày nhận | ai quay | nội dung (1 dòng) | người trong hình đồng ý | đã dùng ở (V-xxx) |
  ```
  Video agent ghi đúng các cột này (clip chưa có dòng → thêm dòng từ tên file/lời người thả; đã có → thêm `V-xxx (in–out)` vào cột cuối). Cột "người trong hình đồng ý" không rõ → **không dùng clip đó**.
- `assets/music/LIBRARY.md` — ≥15 bài, file `<mood>-<nn>.mp3`, mood ∈ `upbeat | chill | drama | funny | emotional`:
  ```
  | file | mood | bpm ước | độ dài | link | giấy phép | ngày |
  ```
- `assets/SOURCES.md` (ảnh, b-roll, nhạc, font): `| <file> | <provider> | <url trang> | <tác giả> | <giấy phép> | <ngày> |` — `broll.py` tự thêm dòng.
- `assets/BRAND.md` (designer): nhận diện kênh + mục `## Phụ đề video` (font, màu chữ, màu highlight, viền) cho khối `captions` của `reel.json`.

## `.gitignore` (mkt-setup ghi; thiếu dòng nào thì thêm)

```
.env
mkt/bin/
mkt/evidence/
mkt/videos/**/*.mp4
mkt/videos/**/*.mp3
mkt/videos/**/rec/
mkt/assets/broll/
mkt/assets/music/*.mp3
mkt/footage/INBOX/
mkt/.agents/
mkt/.pm-sessions
mkt/.mkt-continues
mkt/videos/F-*/out/
mkt/videos/F-*/img/
mkt/videos/F-*/stills/
mkt/videos/F-*/fonts/
mkt/videos/F-*/voice/takes/
mkt/series/.lock
```

Kho hình phim `mkt/series/library/raw|cut|refs` **giữ trong git** (tài sản đã trả tiền) — không thêm dòng ignore cho thư mục này. Chỉ ignore phần dựng lại được của tập (các dòng `F-*` trên).

## `STATE.md` (mẫu — văn phòng/PM đọc; dòng đơn `Khóa: giá trị` ở đầu, mục nhiều dòng là `## Tên mục` + `- …`, mục rỗng ghi `(trống)`)

```
STATUS: RUNNING | WAITING | NEED_HUMAN | PAUSED | DONE
MODE: loop | tick
GIAI ĐOẠN: t0 | pre | launch | live
THỊ TRƯỜNG: vn | global | both
NƯỚC: vn          (mã ISO 2 chữ của nước chính: vn, us, kr, in…; ngôn ngữ và giờ đăng theo CHANNELS.md)
NGÔN NGỮ: vi      (vi, en, ko, ja, hi…; mọi bài kênh chính viết bằng ngôn ngữ này)
GIỌNG: gemini/<voice> · style "<chỉ dẫn diễn xuất>" | mặc định <engine>/<voice> · style "<…>"   (nguồn duy nhất của giọng thương hiệu/người kể — ưu tiên hơn STRATEGY `## Giọng đọc` (chỉ là đề xuất ban đầu); `mặc định` = chưa chọn, tạm dùng giọng này tới khi anh chọn sau voice-test)
KOC: on | off      (`off` luôn chặn nhắn, kể cả dưới công ty; `on` mà không có Chrome đã nối → koc chỉ soạn tin vào `community/QUEUE.md`)
REVIEW_MODE: review-all | auto
TUẦN: 3            (tuần thứ n của lịch)
CHUYẾN: C3
APP: <tên> · <package/bundle> · <store URL nếu có>
QA_DIR: qa/ | none
BRIEF: <đường dẫn MARKETING_BRIEF.md của izi-scout> | none
IDEA: IDEA-007      (chỉ khi có BRIEF)
T0_IDEAS: IDEA-007, IDEA-011   (chỉ giai đoạn t0)
NGÀY RA MẮT: 2026-12-12 (dự kiến)
SERIES: off | init | on            (on = video chính là tập phim; init = đã series init, chờ showrunner bootstrap/adopt)
SERIES_SLOT: 20:00                 (giờ địa phương NƯỚC; mọi kênh video cùng lúc)
SERIES_WEEK: WK-01                 (dàn đang lên sóng)
SERIES_HUMAN_UNTIL: WK-02          (dàn + tập thuộc WK ≤ giá trị này do anh duyệt; none = không; mùa mới luôn anh)
SERIES_STATUS: #7 13/12 20:00 · đệm 2 · kịch bản trước 8 · chờ anh: WK-02, F-007 · ảnh 12/2026 ₫42.000/₫300.000
IMG_BUDGET_MONTH: 300000           (₫/tháng, chỉ ảnh Gemini của phim; dưới trần tự chi, vượt → QUYẾT (G5))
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

Sáu khoá `SERIES`, `SERIES_SLOT`, `SERIES_WEEK`, `SERIES_HUMAN_UNTIL`, `SERIES_STATUS`, `IMG_BUDGET_MONTH` do `/mkt-setup series init` thêm, sau đó chỉ điều phối ghi; app chưa init không có các dòng này = `SERIES: off`. Tuần phim 1–2, `## Hàng đợi duyệt` có dòng kiểu `- WK-02 (reviews/WK-02.md 84) · F-007 duyệt phim (mkt/videos/F-007-doi-ca/episode.mp4)`.

Tín hiệu sub agent báo điều phối (một dòng trong báo cáo, điều phối đọc đúng tên): `NEED_BRIEF` (video thiếu `brief.md`), `NEED_LOC` (chưa có `loc.md`/mục `## Loc`), `NEED_MUSIC: <mood>` (video/creative: LIBRARY thiếu bài hợp mood → điều phối giao creative bổ sung nhạc; vẫn không được → `Việc người thật` thả ≥5 bài nhạc có giấy phép vào `mkt/assets/music/` + ghi `LIBRARY.md`), `BUFFER` (đệm video `approved` chưa đăng của app, <2 → mở sản xuất), `KOC_LEADS` (KOC mới tìm được), `SPLIT` (app đủ điều kiện tách tài khoản — CHANNELS.md), `NEED_CODES` (hết mã Pro), `WANTS_FEE` (KOC đòi phí → gom `QUYẾT (G5)`).

Tín hiệu chế độ series (SERIES.md; đúng chính tả dưới đây):

| Tín hiệu | Ai báo | Nghĩa → điều phối làm gì |
|---|---|---|
| `NEED_CASTING: <id>` | director, `series.py check` | SCRIPT có nhân vật chưa có hồ sơ → giao showrunner `cast <id>`; director không dựng tập đó |
| `CASTING: <id> xong \| chờ (<lý do>) \| none` | showrunner | casting xong thì mở lại tập đang chờ |
| `NEED_LOC: F-xxx L1` · `NEED_LOC: F-xxx caption` | director | thiếu VERDICT L1 → `localizer` L1 tập đó rồi giao lại director · dựng xong → `localizer` L2 → reviewer |
| `TTS_QUOTA: <model> <còn>/<limit> mở lại <HH:MM>` | director | hết hạn mức Gemini TTS của khoá → không giao tập khác trên cùng khoá tới tick sau giờ mở lại |
| `BUDGET_OVER: tháng <m> ₫<đã + chờ + dự kiến> > ₫<trần>` | director, showrunner (`series.py cost check` / `batch.py submit` exit 5 in đúng dòng này) | ảnh tháng vượt `IMG_BUDGET_MONTH` → QUYẾT (G5) nâng trần · dự phòng dựng bằng kho, 0 hình mới |
| `FALLBACK_LINES: F-xxx <id…>` | director | câu đọc bằng model phụ (chỉ tập đệm) → giao director đọc lại bằng model chính trước cửa sổ 24 h (còn trong 24 h = P6) |
| `WK_READY: WK-nn` | showrunner | dàn tuần viết xong → localizer L1 → reviewer opus → cổng dàn |
| `SEASON_NEW: S<s>` | showrunner | có mùa mới → luôn chờ anh duyệt |
| `SCRIPTS: <n>` | showrunner | số tập đã có kịch bản mà chưa lên sóng sau lượt (`scripted_ahead`) |
| `SLOT_SHIFT: F-xxx → <ngày>` | publisher | slot trống vì tập chưa duyệt → các tập sau dời +1 ngày |
| `SLOT: <HH:MM>` | analyst (sau tuần 1), strategist (app mới trên tài khoản chung) | đề xuất `SERIES_SLOT` → điều phối ghi STATE (dưới công ty: QUYẾT) |
| `SERIES_DECISION: …` | analyst | mốc quyết định tuần (giữ · đổi mở đầu + rút ~35 s · tập phụ `<char_id>` · chuẩn bị SEASON-2) → ghi `Quyết định tuần trước` |
| `chờ kênh` | publisher | app chưa có kênh video `đã nối`: tập để `approved`, đệm tối đa 3 |

`BUFFER` khi `SERIES: on` đếm **theo tập** (`approved`/`scheduled` chưa `published`), <2 → giao director (không mở luồng make-reel).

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
- Ảnh/video: chỉ quay màn hình/ảnh chụp app của mình, ảnh designer tự làm, footage trong `footage/INBOX/` (người trong hình đồng ý, ghi `footage/LOG.md`), hoặc Unsplash/Pexels/Pixabay có ghi nguồn trong `assets/SOURCES.md`. Không lấy ảnh/clip người thật khác, ảnh thương hiệu khác, ảnh từ Google Images, video của người khác (SWIPE chỉ ghi link + 1 khung tham chiếu).
- Nhạc: chỉ thư viện có giấy phép thương mại (Pixabay Music, YouTube Audio Library, Free Music Archive CC-BY, Incompetech CC-BY — CC-BY phải ghi công) ghi trong `assets/music/LIBRARY.md` + `SOURCES.md`, hoặc âm thanh Commercial Music Library của nền tảng chọn lúc đăng. Không nhúng nhạc trend có bản quyền.
- Nội dung do AI tạo: theo CHANNELS.md mục "Công bố AI, quảng cáo & nhạc" — mọi giọng TTS (`render.json` `tts.engine`, kể cả fpt/edge) → TikTok `is_ai_generated: yes`, YouTube `contains_synthetic_media: true`; chỉ giọng người thật + hình thật → `no`. Không badge trên hình.
- Lưu trữ cuối tuần: `reviews/`, `research/<tuần>`, `WEEKLY_REPORT.md` bản tuần → `runs/<ngày>-tuan<n>/`; `posts/`, `videos/`, `swipe/`, `creative/`, `koc/`, `footage/LOG.md`, `POSTS.md`, `METRICS.md` giữ nguyên (lịch sử để analyst so sánh).
