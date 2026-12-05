# CHANNELS — luật và nhịp từng kênh (writer, video, publisher, reviewer đọc)

Bộ kênh theo thị trường. **Một tài khoản = một nước = một ngôn ngữ**: thuật toán TikTok/Reels/Shorts/Facebook đẩy bài trước cho người đang theo dõi và tương tác với kênh, nên kênh đang có người xem Hàn mà đăng bài cho Ấn Độ thì bài bị đẩy sai người, tương tác thấp, cả kênh tụt (và người theo dõi cũ bỏ theo dõi). Không đăng bài nước/ngôn ngữ này lên kênh của nước khác, kể cả khi kênh đúng nước đang `chờ tài khoản` — để bài trong kho. Trong workspace izi-company, kênh của app là **bộ kênh** ghi ở `company/BRAND.md` (bộ chung, bộ `tt:<nước>` dùng chung cho mọi app cùng nước, hoặc bộ riêng của app).

**TikTok khoanh vùng theo nơi tạo tài khoản** (SIM/IP lúc đăng ký): tài khoản tạo từ VN chủ yếu ra người xem VN dù đăng tiếng gì. Thị trường nước ngoài mà tài khoản TikTok không tạo ở nước đó → strategist xếp YouTube Shorts và Instagram Reels làm kênh video chính, TikTok phụ; analyst kiểm tỷ lệ người xem theo nước sau 2 tuần (WEEKLY_REPORT).

`THỊ TRƯỜNG: both` = app có bản VN và bản quốc tế → mỗi bài chữ viết một bản tiếng Việt cho kênh VN và một bản tiếng Anh cho kênh global, **không dịch máy một bản dùng cả hai**: hook, ví dụ, đơn vị, giọng phải viết lại cho từng thị trường.

| Kênh | Thị trường | Vai trò | Nhịp gợi ý | Định dạng thắng | Giới hạn kỹ thuật | Đăng qua |
|---|---|---|---|---|---|---|
| Facebook Page | vn | kênh chính VN, gom nhóm | 5–7 bài/tuần (2 video, 2 ảnh, 1 bài chữ dài, 1 thăm dò/câu hỏi) | video ngắn Reels, bài ảnh có text lớn, bài kể chuyện | 63.206 ký tự; Reels ≤90s dọc; link ở bình luận đầu để không bị giảm reach | Post for Me (`facebook`) |
| Facebook Group (của mình) | vn | nhóm dùng thử/người quan tâm | 1 bài/ngày + trả lời mọi bình luận trong 2 giờ | câu hỏi, khảo sát, hậu trường, mời test | API không đăng vào group của người khác; group của mình đăng tay hoặc qua Chrome | người thật / engager qua Chrome |
| Facebook Group (người khác) | vn | cộng đồng ngách | ≤2 bài/tuần/nhóm, 80% giúp 20% nhắc app | trả lời câu hỏi có sẵn, chia sẻ kinh nghiệm | luật từng nhóm; tài khoản cá nhân | **chỉ người thật** (community/QUEUE.md) |
| Zalo OA | vn | chăm sóc, giữ chân, OTP/thông báo | broadcast ≤4/tháng cho follower; ZNS theo sự kiện | chuỗi tin onboarding, nhắc tính năng, xin review | ZNS cần mẫu được duyệt; broadcast giới hạn theo gói OA | engager qua Zalo OA API (token `ZALO_OA_ACCESS_TOKEN`) |
| Threads | vn + global | build in public, hội thoại | 1–3 bài/ngày, trả lời reply trong ngày | ý kiến ngắn, hậu trường, con số, hỏi ý | 500 ký tự, 1 link/bài; reply chiếm gần nửa lượt xem → viết bài mở ra reply | Post for Me (`threads`) |
| TikTok | vn + global | video ngắn, discovery | 3–5 video/tuần/kênh | faceless: màn hình app + chữ + giọng, POV, sai lầm/mẹo, before-after | ≤25 video/tài khoản/ngày qua API; dọc 9:16; caption 2.200 ký tự; app cần được TikTok duyệt mới đăng public | Post for Me (`tiktok`, `privacy_status`, `is_ai_generated`) |
| YouTube Shorts | global (+vn) | đuôi dài, tìm kiếm | 3–5/tuần (dùng lại clip TikTok, caption khác) | tutorial ngắn, "cách…", so sánh | ≤60s để là Shorts; title ≤100 ký tự; quota API hạn chế | Post for Me (`youtube`, `title`, `contains_synthetic_media`) |
| Instagram Reels | global | video ngắn | 3/tuần | như TikTok | cần tài khoản Business/Creator; không bình luận tự động qua API | Post for Me (`instagram`) |
| X (Twitter) | global | build in public dev/indie | 1–3/ngày | thread tiến độ, con số, ảnh UI | 280 ký tự (Premium dài hơn); API trả phí | Post for Me (`x`) |
| LinkedIn | global (B2B) | nếu app B2B | 2–3/tuần | bài founder, bài học | 3.000 ký tự | Post for Me (`linkedin`) |
| Reddit | global | cộng đồng ngách | ≤1 bài/tuần/sub, trả lời 5+ thread/tuần | trả lời giúp, "I built…" đúng sub cho phép | luật từng sub, karma tài khoản | **chỉ người thật** (QUEUE.md) |
| Blog/web app | vn + global | SEO + GEO, đuôi dài | 1–2 bài/tuần | "cách làm X", so sánh, FAQ, trang "app là gì/cho ai" | schema FAQ/SoftwareApplication; link store | dev deploy (repo web) hoặc publisher qua Chrome |
| Blog nền tảng (Naver 블로그, Tistory, Brunch, Medium…) | theo nước | SEO trong nước (Naver ở KR) | 1–2 bài/tuần | bài dài hướng dẫn, so sánh, FAQ | không có API đăng | **publisher qua Chrome** (tài khoản công ty trong profile) |
| App Store / Google Play | cả hai | ASO | cập nhật listing mỗi 2–4 tuần; trả lời review hằng ngày | screenshot kể chuyện, title + subtitle có từ khoá | iOS: title 30, subtitle 30, keywords 100; Android: title 30, short 80, long 4.000 | aso soạn, **người thật submit** trên console |
| Launch platform (Product Hunt, Uneed, Peerlist, Show HN, BetaList) | global | ngày ra mắt | 1 lần/app, đăng Tue–Wed | listing + first comment kể lý do làm | mỗi nền tảng một form | **người thật** đăng, agent soạn |

