# REVIEW — thang chấm 100 điểm của reviewer (ngưỡng đăng ≥ 80, không trục nào < 50% điểm của trục)

**Hai thang, chọn theo loại bài:**
- **Tập phim** (`F-xxx`, chế độ `SERIES: on`, `render.json` có `"kind": "episode"`) → thang riêng ở mục **Tập phim** cuối file (5 trục Hook 2 s · Hài/cảm xúc · Cliffhanger · Nhất quán · Đúng luật, trượt cứng P1–P8). Dàn tuần `WK-nn` → mục **Dàn tuần**. A1–A10, S1–S5 **không** áp cho tập phim.
- **Make-reel (`V-xxx`) và bài chữ (`P-xxx`)** → thang 5 trục + trượt cứng A1–A10 + soát hình S1–S5 ngay dưới đây (giữ nguyên).

Hỏi đầu tiên: **người xem có dừng lướt và có nhìn ra AI không?** Bài đúng luật mà nhạt vẫn trượt.

| Trục | Điểm | Sàn (50%) | Kiểm thế nào |
|---|---|---|---|
| **Dừng lướt** | 30 | 15 | Video: frame 0 có hook (chữ ≤8 từ, hình gây tò mò/đồng cảm, đang chuyển động); lời ≤1,5s đầu nêu tình huống của người xem; cắt ≤2s (`render.json` `max_shot_len`); có chuyển động/thao tác thật; mang lại giải trí **hoặc** giá trị đáng lưu; `brief.md` trả lời được "Ai sẽ gửi cho ai, vì sao"; soát hình S1–S5 (mục dưới — trừ điểm, không trượt cứng). Bài chữ: dòng 1 dừng được, giọng một người chứ không giọng brand, mở ra reply. |
| **Không nhìn ra AI** | 20 | 10 | Không dính A1–A10; giọng engine ≠ edge (hoặc có dòng `EDGE_OK:` video ghi theo lời dặn của điều phối — A2); có nhạc; ảnh tĩnh ≤30% thời lượng; `loc.md` (bài chữ và caption: mục `## Loc` — **mọi** bài chữ, kể cả tiếng Việt) có `VERDICT: NATURAL` hoặc `REWRITTEN`. Bài chữ: không cụm "văn AI", không ảnh có badge. |
| **Đúng sản phẩm** | 15 | 8 | Mọi tính năng nêu đã `merged` trong `qa/FEATURES.md` (hoặc giai đoạn `pre` ghi rõ "sắp có"); số liệu có nguồn trong mục "Nguồn / dữ kiện đã kiểm"; không hứa thời điểm chưa chốt; tên app, giá, nền tảng đúng STATE. Không tìm được nguồn → trừ 5/điểm thiếu. |
| **Đúng luật** | 20 | 10 | **Đúng kênh, đúng ngôn ngữ**: viết bằng `NGÔN NGỮ` của kênh (cột Tài khoản/Kênh trong `mkt/CHANNELS.md`, `NƯỚC`/`NGÔN NGỮ` trong STATE), dành cho người nước đó — sai = REQUEST_CHANGES ngay; CHANNELS.md "Điều cấm nói" + từ cấm STRATEGY.md; giới hạn ký tự/định dạng kênh; ảnh/nhạc/b-roll/footage có dòng trong `assets/SOURCES.md` / `assets/music/LIBRARY.md` / `footage/LOG.md`; cờ AI đúng CHANNELS.md mục Công bố AI; nhãn quảng cáo khi là nội dung KOC; `needs_human` đúng khi chạm giá/đối thủ/tiền/y tế. |
| **Hiệu quả** | 15 | 8 | Một CTA đúng giai đoạn; link + UTM đúng mẫu `utm_source=<kênh>&utm_medium=organic&utm_campaign=<chuyến>_<chủ đề>&utm_content=<ID>`; caption từng kênh khác nhau (dòng 1 = tên series khi đăng tài khoản chung); cover có chữ; ≤45s (Shorts ≤60s; cờ `over_45s` → trừ 5); có ≥2 biến thể hook (`out-h2.mp4`, `out-h3.mp4`); không trùng hook 30 ngày; khuôn đúng luật xoay (≤2 liên tiếp, ≤40%/tuần). |

Điểm tổng ≥80 **và** mọi trục ≥ sàn **và** không trượt cứng → APPROVE.

