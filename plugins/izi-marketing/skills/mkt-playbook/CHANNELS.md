# CHANNELS — luật và nhịp từng kênh (writer, video, director, creative, koc, publisher, reviewer, strategist đọc)

Bộ kênh theo thị trường. **Một tài khoản = một nước = một ngôn ngữ**: thuật toán TikTok/Reels/Shorts/Facebook đẩy bài trước cho người đang theo dõi và tương tác với kênh, nên kênh đang có người xem Hàn mà đăng bài cho Ấn Độ thì bài bị đẩy sai người, tương tác thấp, cả kênh tụt (và người theo dõi cũ bỏ theo dõi). Không đăng bài nước/ngôn ngữ này lên kênh của nước khác, kể cả khi kênh đúng nước đang `chờ tài khoản` — để bài trong kho. Trong workspace izi-company, kênh của app là **bộ kênh** ghi ở `company/BRAND.md` (bộ chung, bộ `tt:<nước>` dùng chung cho mọi app cùng nước, hoặc bộ riêng của app).

**TikTok khoanh vùng theo nơi tạo tài khoản** (SIM/IP lúc đăng ký): tài khoản tạo từ VN chủ yếu ra người xem VN dù đăng tiếng gì. Thị trường nước ngoài mà tài khoản TikTok không tạo ở nước đó → strategist xếp YouTube Shorts và Instagram Reels làm kênh video chính, TikTok phụ; analyst kiểm tỷ lệ người xem theo nước sau 2 tuần (WEEKLY_REPORT).

`THỊ TRƯỜNG: both` = app có bản VN và bản quốc tế → mỗi bài chữ viết một bản tiếng Việt cho kênh VN và một bản tiếng Anh cho kênh global, **không dịch máy một bản dùng cả hai**: hook, ví dụ, đơn vị, giọng phải viết lại cho từng thị trường.

