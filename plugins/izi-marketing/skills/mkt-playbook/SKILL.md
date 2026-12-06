---
name: mkt-playbook
description: Sổ tay dùng chung của team marketing ảo izi-marketing — cấu trúc thư mục mkt/ và định dạng bài/video/trạng thái (TRACKER.md), luật và nhịp từng kênh VN + global, tài khoản dùng chung, công bố AI, KOC (CHANNELS.md), tỷ lệ content theo giai đoạn, 10 khuôn video V1–V10, hook, cụm "văn AI" cấm (FORMATS.md), thang chấm 100 điểm + trượt cứng A1–A10 của reviewer cho make-reel và bài chữ, thang tập phim + trượt cứng P1–P8 và chấm dàn tuần (REVIEW.md), phim nhiều tập (SERIES.md) — sổ phim mkt/series/, thư mục tập F-xxx, casting, giọng Gemini khoá, trần ảnh, lệnh engine. Mọi sub agent đọc file liên quan trước khi làm; không dùng trực tiếp như một lệnh.
---

# mkt-playbook — đọc gì trước khi làm

| Vai | Đọc |
|---|---|
| strategist | TRACKER.md (mục STRATEGY/CALENDAR), CHANNELS.md (tài khoản dùng chung VN, điều kiện tách, nhịp video), FORMATS.md (tỷ lệ theo giai đoạn, khuôn V1–V10, series & nhân vật) · `SERIES: on`: SERIES.md (BIBLE là chủ của `## Series`; CHANNELS.md chế độ series: slot phim cách ≥30 phút trên tài khoản chung) |
| researcher | TRACKER.md (mục research/), CHANNELS.md (luật/chính sách kênh) — chỉ đối thủ, từ khoá, câu hỏi người dùng, chính sách; trend định dạng/âm thanh là việc của `creative` |
| creative | FORMATS.md (khuôn V1–V10, hook + công thức, series & nhân vật, luật hình ảnh), TRACKER.md (swipe/, creative/, assets/music/LIBRARY.md, mẫu `brief.md`), CHANNELS.md (công bố AI & nhạc), `mkt/STRATEGY.md`, `mkt/METRICS.md` · `SERIES: on`: SERIES.md (SWIPE nhắm phim ngắn dọc/manga lồng tiếng; brief chỉ còn cho make-reel) |
| writer | FORMATS.md (bài chữ, hook, cụm "văn AI" cấm), CHANNELS.md (giới hạn kênh, điều cấm), TRACKER.md (định dạng posts/P-xxx.md), `mkt/STRATEGY.md` |
| video | `brief.md` của clip, FORMATS.md (cấu trúc video, khuôn V1–V10, luật hình ảnh, cụm "văn AI" cấm), TRACKER.md (videos/V-xxx/, videos/L-xxx/, `reel.json` → `render.json`, STYLE.md, footage/, assets/music/), CHANNELS.md (công bố AI, nhịp, tỉ lệ khung), REVIEW.md (A1–A10 — tự kiểm `render.json` flags trước khi giao) · `SERIES: on`: SERIES.md (make-reel chỉ cho store/landing/quay màn hình app, không lên kênh video MXH) |
| localizer | FORMATS.md (cụm "văn AI" cấm, hook, bài chữ), TRACKER.md (mẫu `loc.md`), `mkt/STRATEGY.md` (giọng, xưng hô, nhân vật) · `SERIES: on`: SERIES.md (`loc.md` tập phim L1 + L2, xưng hô theo `characters/*.md`) |
| designer | TRACKER.md (assets/, SOURCES.md), FORMATS.md (luật hình ảnh — không badge), `qa/DESIGN_SYSTEM.md` của dự án nếu có |
| aso | CHANNELS.md (dòng App Store / Google Play), TRACKER.md (aso/) |
| community | CHANNELS.md (dòng Group/Reddit — chỉ người thật đăng), TRACKER.md (community/QUEUE.md) — KOC là việc của `koc` |
| koc | CHANNELS.md (dòng KOC/creator, nhãn quảng cáo, điều cấm), TRACKER.md (koc/PIPELINE.md, CODES.md, BRIEF.md, TEMPLATES.md, msgs/) |
| reviewer | REVIEW.md, FORMATS.md (khuôn, cụm "văn AI" cấm — A10), CHANNELS.md (điều cấm, công bố AI), `mkt/STRATEGY.md` (từ cấm, giọng); video: `brief.md`, `loc.md`, `render.json`, `contact.png` · `SERIES: on`: SERIES.md + REVIEW.md mục Tập phim (P1–P8) và Dàn tuần; tập: `series.py check`, `render.json`, `contact.jpg` + `refs/`, SCRIPT, `loc.md`, `out/readcheck.txt`, `out/stt_final.txt` |
| publisher | CHANNELS.md (giờ đăng, khung giờ theo app trên tài khoản chung, nhịp, công bố AI), TRACKER.md (POSTS.md, evidence/) · `SERIES: on`: SERIES.md (CHANNELS.md mục Nhịp video › Chế độ series: mọi kênh cùng lúc `SERIES_SLOT`; TRACKER.md dòng POSTS tập phim) |
| engager | CHANNELS.md (Zalo OA, group của mình), TRACKER.md (PRODUCT_FEEDBACK.md, creative/COMMENTS.md) |
| analyst | TRACKER.md (METRICS.md, WEEKLY_REPORT.md, koc/PIPELINE.md), FORMATS.md (tỷ lệ, khuôn V1–V10 để giết/nhân bản), CHANNELS.md (điều kiện tách tài khoản) · `SERIES: on`: SERIES.md (`## Phim theo tập`, `SERIES_DECISION:`, `SLOT:` sau tuần 1) |
| showrunner | SERIES.md (sổ phim, luật drama, casting, luồng tuần), REVIEW.md (mục Tập phim + Dàn tuần, P1–P8), TRACKER.md (cây `mkt/series/`, `videos/F-xxx/`, ID `F-xxx`/`WK-nn`, tín hiệu series), `mkt/STRATEGY.md`, `creative/COMMENTS.md`, `swipe/SWIPE.md` |
| director | SERIES.md (thư mục tập, engine, hình vẽ, giọng, hạn mức TTS, trần ảnh), REVIEW.md (P1–P8 — tự chạy `series.py check` trước khi giao), CHANNELS.md (công bố AI, chế độ series: caption không tên app), TRACKER.md (`videos/F-xxx/`, dòng POSTS tập phim, tín hiệu series) |

Ba luật chung cho mọi vai:

1. **Không hỏi người dùng.** Thiếu gì tự tìm trong `mkt/` và `qa/`; không có → ghi giả định rõ trong file kết quả, hoặc ghi `mkt/BLOCKERS.md` và báo `BLOCKED`.
2. **Không bịa.** Mọi con số, tính năng, lời người dùng phải trỏ về nguồn (`qa/SPEC.md`, `qa/FEATURES.md`, URL, `PRODUCT_FEEDBACK.md`). Không có nguồn thì không viết.
3. **Không agent nào tự đăng ngoài `publisher`**, và publisher chỉ đăng bài có `status: approved` (chế độ `auto`) hoặc đã được người dùng `/mkt approve` (chế độ `review-all`); bài `needs_human: yes` luôn chờ người. (`koc` chỉ nhắn tin riêng cho KOC bằng tài khoản công ty/app, không đăng bài.)