## Trượt cứng — REQUEST_CHANGES bất kể điểm

- Vi phạm luật: sai ngôn ngữ/nước của kênh, "Điều cấm nói", từ cấm STRATEGY, nguồn ảnh/nhạc không hợp lệ, thiếu nhãn quảng cáo KOC.
- Dấu hiệu "nhìn ra AI" A1–A10 (ghi vào dòng `AI_LOOK:`). Video đo trên `render.json` (do `make-reel.py` sinh), `contact.png`, frame 0, `brief.md`, `loc.md`; bài chữ chỉ áp A1, A5, A7, A10.

| Mã | Trượt khi | Đo bằng |
|---|---|---|
| **A1** | Nhãn/badge "MOCKUP", "DỰNG LẠI", "ảnh minh hoạ", "demo", "sample", "개발 중 화면", "예시 상황이에요"… nằm trên khung hình (công bố đúng chỗ là caption/cờ nền tảng) | xem `contact.png` + frame 0; grep các chữ đó trong `text`/`hooks` của `reel.json` và trong `cover.png` |
| **A2** | Giọng edge-tts mà `script.md` không có dòng `EDGE_OK: <ngày> — <lý do>` (điều phối quyết, video ghi theo lời dặn của điều phối; video tự ghi khi không được dặn = vẫn A2) | `render.json` `flags` có `edge_tts_fallback` hoặc `tts.engine` = `edge` |
| **A3** | Quá nhiều ảnh tĩnh hoặc cú quá dài | `flags` có `static_ratio>0.3` hoặc `shot>2.5s` (`static_ratio` > 0.3, `max_shot_len` > 2.5) |
| **A4** | Không nhạc — trừ khuôn V8 (`brief.md` ghi khuôn V8, giữ âm gốc người thật) | `flags` có `no_music` (`music.file` = null) |
| **A5** | Giai đoạn `pre`: **nhắc app trong 3s đầu**; **hoặc** tuần đó >1/4 video (bài chữ: >1/4 bài) nhắc app. **"Nhắc app"** (định nghĩa duy nhất, playbook và agent dẫn về đây) = câu brand ("bọn mình/chúng tôi/tụi mình đang làm app…", "저희 앱", "we're building"), tên app hoặc logo trong lời hoặc chữ (chữ trên hình, caption, bài chữ), **hoặc** cảnh quay màn hình/ảnh app. Vì vậy V6 ở `pre` không được mở bằng màn app: 0–3s là tình huống, app xuất hiện sau 3s | `GIAI ĐOẠN` trong STATE; `out.srt` + `text` + `src` các cảnh có thời điểm bắt đầu <3s (`screenrec`/`screen:` hoặc `rec/` trong 3s đầu = nhắc app); đếm video/bài tuần trong `POSTS.md` theo định nghĩa trên |
| **A6** | Thiếu `brief.md`, hoặc brief không tham chiếu `SW-xxx` | `ls videos/V-xxx-*/brief.md`; grep `SW-[0-9]+` |
| **A7** | Localizer chưa soát — áp cho mọi video, **mọi bài chữ (cả tiếng Việt)** và caption | thiếu `loc.md` (bài chữ: thiếu mục `## Loc` cuối file bài; caption video nằm trong `loc.md` của video) hoặc không có dòng `VERDICT: NATURAL` / `VERDICT: REWRITTEN` |
| **A8** | Không có cảnh video thật nào (toàn card/ảnh) | `flags` có `no_real_footage` |
| **A9** | Card chữ quá nhiều | `flags` có `card_ratio>0.25` (`card_ratio` > 0.25) |
| **A10** | Còn cụm "văn AI" trong lời/chữ/caption/bài (trừ trích nguyên văn bình luận thật V3, lời người thật V8) | grep bảng "Cụm văn AI cấm" của FORMATS.md (đúng cột ngôn ngữ) trong `say`/`text`/`hooks` của `reel.json`, `script.md`, `caption.md`, `out.srt`; bài chữ: mục "Nội dung" |

`render.json` thiếu hoặc không do `make-reel.py` sinh (clip cũ dựng bằng `make-short.py`) → coi như A3 + A8, trả về video agent dựng lại bằng `make-reel.py`. Ngoại lệ: `render.json` có `"kind": "episode"` (do `tools/meta.py` của engine phim ghi) là tập phim → chấm theo mục Tập phim, không áp A1–A10.