| Kênh | Thị trường | Vai trò | Nhịp gợi ý | Định dạng thắng | Giới hạn kỹ thuật | Đăng qua |
|---|---|---|---|---|---|---|
| Facebook Page | vn | kênh chính VN, gom nhóm; kênh phụ cho video ngày (biến thể hook) | video hằng ngày như kênh phụ (biến thể `out-h2`, mục Nhịp video) + mỗi tuần 2 bài ảnh, 1 bài chữ dài, 1 thăm dò/câu hỏi | Reels khuôn V1–V10 (biến thể `out-h2`/`out-h3`), bài ảnh có text lớn, bài kể chuyện | 63.206 ký tự; Reels ≤90s dọc; link ở bình luận đầu để không bị giảm reach | Post for Me (`facebook`) |
| Facebook Group (của mình) | vn | nhóm dùng thử/người quan tâm | 1 bài/ngày + trả lời mọi bình luận trong 2 giờ | câu hỏi, khảo sát, hậu trường, mời test | API không đăng vào group của người khác; group của mình đăng tay hoặc qua Chrome | người thật / engager qua Chrome |
| Facebook Group (người khác) | vn | cộng đồng ngách | ≤2 bài/tuần/nhóm, 80% giúp 20% nhắc app | trả lời câu hỏi có sẵn, chia sẻ kinh nghiệm | luật từng nhóm; tài khoản cá nhân | **chỉ người thật** (community/QUEUE.md) |
| Zalo OA | vn | chăm sóc, giữ chân, OTP/thông báo | broadcast ≤4/tháng cho follower; ZNS theo sự kiện | chuỗi tin onboarding, nhắc tính năng, xin review | ZNS cần mẫu được duyệt; broadcast giới hạn theo gói OA | engager qua Zalo OA API (token `ZALO_OA_ACCESS_TOKEN`) |
| Threads | vn + global | build in public, hội thoại | 1–3 bài/ngày, trả lời reply trong ngày | ý kiến ngắn, hậu trường, con số, hỏi ý | 500 ký tự, 1 link/bài; reply chiếm gần nửa lượt xem → viết bài mở ra reply | Post for Me (`threads`) |
| TikTok | vn + global | video ngắn, discovery; kênh video chính VN | **1 video/ngày/app** (mục Nhịp video) | khuôn V1–V10 (FORMATS.md): chuyện tin nhắn, POV trên cảnh thật, trả lời bình luận, quiz, khoảnh khắc ăn tiền quay màn hình thật, series nhân vật; cắt ≤2s, nhạc, phụ đề cụm 2–3 từ | ≤25 video/tài khoản/ngày qua API; dọc 9:16; caption 2.200 ký tự; app cần được TikTok duyệt mới đăng public; tài khoản Business chỉ dùng Commercial Music Library | Post for Me (`tiktok`, `privacy_status`, `is_ai_generated` theo mục Công bố AI) |
| YouTube Shorts | global (+vn); kênh video chính KR và các nước TikTok không tạo tại chỗ | đuôi dài, tìm kiếm | kênh chính: **1 video/ngày/app**; kênh phụ: cùng video ngày, biến thể hook khác, lệch ≥2 giờ | V4 quiz, V5 danh sách đáng lưu, V6 khoảnh khắc ăn tiền, V10 series; title có từ khoá người ta tìm | ≤60s để là Shorts; title ≤100 ký tự; quota API hạn chế | Post for Me (`youtube`, `title`, `contains_synthetic_media` theo mục Công bố AI) |
| Instagram Reels | global (+kr) | video ngắn; kênh chính/phụ theo `STRATEGY` | kênh chính: 1 video/ngày/app; kênh phụ: biến thể hook của video ngày | như TikTok; ưu tiên V2 POV, V5, V7 remix trend | cần tài khoản Business/Creator; không bình luận tự động qua API; nhạc nhúng phải có giấy phép thương mại | Post for Me (`instagram`) |
| X (Twitter) | global | build in public dev/indie | 1–3/ngày | thread tiến độ, con số, ảnh UI | 280 ký tự (Premium dài hơn); API trả phí | Post for Me (`x`) |
| LinkedIn | global (B2B) | nếu app B2B | 2–3/tuần | bài founder, bài học | 3.000 ký tự | Post for Me (`linkedin`) |
| Reddit | global | cộng đồng ngách | ≤1 bài/tuần/sub, trả lời 5+ thread/tuần | trả lời giúp, "I built…" đúng sub cho phép | luật từng sub, karma tài khoản | **chỉ người thật** (QUEUE.md) |
| Blog/web app | vn + global | SEO + GEO, đuôi dài | 1–2 bài/tuần | "cách làm X", so sánh, FAQ, trang "app là gì/cho ai" | schema FAQ/SoftwareApplication; link store | dev deploy (repo web) hoặc publisher qua Chrome |
| Blog nền tảng (Naver 블로그, Tistory, Brunch, Medium…) | theo nước | SEO trong nước (Naver ở KR) | 1–2 bài/tuần | bài dài hướng dẫn, so sánh, FAQ | không có API đăng | **publisher qua Chrome** (tài khoản công ty trong profile) |
| App Store / Google Play | cả hai | ASO | cập nhật listing mỗi 2–4 tuần; trả lời review hằng ngày | screenshot kể chuyện, title + subtitle có từ khoá | iOS: title 30, subtitle 30, keywords 100; Android: title 30, short 80, long 4.000 | aso soạn, **người thật submit** trên console |
| Launch platform (Product Hunt, Uneed, Peerlist, Show HN, BetaList) | global | ngày ra mắt | 1 lần/app, đăng Tue–Wed | listing + first comment kể lý do làm | mỗi nền tảng một form | **người thật** đăng, agent soạn |
| KOC / creator nano (DM) | vn (TikTok + Facebook) · kr (YouTube + Instagram, TikTok phụ) · global | video thật của người thật, đổi **tài khoản Pro miễn phí** (không tiền) | ≤10 liên hệ mới/ngày/nền tảng, ≤30/tuần/app; nhắc lại tối đa 1 lần sau ≥4 ngày | video thật lòng, KOC tự do sáng tạo theo `koc/BRIEF.md` | 1k–50k follower, không trẻ vị thành niên; **nhãn quảng cáo bắt buộc**: VN `#quangcao`/`#hợptác`, KR `광고`/`협찬` (hướng dẫn 공정위), global `#ad`; không hứa tiền — đòi phí → `wants_fee`, gom `QUYẾT (G5)` cuối tuần | agent `koc` nhắn DM bằng **tài khoản công ty/app đúng nước** qua Chrome; KOC tự đăng trên kênh của họ |

