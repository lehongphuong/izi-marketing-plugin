# FORMATS — khuôn content theo giai đoạn và cách viết hook (writer, video, strategist đọc)

## Tỷ lệ nội dung theo giai đoạn (PM lập chuyến theo tỷ lệ này, analyst điều chỉnh)

| Giai đoạn | Về VẤN ĐỀ của người dùng | Hậu trường / đang làm (build in public) | Về APP (tính năng, hướng dẫn) | Hội thoại (hỏi, thăm dò, trả lời) |
|---|---|---|---|---|
| `pre` (đang build, 1–2 tuần) | 50% | 30% | 0% (chỉ "sắp có") | 20% |
| `launch` (tuần 0–2) | 25% | 15% | 40% | 20% |
| `live` (sau ra mắt) | 35% | 10% | 30% | 25% |

Giai đoạn T0 (chưa quyết build, thử ý tưởng): 100% về vấn đề, mỗi ý tưởng app 3–5 bài/video, đo xem hết + bình luận + lưu để chọn ý tưởng.

## 12 khuôn bài/video (xoay vòng, không quá 30%/tuần cùng khuôn)

1. **Nỗi đau cụ thể** — "Bạn mất X phút mỗi ngày để…?" → chốt bằng cách làm khác (app là một trong các cách).
2. **Sai lầm thường gặp** — "3 sai lầm khi … mà 80% thợ mắc" (chỉ dùng số có nguồn, không thì bỏ số).
3. **Before / After** — màn hình/kết quả trước và sau; video: cắt đôi khung.
4. **Mẹo 15 giây** — một thao tác làm được ngay, không cần app.
5. **POV** — "POV: sếp hỏi ảnh này chụp ở đâu lúc mấy giờ".
6. **Hậu trường** — ảnh bảng Kanban `qa/`, số bug fix tuần này, GIF văn phòng izi-team, quyết định thiết kế (từ `qa/DESIGN_REVIEW.md`).
7. **Hỏi ý** — "Bạn muốn nút này ở đâu?" (2 mockup) — tạo reply, lấy feedback thật.
8. **Con số tuần** — "Tuần 2: 37 người dùng thử, 12 góp ý, 5 đã làm".
9. **Hướng dẫn 30 giây** — một tính năng, một kết quả.
10. **So sánh cách làm** — thủ công vs bảng tính vs app (không nêu tên đối thủ).
11. **Câu chuyện người dùng** — chỉ khi có người thật đồng ý, trích đúng lời; không bịa.
12. **Thông báo ra mắt / cập nhật** — "Có gì mới" từ `RELEASE_NOTES` viết lại thành lợi ích.

## Hook (3 giây đầu / dòng đầu)

- Viết 3 biến thể hook cho mỗi bài, chọn 1, ghi 2 còn lại vào `hooks.md` để A/B tuần sau.
- Hook phải nêu **người xem** (nghề, tình huống) hoặc **con số** hoặc **câu hỏi họ đã tự hỏi**; không mở bằng tên app, không "Giới thiệu…".
- Video: chữ hook on-screen ≤8 từ, xuất hiện frame đầu; lời đọc hook ≤2 giây; cảnh đầu phải có chuyển động.
- VN: xưng hô theo nhóm (anh em thợ, các mẹ, chủ shop, bạn); global: "you", trực tiếp, không "we are excited".

## CTA theo giai đoạn

- `pre`: vào nhóm dùng thử (link nhóm Zalo/FB/Discord), bình luận "tôi" để được mời TestFlight, theo dõi để xem ngày ra.
- `launch`: tải app (link store + UTM ở bình luận đầu/bio), đánh giá 5 sao nếu thấy hữu ích.
- `live`: xem video tiếp, lưu bài, chia sẻ cho đồng nghiệp, gửi góp ý.
- Mỗi bài **một** CTA.

## Video ngắn — cấu trúc 15–45s

`Hook (0–3s)` → `Vấn đề/bối cảnh (3–8s)` → `Cách làm / demo 3 bước (8–30s, mỗi bước một cảnh, chữ to)` → `Kết quả (2s)` → `CTA (2s)`. Tối đa 6 cảnh. Ảnh: ảnh chụp màn hình thật từ `qa/evidence/screens/` (đã có dữ liệu demo), cắt đúng vùng đang nói; không dùng ảnh màn rỗng.

Phong cách xoay vòng (ghi trong `videos/STYLE.md`): `zoom` ảnh app + caption giữa · `pan` + caption dưới · slideshow chữ to nền màu thương hiệu · chat mockup · before/after chia đôi · phim lemo-opuscar (1–2/tháng, cho chủ đề cần kể chuyện). Hai video liên tiếp không cùng phong cách.

## Bài blog SEO/GEO (writer, 800–1.500 từ)

Tiêu đề = câu người dùng tìm ("cách chụp ảnh có toạ độ và giờ trên Android"); mở bài trả lời thẳng trong 2 câu; H2 theo từng bước/câu hỏi phụ; một bảng so sánh; FAQ 4–6 câu (schema FAQPage); đoạn "app này dành cho ai / không dành cho ai"; link store. Trang "app là gì" của website: tên app + một câu việc nó làm + 3 nhóm người dùng + 5 tính năng + giá + link store + ảnh — đây là trang AI (ChatGPT/Gemini) đọc để gợi ý app.

## Chuỗi tin Zalo OA / email sau cài

Ngày 0: cảm ơn + 1 việc làm ngay · Ngày 2: tính năng đáng tiền nhất · Ngày 5: hỏi "có vướng gì không?" (trả lời thẳng vào OA) · Ngày 10: xin đánh giá nếu đã dùng ≥3 lần · Mỗi bản cập nhật: "có gì mới". Mỗi tin ≤3 câu, một nút.