## Soát hình S1–S5 (mềm — trừ điểm trục Dừng lướt, không trượt cứng)

Đo trên `contact.png` (từng khung, đối chiếu lời/chữ cùng giây trong `out.txt`/`reel.json`), frame 0, `cover.png`, `render.json` `scenes[].src`, `assets/SOURCES.md`, `videos/STYLE.md` + `render.json` của các video trước cùng app. Ghi dòng `HÌNH: none | S1 cảnh 3, S2 cảnh 5…` trong kết luận; mỗi lỗi kèm vị trí ở "Phải sửa" (dù tổng ≥80 vẫn nên sửa trước khi đăng nếu trừ ≥6).

| Mã | Lỗi | Trừ |
|---|---|---|
| **S1** | Cú b-roll không khớp **nghĩa** lời/chữ của cảnh đó (giờ ngày/đêm, nơi chốn, hành động) — chỉ gần từ khoá | −3/cú (tối đa −9) |
| **S2** | Trong hình có tiền nước ngoài (USD, xu Mỹ…) khi nói tiền VND/KRW; biển/chữ tiếng Anh hoặc chữ Latin khi bối cảnh VN/KR (trừ khi đúng bối cảnh); người/cảnh rõ phương Tây làm nhân vật VN/KR | −5/lỗi (tối đa −10) |
| **S3** | Frame 0 hoặc cover dùng lại clip đã ở frame 0 của video trước cùng app trong 30 ngày; một clip b-roll dùng >2 video/tuần | −4 |
| **S4** | Cover không theo kiểu cover series trong STRATEGY (chữ to, nhận diện series) — vd chỉ là frame 0 có mảnh phụ đề | −3 |
| **S5** | Ảnh/màn app đọc không được trên điện thoại (thu quá nhỏ) hoặc còn dữ liệu demo/QA chưa crop | −3/cảnh (tối đa −6) |

Ưu tiên nguồn hình khi sửa: footage thật `footage/INBOX` > quay màn hình app > b-roll châu Á đúng nước.

## Cách chấm một video

1. Đọc `brief.md` (khuôn, SW-xxx, hook, "ai gửi cho ai"), `loc.md`, `script.md`, `caption.md`, `render.json`.
2. Mở `contact.png` (1 khung/giây) — nhìn như người lướt: có badge không, có cảnh thật không, có nhịp không.
3. Trích frame 0: `bash mkt/bin/video/screenrec.sh frame out.mp4 0 /tmp/f0.png` (hoặc `ffmpeg -ss 0 -i out.mp4 -frames:v 1`) — chữ hook có ngay, hình có chuyển động (so với frame 0,5s).
4. `ffprobe`: 1080×1920, thời lượng; có `out-h2.mp4`/`out-h3.mp4`.
5. Đếm khuôn tuần trong `videos/STYLE.md`; grep hook 30 ngày trong `posts/` + `videos/*/hooks.md`.
6. Soát hình S1–S5 từng cú trên `contact.png` (mục trên), ghi `HÌNH:`.
7. Chấm 5 trục, ghi A-x dính vào `AI_LOOK:`.

## Ghi kết luận `mkt/reviews/<ID>.md`

```
ID: V-012 · Kênh: tiktok · Khuôn: V2 · Điểm: 84 (Dừng 25 · AI 17 · SP 13 · Luật 18 · HQ 11)
AI_LOOK: none | A3, A4
HÌNH: none | S1 cảnh 3 (đêm mà lời nói 7 giờ sáng), S2 cảnh 5 (tờ USD)
VERDICT: APPROVE | REQUEST_CHANGES | HOLD (needs_human)
Phải sửa: (chỉ khi REQUEST_CHANGES, mỗi dòng một việc cụ thể, kèm vị trí — vd "A3: cảnh 4 ảnh tĩnh 3,1s → thay bằng screenrec thao tác chấm công")
Nên sửa: (không chặn)
```

Bài chữ dùng cùng mẫu, bỏ `Khuôn` (hoặc ghi khuôn bài chữ), `AI_LOOK` chỉ xét A1, A5, A7, A10.

## Quy tắc