**Chế độ series** (`SERIES: on` trong STATE): ở mọi kênh video (TikTok, YouTube Shorts, Instagram Reels, Facebook Reels), cột Nhịp và Định dạng thắng của bảng trên nhường cho mục **Nhịp video › Chế độ series**: video MXH duy nhất là tập phim, make-reel không lên kênh video MXH.

**Ai đăng.** Kênh/tài khoản **của công ty** (page, kênh, blog, group của mình) luôn do agent đăng: Post for Me nếu có API, không thì publisher qua Chrome (`đăng qua Chrome`) khi dự án có `## Quyền tự làm (izi-company)`. "Chỉ người thật" chỉ dành cho nhóm/diễn đàn/카페/subreddit **của người khác**. Tin nhắn riêng cho KOC do agent `koc` gửi bằng tài khoản công ty/app (không dùng tài khoản cá nhân) qua Chrome đã nối, chỉ khi STATE `KOC: on`, dòng đầu `koc/TEMPLATES.md` khớp `LOC: <ngày> NATURAL|REWRITTEN` (localizer ghi, koc không tự ghi), có `koc/BRIEF.md` và còn mã `free` trong `koc/CODES.md`; không có Chrome → koc chỉ soạn tin vào `community/QUEUE.md` cho người thật gửi. Kênh chưa có tài khoản ghi `chờ tài khoản` (không ghi "bỏ"): publisher kiểm lại mỗi lượt, có là đăng kho ngay. Từ khoá cột Trạng thái: TRACKER.md mục `mkt/CHANNELS.md`.

## Tài khoản dùng chung cho app VN (quyết định của anh, 2026-12-05)

App `NƯỚC: vn` chưa có bộ kênh riêng → đăng vào bộ kênh `tt:vn` của công ty trong `company/BRAND.md` (hiện là @izisoft.official…). Đây là **tạm**, tới khi app đủ điều kiện tách (mục dưới). Trên tài khoản chung:

- **Mỗi app một series + nhận diện riêng** (FORMATS.md mục Series & nhân vật): dòng 1 caption = tên series + số tập; hashtag series riêng; cover cùng kiểu trong một series.
- **Mỗi app khung giờ riêng trong ngày** — một chủ: **strategist** chia và ghi mục `## Khung giờ trên tài khoản chung` trong `mkt/CHANNELS.md` của app (mkt-setup chỉ tạo mục/khởi tạo theo bảng dưới; publisher chỉ đọc, không tự chia):

  | Thứ tự app trên `tt:vn` (theo `company/BRAND.md`) | Khung 1 (kênh video chính) | Khung 2 (kênh phụ / dự phòng) |
  |---|---|---|
  | app thứ 1 | 12:00 | 19:00 |
  | app thứ 2 | 12:30 | 21:00 |
  | app thứ 3 | 11:30 | 20:00 |
  | app thứ 4+ | khung trống gần nhất, cách mọi app khác ≥30 phút | — |

- **Không đăng 2 video cùng app liên tiếp trong 3 giờ** trên cùng tài khoản (publisher tính ≤1 bài/kênh/3 giờ theo từng app); không đăng 2 app khác nhau cách nhau <30 phút.
- Video lỡ khung 1 → dùng khung 2 cùng ngày; không lấn khung của app khác.
- **Chế độ series**: khung giờ của app trên tài khoản chung là `SERIES_SLOT` (STATE) — một slot/ngày cho tập phim, thay khung 1/khung 2 ở bảng trên. Slot phim của các app trên cùng tài khoản **cách nhau ≥30 phút** (app đầu tiên 20:00; app thứ 2 trở đi lấy slot trống kế tiếp). Strategist đọc `SERIES_SLOT` của các app khác (`../*/mkt/STATE.md`, chỉ đọc) và đề xuất qua dòng báo cáo `SLOT:`; điều phối ghi STATE. Tập lỡ slot không dời sang khung khác trong ngày (lùi lịch — mục Nhịp video).

