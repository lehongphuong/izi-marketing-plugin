# REVIEW — thang chấm 100 điểm của reviewer (ngưỡng đăng ≥ 80, không trục nào < 15/25)

| Trục | 25 điểm | Kiểm thế nào |
|---|---|---|
| **Đúng sản phẩm** | Mọi tính năng nêu đã `merged` trong `qa/FEATURES.md` (hoặc giai đoạn `pre` ghi rõ "sắp có"); số liệu có nguồn trong mục "Nguồn / dữ kiện đã kiểm"; không hứa thời điểm chưa chốt; tên app, giá, nền tảng đúng STATE | grep FEATURES.md, SPEC.md, STORE listing; không tìm được nguồn → trừ 10/điểm thiếu |
| **Đúng luật** | **Đúng kênh, đúng ngôn ngữ**: bài viết bằng `NGÔN NGỮ` của kênh (cột Tài khoản/Kênh trong `mkt/CHANNELS.md`, `NƯỚC`/`NGÔN NGỮ` trong STATE) và dành cho người nước đó — sai ngôn ngữ hoặc nhắm nước khác = REQUEST_CHANGES ngay; CHANNELS.md mục "Điều cấm nói" + từ cấm trong STRATEGY.md; giới hạn ký tự/định dạng kênh; ảnh/nhạc có nguồn hợp lệ; cờ AI đúng; `needs_human` đặt đúng khi chạm giá/đối thủ/tiền/y tế | checklist từng dòng; vi phạm cấm = REQUEST_CHANGES ngay dù tổng điểm cao |
| **Đúng giọng & khác biệt** | Giọng theo STRATEGY.md; hook nêu người xem/con số/câu hỏi; không trùng hook 30 ngày (grep posts/); không cùng khuôn >30% tuần; bản VN và global viết riêng, không dịch máy | đọc 5 bài gần nhất cùng kênh để so |
| **Hiệu quả** | Một CTA đúng giai đoạn; link + UTM đúng mẫu `utm_source=<kênh>&utm_medium=organic&utm_campaign=<chuyến>_<chủ đề>&utm_content=<ID>`; có điều người xem làm được ngay/biết thêm; video: hook on-screen frame đầu, caption đọc được trên điện thoại, ≤45s, cover có chữ | mở `out.mp4` frame 0 và cover; đếm chữ hook |

Kết luận ghi `mkt/reviews/<ID>.md`:

```
ID: P-012 · Kênh: tiktok · Điểm: 84 (SP 22 · Luật 25 · Giọng 18 · Hiệu quả 19)
VERDICT: APPROVE | REQUEST_CHANGES | HOLD (needs_human)
Phải sửa: (chỉ khi REQUEST_CHANGES, mỗi dòng một việc cụ thể, kèm vị trí)
Nên sửa: (không chặn)
```

Quy tắc: tối đa 2 vòng review/bài; vòng 2 vẫn < 80 → `rejected` kèm lý do, PM giao writer khác hoặc bỏ khuôn đó. Reviewer **không sửa bài** (tách người viết và người duyệt). Bài `HOLD` vào mục "Hàng đợi duyệt" trong STATE để người dùng gõ `/mkt approve <ID>`.