- Tối đa **2 vòng** review/bài; vòng 2 vẫn < 80 hoặc còn trượt cứng → `rejected` kèm lý do, PM giao người khác làm lại hoặc bỏ khuôn đó tuần này.
- Reviewer **không sửa bài** (tách người làm và người duyệt) — chỉ ghi "Phải sửa"; video agent/writer/localizer sửa.
- Bài chạm giá/khuyến mãi, đối thủ bằng tên, chi tiền, y tế/tài chính/pháp lý → `HOLD (needs_human)`, vào mục "Hàng đợi duyệt" trong STATE để người dùng gõ `/mkt approve <ID>`.
- Lỗi lặp ở nhiều bài (vd cùng A3 ở 3 video) → báo `PATTERN` cho điều phối để sửa từ gốc (brief/khuôn), không chỉ sửa từng bài.

---

## Tập phim — thang riêng (`F-xxx`)

Áp cho mọi tập phim manga nhiều tập (SERIES.md) trước khi publisher đăng. Reviewer chạy **Sonnet** cho tập hằng ngày; dàn tuần và soát lại tuần do điều phối truyền `model: "opus"`. Câu hỏi đầu tiên: **người xem có muốn xem tập sau không, và có thấy đây là quảng cáo không?**

### Năm trục (100 điểm, ngưỡng 80, không trục nào dưới 50%)

| Trục | Điểm | Sàn | Kiểm |
|---|---|---|---|
| **Hook 2 s** | 20 | 10 | 0–2 s là hồi tưởng `TẬP n−1` (đúng một hình cliffhanger tập trước + hộp ≤6 chữ, có thể kèm câu cũ); tới 2,0 s có âm thanh lạ hoặc câu mới; frame 0 có nhãn góc series. Tập mở mùa: vật chính + âm thanh ≤2 s |
| **Hài / cảm xúc** | 20 | 10 | ≥2 gag tự buồn cười khi xem lẻ; tỷ lệ hài/drama theo SCRIPT và BIBLE §3b (tập ấm ≤45% drama); khóc thật ≤2 s; chuyển hài–drama ≤3 lần; nhịp (間) trước cú lật |
| **Cliffhanger** | 20 | 10 | Câu hỏi bỏ ngỏ có rủi ro thật; cắt đúng lúc căng (câu bị cắt hoặc hình sốc); đen lặng 0,4 s; con dấu + `Tập n+1 · <tên>` không hé nội dung; SEASON/WK có chỗ trả lời ở tập sau |
| **Nhất quán nhân vật + continuity** | 20 | 10 | Mặt, tóc, trang phục khoá trên `contact.jpg` đúng `characters/*.md` + `refs/`; giọng đúng hồ sơ; không nói ngược CONTINUITY; `series.py check` không có `warn` continuity |
| **Không quảng cáo lộ liễu + đúng luật** | 20 | 10 | Thương hiệu chỉ ở con dấu cuối; caption đúng mẫu tiêu đề, không tên app (tên app chỉ ở bình luận đầu/bio); cờ AI = yes; không tên đối thủ thật, không số tiền lương, không từ cấm STRATEGY; không bạo lực, không sến; ≤60 s |

Điểm tổng ≥80 **và** mọi trục ≥ sàn **và** không trượt cứng P1–P8 → APPROVE.

### Trượt cứng P1–P8 (REQUEST_CHANGES bất kể điểm; ghi vào dòng `HARD:`)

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

`render.json` `flags` → mã: `missing_glyph` → P3 · `edge_tts` → P6 · `tts_fallback` → P6 khi tập lên sóng ≤24 h (xa hơn: chỉ ghi "Nên sửa", director đọc lại trước cửa sổ 24 h) · `no_audio`, `silent_line`, `readcheck_fail`, `stt_miss` → P7 · `over_60s`, `no_recap`, `no_black`, `no_stamp` → P8 · `new_images>3` → cảnh báo (ghi "Nên sửa", không trượt cứng). `series.py check` có `hard` (exit 6) thì chép nguyên các dòng đó vào `HARD:`; `need_casting` khác rỗng → REQUEST_CHANGES kèm `NEED_CASTING: <id>`.

### Cách chấm một tập

