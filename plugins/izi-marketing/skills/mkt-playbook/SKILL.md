---
name: mkt-playbook
description: Sổ tay dùng chung của team marketing ảo izi-marketing — cấu trúc thư mục mkt/ và định dạng bài/trạng thái (TRACKER.md), luật và nhịp từng kênh VN + global (CHANNELS.md), khuôn content theo giai đoạn và cách viết hook/CTA (FORMATS.md), thang chấm 100 điểm của reviewer (REVIEW.md). Mọi sub agent đọc file liên quan trước khi làm; không dùng trực tiếp như một lệnh.
---

# mkt-playbook — đọc gì trước khi làm

| Vai | Đọc |
|---|---|
| strategist | TRACKER.md (mục STRATEGY/CALENDAR), CHANNELS.md, FORMATS.md (tỷ lệ theo giai đoạn) |
| researcher | TRACKER.md (mục research/), CHANNELS.md (kênh nào để tìm trend) |
| writer | FORMATS.md, CHANNELS.md (giới hạn kênh, điều cấm), TRACKER.md (định dạng posts/P-xxx.md), `mkt/STRATEGY.md` |
| video | FORMATS.md (cấu trúc video, phong cách xoay vòng), TRACKER.md (videos/), CHANNELS.md (cờ AI, tỉ lệ khung) |
| designer | TRACKER.md (assets/, SOURCES.md), `qa/DESIGN_SYSTEM.md` của dự án nếu có |
| aso | CHANNELS.md (dòng App Store / Google Play), TRACKER.md (aso/) |
| community | CHANNELS.md (dòng Group/Reddit — chỉ người thật đăng), TRACKER.md (community/QUEUE.md) |
| reviewer | REVIEW.md, CHANNELS.md (điều cấm), `mkt/STRATEGY.md` (từ cấm, giọng) |
| publisher | CHANNELS.md (giờ đăng, giới hạn), TRACKER.md (POSTS.md, evidence/) |
| engager | CHANNELS.md (Zalo OA, group của mình), TRACKER.md (PRODUCT_FEEDBACK.md) |
| analyst | TRACKER.md (METRICS.md, WEEKLY_REPORT.md), FORMATS.md (tỷ lệ để đề xuất đổi) |

Ba luật chung cho mọi vai:

1. **Không hỏi người dùng.** Thiếu gì tự tìm trong `mkt/` và `qa/`; không có → ghi giả định rõ trong file kết quả, hoặc ghi `mkt/BLOCKERS.md` và báo `BLOCKED`.
2. **Không bịa.** Mọi con số, tính năng, lời người dùng phải trỏ về nguồn (`qa/SPEC.md`, `qa/FEATURES.md`, URL, `PRODUCT_FEEDBACK.md`). Không có nguồn thì không viết.
3. **Không agent nào tự đăng ngoài `publisher`**, và publisher chỉ đăng bài có `status: approved` (chế độ `auto`) hoặc đã được người dùng `/mkt approve` (chế độ `review-all`); bài `needs_human: yes` luôn chờ người.