## Điều kiện tách tài khoản riêng

App đạt **một** trong ba điều sau → analyst ghi đề xuất trong WEEKLY_REPORT, điều phối ghi `NEED_HUMAN Loại: TAY` ("tạo tài khoản TikTok/IG riêng cho <app>"; brand soạn `SIGNUP`), **Dự phòng** = tiếp tục tài khoản chung:

1. ≥14 video của app đã đăng trên tài khoản chung **và** view trung vị của app ≥1,5× view trung vị cả tài khoản (cùng khoảng thời gian);
2. ≥500 follower mới quy cho series của app (follower tăng trong ngày/48h sau video của app, analyst ghi cách quy trong METRICS);
3. app ở giai đoạn `launch` và có ngân sách ads (G5 đã duyệt).

Tách xong: `mkt/CHANNELS.md` của app đổi `Tài khoản` sang bộ riêng; video cũ giữ nguyên trên tài khoản chung.

## Nhịp video

- **Mỗi app 1 video/ngày** (7/tuần) trên kênh video chính (TikTok ở VN; YouTube Shorts ở KR và nước TikTok không tạo tại chỗ; theo `STRATEGY`).
- Cùng video lên **kênh phụ** (Reels/Shorts/Facebook) bằng biến thể hook khác (`out-h2.mp4`, `out-h3.mp4`) + caption khác, lệch ≥2 giờ.
- **Đệm**: luôn ≥2 video `approved` chưa đăng mỗi app. Dưới 2 → điều phối mở sản xuất ngay (creative brief → video → localizer → reviewer), không chờ chuyến tuần.
- Bài chữ theo nhịp từng kênh trong bảng trên.

### Chế độ series (`SERIES: on` — video chính là tập phim, SERIES.md)

- **1 tập/ngày/app lúc `SERIES_SLOT`** (STATE; mặc định **20:00 giờ địa phương** `NƯỚC`, đổi sang UTC khi lên lịch). "1 video/ngày/app" ở trên = 1 tập phim.
- **Mọi kênh video `đã nối` cùng lúc, cùng file** `episode.mp4`, thumbnail `poster.jpg`. Đây là **ngoại lệ có chủ ý** của luật "lệch ≥2 giờ / biến thể hook" (mục Giờ đăng và Luật chống nội dung hàng loạt), anh quyết 2026-12-06: một tập phim là một sự kiện, người xem mọi kênh xem cùng giờ. Caption mỗi kênh vẫn khác (mục từng kênh trong `caption.md`).
- **Thứ tự**: đúng số tập, không bao giờ đăng tập n+1 khi tập n chưa đăng. Ngày đến hạn mà tập kế tiếp chưa `approved` (hoặc chưa được anh duyệt) → slot đó trống, publisher dời mọi tập đã lên lịch sau đó +1 ngày và báo `SLOT_SHIFT`. Không đăng bù hai tập một ngày.
- **Đệm**: luôn ≥2 tập `approved` chưa đăng (`BUFFER` đếm theo tập). App **chưa có kênh video `đã nối`** (vd app tiếng Hàn chờ kênh): tập vẫn qua duyệt và để `approved`, publisher báo `chờ kênh`; đệm **tối đa 3 tập**, đủ thì ngừng dựng. Kênh mở thì đăng từ tập nhỏ nhất, 1 tập/ngày lúc `SERIES_SLOT`.
- **Tiêu đề**: `<tên phim> #<n>: <câu hook>` (vd `Chuyện làm ca #7: …`; `#n` tích luỹ qua các mùa), YouTube title = tiêu đề + `#Shorts`; mọi kênh có hashtag series `#<hashtag>`.
- **Caption không có tên app.** Tên app + link store (UTM `utm_campaign=phim&utm_content=F-xxx`) chỉ ở **bình luận đầu** và **bio**, không ở phim và caption. Chưa có link store thì bình luận đầu để trống.
- **Cờ AI luôn yes** (hình Gemini + giọng Gemini TTS) — mục Công bố AI.
- **Make-reel không đăng kênh video MXH** khi `SERIES: on`; chỉ cho store, landing, website và quay màn hình app (khi CALENDAR ghi việc).
- `2 tập/ngày` không bao giờ tự bật (chi phí gấp đôi) — chỉ là QUYẾT sau tuần 1.