1. Chạy `python3 mkt/bin/series/series.py check mkt/videos/F-xxx-<slug> --air <air của episode.json>` — chép kết quả vào dòng `check:`.
2. Đọc `render.json` (flags, `tts`, `recap`, `cliff_t`, `black`, `stamp_t`, `duration`), `SCRIPT.md`, `loc.md` (đủ hai VERDICT L1 + L2), `caption.md`, `out/readcheck.txt`, `out/stt_final.txt`.
3. Mở `contact.jpg` cạnh `library/refs/` + `characters/<id>.md` của nhân vật trong tập — soát mặt, tóc, trang phục khoá, chữ trên hình từng khung (P1, P3).
4. Đối chiếu `CONTINUITY.md` + `FACTS.tsv` với lời thoại (P2); tập trước (`F-<n−1>`) để kiểm hồi tưởng 0–2 s đúng hình cliffhanger.
5. `ffprobe episode.mp4`: 1080×1920, ≤60 s, có luồng âm thanh (P8, P7).
6. Chấm 5 trục, ghi `HARD:`. Tối đa **2 vòng** sửa/tập (director sửa dựng, showrunner sửa kịch bản); vòng 2 vẫn trượt → `rejected`, điều phối làm lại cùng F-ID (SERIES.md).
7. `HOLD (needs_human)` khi tập chạm giá/tiền/đối thủ bằng tên/y tế–pháp lý. Cờ `needs_human: yes — duyệt phim` (tuần phim 1–2, mùa mới) và `needs_human: yes — chờ người bản xứ` (thoại ngôn ngữ khác `vi` chưa có người bản xứ thật soát) do **điều phối** đặt ở cổng tập sau APPROVE, reviewer không đặt: tập đạt thì vẫn APPROVE để được merge và giữ `approved`.

### Ghi kết luận `mkt/reviews/F-xxx.md`

```
ID: F-007 · Tập 7 · Điểm: 86 (Hook 18 · Hài 17 · Cliff 18 · Nhất quán 17 · Luật 16)
HARD: none | P1 (Vy mất kính ở khung 6), P7
check: series.py check OK | <dòng hard/warn>
VERDICT: APPROVE | REQUEST_CHANGES | HOLD (needs_human)
Phải sửa: …   Nên sửa: …
```

"Phải sửa" ghi rõ ai sửa (director: dựng/hình/giọng · showrunner: kịch bản · localizer: chữ/caption) và vị trí (khung #, giây, line id).

## Dàn tuần (`WK-nn`)

Reviewer (`model: "opus"`) chấm dàn sau localizer L1, trước cổng dàn (SERIES.md):

- Mỗi SCRIPT chấm trên giấy theo 5 trục tập phim ở trên. Trục Nhất quán chấm theo hồ sơ + CONTINUITY + `series.py check --script`.
- Cả dàn chấm thêm: mạch tuyến ngầm, tỷ lệ hài/drama của tuần, nhịp tập ấm, số hình mới so với ngân sách (`IMG_BUDGET_MONTH`, dòng `Chi ảnh dự kiến` của WK).
- Trượt cứng xét được trên giấy: P2, P4 (từ `check --script`), P3 (chữ trên hình trong SCRIPT §3), P5 (thiếu VERDICT L1), `NEED_CASTING` chưa xong.
- Điểm dàn = trung bình các tập. Dàn ≥80, không tập nào <70, không tập nào có P2/P4 trên giấy thì `Khuyên: duyệt`.
- Cùng lượt Opus soát lại các tập đã lên sóng trong tuần (độ trôi nhân vật/giọng, bình luận phản ứng trong `creative/COMMENTS.md`) → mục `## Soát lại tuần` của cùng file.

`mkt/reviews/WK-nn.md`:
```
ID: WK-02 · Tập 8–14 · Điểm dàn: 84 · Thấp nhất: F-010 74
| Tập | F-ID | Điểm | Hook | Hài | Cliff | Nhất quán | Luật | HARD (giấy) |
| 8 | F-008 | 86 | 18 | 17 | 18 | 17 | 16 | none |
Cả dàn: tuyến ngầm <…> · hài/drama tuần <x/y> · tập ấm <n> · hình mới <k> (₫<x>, còn ₫<y>/₫<z>)
Khuyên: duyệt (a) | sửa theo "Phải sửa" rồi duyệt (b) | viết lại dàn (c)
Phải sửa: (mỗi dòng một việc, kèm F-ID + chỗ)   Nên sửa: …
## Soát lại tuần
- F-001…F-007: <trôi nhân vật/giọng, phản ứng bình luận> | (không)
```
`Khuyên` khớp đúng chữ cái phương án của cổng dàn dưới công ty (`a` duyệt · `b` showrunner sửa rồi duyệt · `c` viết lại dàn).