**Ai đăng.** Kênh/tài khoản **của công ty** (page, kênh, blog, group của mình) luôn do agent đăng: Post for Me nếu có API, không thì publisher qua Chrome (`đăng qua Chrome`) khi dự án có `## Quyền tự làm (izi-company)`. "Chỉ người thật" chỉ dành cho nhóm/diễn đàn/카페/subreddit **của người khác**. Kênh chưa có tài khoản ghi `chờ tài khoản` (không ghi "bỏ"): publisher kiểm lại mỗi lượt, có là đăng kho ngay. Từ khoá cột Trạng thái: TRACKER.md mục `mkt/CHANNELS.md`.

## Giờ đăng mặc định (theo múi giờ thị trường; analyst điều chỉnh sau 2 tuần)

Khung giờ dưới đây là **giờ trong ngày**, không phải ngày bắt đầu: bài đầu tiên lên ngay hôm mở marketing (khung còn lại gần nhất, hết khung thì đăng ngay), sau đó mỗi ngày mỗi kênh video ≥1 clip khi kho còn bài.

Nước khác VN/US: giờ theo múi giờ của `NƯỚC` (bảng dưới), khung giờ như VN: Facebook 11:30 và 19:30, TikTok/Reels/Shorts 12:00, 19:00, 21:00, Threads 08:00, 12:30, 21:00 **giờ địa phương**, rồi đổi sang UTC khi lên lịch.

| Nước | Ngôn ngữ | Múi giờ | | Nước | Ngôn ngữ | Múi giờ |
|---|---|---|---|---|---|---|
| vn | vi | UTC+7 | | in | en (hi khi brief ghi) | UTC+5:30 |
| us | en | ET (UTC−5/−4) | | id | id | UTC+7 |
| gb | en | UTC+0/+1 | | th | th | UTC+7 |
| kr | ko | UTC+9 | | ph | en | UTC+8 |
| jp | ja | UTC+9 | | br | pt | UTC−3 |
| tw | zh-Hant | UTC+8 | | de/fr/es | de/fr/es | UTC+1/+2 |


- VN (Asia/Saigon): Facebook 11:30 và 19:30; TikTok 12:00, 19:00, 21:00; Threads 08:00, 12:30, 21:00; Zalo broadcast 20:00.
- Global (ưu tiên US): TikTok/Shorts 07:00, 12:00, 19:00 giờ ET (= 19:00, 00:00, 07:00 VN); X 09:00 ET; Reddit theo sub.
- Cùng một video đăng các kênh lệch nhau ≥2 giờ và caption khác nhau.

## Luật chống "nội dung hàng loạt" (reviewer chấm trục Khác biệt)

- Một video gốc → mỗi kênh một bản: khác hook 3 giây đầu, khác caption, khác cover; không đăng cùng file y hệt lên 3 nền tảng trong cùng ngày.
- Không quá 30% bài trong tuần cùng một khuôn (cùng cấu trúc hook + cùng kiểu cảnh). `videos/STYLE.md` giữ bảng xoay vòng phong cách; PM kiểm tỷ lệ khi lập chuyến.
- Không lặp lại đúng câu hook đã dùng trong 30 ngày (grep `posts/` trước).
- Facebook (từ 3/2026) và YouTube phạt tài khoản đăng lại/sản xuất hàng loạt không có giá trị riêng: bài phải có một điều người xem *làm được ngay* hoặc *biết thêm*.

## Điều cấm nói (mọi thị trường; STRATEGY.md thêm riêng theo ngành)

- Hứa tính năng chưa `merged` trong `qa/FEATURES.md` như đã có (giai đoạn `pre` chỉ "sắp có", "đang làm").
- So sánh đối thủ bằng tên theo hướng hạ thấp; từ "tốt nhất", "số 1", "duy nhất" không kèm nguồn (luật Quảng cáo VN và chính sách nền tảng).
- Số liệu không có nguồn; lời chứng thực bịa; ảnh người thật không có phép.
- Nội dung y tế/tài chính/pháp lý khẳng định kết quả; kêu gọi giả mạo khẩn cấp.
- Mua follower/like/review, seeding bằng tài khoản ảo, phần mềm nuôi nick.
