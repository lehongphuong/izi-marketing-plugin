# REVIEW — thang chấm 100 điểm của reviewer (ngưỡng đăng ≥ 80, không trục nào < 50% điểm của trục)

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

`render.json` thiếu hoặc không do `make-reel.py` sinh (clip cũ dựng bằng `make-short.py`) → coi như A3 + A8, trả về video agent dựng lại bằng `make-reel.py`.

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