## Công bố AI, quảng cáo & nhạc

- **Cờ AI theo `render.json`**: video có giọng tổng hợp (`tts.engine` bất kỳ: gemini, chirp, fpt, elevenlabs, edge) hoặc hình AI trông như thật → TikTok `is_ai_generated: yes`, YouTube `contains_synthetic_media: true`. Chỉ giọng người thật (V8 âm gốc, KOC) + quay màn hình/footage thật → `no`. TikTok: tự gắn nhãn không làm giảm phân phối, bỏ nhãn có thể bị gỡ. VN: Luật Trí tuệ nhân tạo 134/2025/QH15 (hiệu lực 01/3/2026).
- **Tập phim**: luôn `is_ai_generated: yes` / `contains_synthetic_media: true` và `caption.md` mục `## Cờ` ghi `AI: yes (hình + giọng)`. Nhạc + SFX của phim tổng hợp bằng code (ghi `CREDITS` của tập), không cần dòng `assets/music/LIBRARY.md`.
- **Không badge trên hình** ("MOCKUP", "DỰNG LẠI"… — REVIEW.md A1). Công bố đúng chỗ: cờ nền tảng + caption (vd "giao diện đang hoàn thiện" khi dùng mockup).
- **Nhãn quảng cáo KOC bắt buộc**: VN `#quangcao` hoặc `#hợptác`; KR `광고` hoặc `협찬` (đặt đầu caption/đầu video theo hướng dẫn 공정위); global `#ad`. Thiếu nhãn → reviewer trượt luật; koc nhắc KOC sửa.
- **Nhạc**: tài khoản TikTok Business chỉ được dùng Commercial Music Library → nhạc **nhúng trong file** phải có giấy phép thương mại (Pixabay Music, YouTube Audio Library loại không cần ghi công, Free Music Archive / Incompetech CC-BY có ghi công trong caption), có dòng trong `mkt/assets/music/LIBRARY.md` + `assets/SOURCES.md`. Không nhúng nhạc trend có bản quyền; muốn âm thanh trend thì publisher chọn trong thư viện thương mại của nền tảng lúc đăng.

## Giờ đăng mặc định (theo múi giờ thị trường; analyst điều chỉnh sau 2 tuần)

Khung giờ dưới đây là **giờ trong ngày**, không phải ngày bắt đầu: bài đầu tiên lên ngay hôm mở marketing (khung còn lại gần nhất, hết khung thì đăng ngay — trừ tài khoản chung: chờ khung kế của app ở mục `## Khung giờ trên tài khoản chung`), sau đó mỗi ngày mỗi kênh video ≥1 clip khi kho còn bài.

Nước khác VN/US: giờ theo múi giờ của `NƯỚC` (bảng dưới), khung giờ như VN: Facebook 11:30 và 19:30, TikTok/Reels/Shorts 12:00, 19:00, 21:00, Threads 08:00, 12:30, 21:00 **giờ địa phương**, rồi đổi sang UTC khi lên lịch.

