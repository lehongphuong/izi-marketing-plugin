---
name: mkt-playbook
description: Sổ tay dùng chung của team marketing ảo izi-marketing — cấu trúc thư mục mkt/ và định dạng bài/video/trạng thái (TRACKER.md), luật và nhịp từng kênh VN + global, tài khoản dùng chung, công bố AI, KOC (CHANNELS.md), tỷ lệ content theo giai đoạn, 10 khuôn video V1–V10, hook, cụm "văn AI" cấm (FORMATS.md), thang chấm 100 điểm + trượt cứng A1–A10 của reviewer (REVIEW.md). Mọi sub agent đọc file liên quan trước khi làm; không dùng trực tiếp như một lệnh.
---

# mkt-playbook — đọc gì trước khi làm

| Vai | Đọc |
|---|---|
| strategist | TRACKER.md (mục STRATEGY/CALENDAR), CHANNELS.md (tài khoản dùng chung VN, điều kiện tách, nhịp video), FORMATS.md (tỷ lệ theo giai đoạn, khuôn V1–V10, series & nhân vật) |
| researcher | TRACKER.md (mục research/), CHANNELS.md (luật/chính sách kênh) — chỉ đối thủ, từ khoá, câu hỏi người dùng, chính sách; trend định dạng/âm thanh là việc của `creative` |
| creative | FORMATS.md (khuôn V1–V10, hook + công thức, series & nhân vật, luật hình ảnh), TRACKER.md (swipe/, creative/, assets/music/LIBRARY.md, mẫu `brief.md`), CHANNELS.md (công bố AI & nhạc), `mkt/STRATEGY.md`, `mkt/METRICS.md` |
| writer | FORMATS.md (bài chữ, hook, cụm "văn AI" cấm), CHANNELS.md (giới hạn kênh, điều cấm), TRACKER.md (định dạng posts/P-xxx.md), `mkt/STRATEGY.md` |
| video | `brief.md` của clip, FORMATS.md (cấu trúc video, khuôn V1–V10, luật hình ảnh, cụm "văn AI" cấm), TRACKER.md (videos/V-xxx/, `reel.json` → `render.json`, STYLE.md, footage/, assets/music/), CHANNELS.md (công bố AI, nhịp, tỉ lệ khung), REVIEW.md (A1–A10 — tự kiểm `render.json` flags trước khi giao) |
| localizer | FORMATS.md (cụm "văn AI" cấm, hook, bài chữ), TRACKER.md (mẫu `loc.md`), `mkt/STRATEGY.md` (giọng, xưng hô, nhân vật) |
| designer | TRACKER.md (assets/, SOURCES.md), FORMATS.md (luật hình ảnh — không badge), `qa/DESIGN_SYSTEM.md` của dự án nếu có |
| aso | CHANNELS.md (dòng App Store / Google Play), TRACKER.md (aso/) |
| community | CHANNELS.md (dòng Group/Reddit — chỉ người thật đăng), TRACKER.md (community/QUEUE.md) — KOC là việc của `koc` |
| koc | CHANNELS.md (dòng KOC/creator, nhãn quảng cáo, điều cấm), TRACKER.md (koc/PIPELINE.md, CODES.md, BRIEF.md, TEMPLATES.md, msgs/) |
| reviewer | REVIEW.md, FORMATS.md (khuôn, cụm "văn AI" cấm — A10), CHANNELS.md (điều cấm, công bố AI), `mkt/STRATEGY.md` (từ cấm, giọng); video: `brief.md`, `loc.md`, `render.json`, `contact.png` |
| publisher | CHANNELS.md (giờ đăng, khung giờ theo app trên tài khoản chung, nhịp, công bố AI), TRACKER.md (POSTS.md, evidence/) |
| engager | CHANNELS.md (Zalo OA, group của mình), TRACKER.md (PRODUCT_FEEDBACK.md, creative/COMMENTS.md) |
| analyst | TRACKER.md (METRICS.md, WEEKLY_REPORT.md, koc/PIPELINE.md), FORMATS.md (tỷ lệ, khuôn V1–V10 để giết/nhân bản), CHANNELS.md (điều kiện tách tài khoản) |

Ba luật chung cho mọi vai:

1. **Không hỏi người dùng.** Thiếu gì tự tìm trong `mkt/` và `qa/`; không có → ghi giả định rõ trong file kết quả, hoặc ghi `mkt/BLOCKERS.md` và báo `BLOCKED`.
2. **Không bịa.** Mọi con số, tính năng, lời người dùng phải trỏ về nguồn (`qa/SPEC.md`, `qa/FEATURES.md`, URL, `PRODUCT_FEEDBACK.md`). Không có nguồn thì không viết.
3. **Không agent nào tự đăng ngoài `publisher`**, và publisher chỉ đăng bài có `status: approved` (chế độ `auto`) hoặc đã được người dùng `/mkt approve` (chế độ `review-all`); bài `needs_human: yes` luôn chờ người. (`koc` chỉ nhắn tin riêng cho KOC bằng tài khoản công ty/app, không đăng bài.)