| Nước | Ngôn ngữ | Múi giờ | | Nước | Ngôn ngữ | Múi giờ |
|---|---|---|---|---|---|---|
| vn | vi | UTC+7 | | in | en (hi khi brief ghi) | UTC+5:30 |
| us | en | ET (UTC−5/−4) | | id | id | UTC+7 |
| gb | en | UTC+0/+1 | | th | th | UTC+7 |
| kr | ko | UTC+9 | | ph | en | UTC+8 |
| jp | ja | UTC+9 | | br | pt | UTC−3 |
| tw | zh-Hant | UTC+8 | | de/fr/es | de/fr/es | UTC+1/+2 |


- VN (Asia/Saigon): Facebook 11:30 và 19:30; TikTok 12:00, 19:00, 21:00 (tài khoản chung `tt:vn`: theo khung của từng app ở mục trên); Threads 08:00, 12:30, 21:00; Zalo broadcast 20:00.
- Global (ưu tiên US): TikTok/Shorts 07:00, 12:00, 19:00 giờ ET (= 19:00, 00:00, 07:00 VN); X 09:00 ET; Reddit theo sub.
- Cùng một video đăng các kênh lệch nhau ≥2 giờ và caption khác nhau (make-reel; tập phim là ngoại lệ — mục Chế độ series).
- **Tập phim**: giờ đăng là `SERIES_SLOT` (mặc định 20:00 giờ địa phương), không dùng các khung trên. Sau tuần phim 1, analyst đề xuất giữ hoặc đổi qua dòng `SLOT: giữ 20:00 | đề xuất HH:MM` (giờ có view 48h trung vị cao nhất theo dữ liệu nền tảng) trong WEEKLY_REPORT `## Phim`; điều phối ghi `SERIES_SLOT` (dưới công ty: QUYẾT).

## Luật chống "nội dung hàng loạt" (reviewer chấm trục Hiệu quả)

- Một video gốc → mỗi kênh một bản: khác hook 3 giây đầu (`out.mp4` / `out-h2.mp4` / `out-h3.mp4`), khác caption, khác cover; không đăng cùng file y hệt lên 3 nền tảng trong cùng ngày. **Ngoại lệ có chủ ý: tập phim** (`SERIES: on`) đăng cùng file, cùng giờ `SERIES_SLOT` trên mọi kênh video (anh quyết 2026-12-06); caption từng kênh vẫn khác, và giá trị riêng của mỗi tập là câu chuyện mới. Luật xoay khuôn V1–V10 chỉ áp cho make-reel.
- **Khuôn thay phong cách**: video xoay theo khuôn V1–V10 (FORMATS.md) — không khuôn nào >40% số video trong tuần, **không quá 2 video liên tiếp cùng khuôn**. Bài chữ: không quá 30% bài trong tuần cùng một khuôn bài chữ. `videos/STYLE.md` giữ bảng `ID | khuôn | SW tham chiếu | nhạc | engine giọng | ngày`; PM/creative kiểm khi lập chuyến.
- Mỗi video tham chiếu một mẫu thật đang thắng (`SW-xxx`) nhưng không chép lời, hình, giọng của người khác.
- Không lặp lại đúng câu hook đã dùng trong 30 ngày (grep `posts/` trước).
- Facebook (từ 3/2026) và YouTube phạt tài khoản đăng lại/sản xuất hàng loạt không có giá trị riêng: bài phải có một điều người xem *làm được ngay* hoặc *biết thêm*.

## Điều cấm nói (mọi thị trường; STRATEGY.md thêm riêng theo ngành)

- Hứa tính năng chưa `merged` trong `qa/FEATURES.md` như đã có (giai đoạn `pre` chỉ "sắp có", "đang làm").
- So sánh đối thủ bằng tên theo hướng hạ thấp; từ "tốt nhất", "số 1", "duy nhất" không kèm nguồn (luật Quảng cáo VN và chính sách nền tảng).
- Số liệu không có nguồn; lời chứng thực bịa; ảnh người thật không có phép.
- Nội dung y tế/tài chính/pháp lý khẳng định kết quả; kêu gọi giả mạo khẩn cấp.
- Mua follower/like/review, seeding bằng tài khoản ảo, phần mềm nuôi nick.
