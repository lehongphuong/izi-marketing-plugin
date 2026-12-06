# FORMATS — tỷ lệ content, khuôn video V1–V10, hook, cụm "văn AI" cấm (strategist, creative, writer, video, localizer, reviewer đọc)

**Chế độ series** (`SERIES: on` trong STATE, từ 0.5.0): video chính của mỗi app trên kênh video MXH là **một tập phim manga lồng tiếng mỗi ngày** — showrunner viết, director dựng, định dạng ở **SERIES.md**, chấm theo REVIEW.md mục Tập phim (P1–P8). Mọi thứ dưới đây về khuôn V1–V10, brief, make-reel vẫn đúng nhưng chỉ cho make-reel ngoài MXH (store, landing, website, quay màn hình app) khi CALENDAR ghi việc. `SERIES` khác `on` (`off`, `init`) → như cũ.

Mục tiêu: người xem **không nhìn ra AI**, dừng lướt, gửi cho bạn. Mọi video bắt đầu từ `brief.md` của `creative` (mẫu trong TRACKER.md) và tham chiếu ít nhất một video thật đang thắng (`SW-xxx` trong `mkt/swipe/SWIPE.md`).

## Tỷ lệ nội dung theo giai đoạn (PM lập chuyến theo tỷ lệ này, analyst điều chỉnh)

| Giai đoạn | Giải trí / đồng cảm / giá trị (không nói app, hoặc 1 câu cuối) | Về app (demo khoảnh khắc ăn tiền, hậu trường, ra mắt) | Hội thoại (hỏi, thăm dò, trả lời bình luận) |
|---|---|---|---|
| `pre` (đang build) | 70% | 15% | 15% |
| `launch` (tuần 0–2) | 45% | 40% | 15% |
| `live` (sau ra mắt) | 55% | 30% | 15% |

- **Video `pre` nhắc app ≤1/4 số video trong tuần, và không bao giờ ở 3 giây đầu**. Định nghĩa "nhắc app" và cách đo: REVIEW.md A5 (câu brand/tên app/logo trong lời hoặc chữ, hoặc cảnh màn hình app; ở `pre` không có trong 3s đầu).
- Giai đoạn `pre`: tính năng chỉ nói "sắp có"; hậu trường (bảng Kanban `qa/`, quyết định thiết kế) tính vào cột "Về app".
- **Tập phim tính vào cột Giải trí** (không nói app trong thân phim; thương hiệu chỉ ở con dấu cuối). Khi `SERIES: on`, 7 tập/tuần lấp phần giải trí của kênh video; cột "Về app" và "Hội thoại" đi bằng bài chữ, bài ảnh, make-reel cho store/landing và trả lời bình luận.
- Giai đoạn T0 (chưa quyết build, thử ý tưởng): 100% cột giải trí/đồng cảm về vấn đề, mỗi ý tưởng app 3–5 bài/video, đo xem hết + bình luận + lưu để chọn ý tưởng.

## Cấu trúc video ngắn 15–45s (mọi khuôn)

(Make-reel. Tập phim có cấu trúc riêng ở SERIES.md: 30–60 s, nhắm 38–46 s; hồi tưởng tập trước 0–2 s; cliffhanger bắt buộc → đen lặng 0,4 s → con dấu.)

| Đoạn | Thời gian | Làm gì |
|---|---|---|
| Hook | 0–1,5s | Frame 0 đã có chữ hook (≤8 từ) **và** hình đang chuyển động — không fade-in, không logo, không màn đen. Lời hook ≤1,5s nêu tình huống của người xem. Chữ hook **to giữa khung**: `captions.hook_style: "big"` (hoặc cảnh 1 `"text_style": "big"`) — không để chữ hook là tiêu đề nhỏ ở mép trên. |
| Bối cảnh / căng thẳng | 1,5–6s | Vì sao người xem phải ở lại: chuyện gì sắp xảy ra, câu hỏi chưa có đáp án. |
| Thân | 6–35s | Mỗi cú ≤2s (`max_shot: 2.0`), mỗi ý ≤4s. Cảnh thật có chuyển động: quay màn hình app có thao tác, footage người thật, b-roll. Ảnh tĩnh ≤30% thời lượng, card chữ ≤25%. |
| Payoff | 2–4s | Kết quả, đáp án, cú twist — phần người xem sẽ gửi cho bạn. |
| CTA | ≤2s | Một CTA theo giai đoạn (mục CTA), hoặc bỏ CTA để video lặp lại mượt (vòng lặp tăng xem hết). |

- **Độ dài**: 15–45s, ưu tiên 20–30s; Shorts ≤60s. Vượt 45s → `render.json` cờ `over_45s` (reviewer trừ điểm Hiệu quả).
- **Nhạc**: luôn có nhạc nền từ `mkt/assets/music/LIBRARY.md` (mood theo brief), `volume_db` khoảng −20, `duck: true` (nhạc nhỏ xuống khi có lời). Thiếu nhạc = A4, trừ khuôn V8 giữ âm gốc.
- **Phụ đề**: kiểu CapCut — cụm 2–3 từ (`captions.max_words: 3`), chữ to, viền, từ khoá tô màu `highlight` theo BRAND, đặt giữa khung (`pos: center`) hoặc theo brief; không phụ đề cả câu dài. Chữ tiêu đề cảnh (`text`) ≤2 dòng ở trên; chữ cần to (hook, số đếm ngược quiz, đáp án) → cảnh ghi `"text_style": "big"` (to ~1,6× phụ đề, giữa khung), `"text_pos": "top|center|bottom"`, `"text_size": <px>` (vd số đếm `360`); máy tự xuống dòng cân, không để từ 1 ký tự ("A") treo cuối dòng.
- **Giọng**: engine `auto` (Gemini → Chirp 3 HD → FPT → ElevenLabs → edge dự phòng), chọn **chung cả reel**; người kể theo dòng `GIỌNG:` của STATE (nguồn duy nhất, hơn STRATEGY); nhiều vai (V1, V10, series) → giọng theo cảnh qua map `voices` của reel + `voice.role` từng cảnh (mục Series & nhân vật); tốc độ `rate: 1.0` (không tăng tốc). edge-tts chỉ khi điều phối chấp nhận (REVIEW.md A2).
- **3 biến thể hook** mỗi video (`hooks` trong `reel.json`, dựng bằng `make-reel.py --hook-variants` → `out-h2.mp4`, `out-h3.mp4`). Biến thể khác nhau cả **hình** frame 0 khi được: `hooks[i]` ghi `src` (+ `in`/`out`/`fit`/`zoom`, `text_pos`/`text_size`/`text_style`) → cảnh 1 riêng, phần sau dùng lại.
- **B-roll khớp nghĩa**: mỗi cú khớp nghĩa lời/chữ cảnh đó (ngày/đêm, nơi chốn, hành động), không chỉ gần từ khoá; không tiền nước ngoài khi nói VND/KRW, không biển/chữ Latin hay người rõ phương Tây làm nhân vật VN/KR (trừ khi đúng bối cảnh); frame 0/cover không trùng clip frame 0 của video trước cùng app trong 30 ngày, một clip b-roll ≤2 video/tuần; màn app đọc được trên điện thoại, crop bỏ dữ liệu demo/QA (REVIEW.md S1–S5).
- **Ảnh app**: ảnh chụp màn hình thật từ `qa/evidence/screens/` (đã có dữ liệu demo), cắt đúng vùng đang nói, luôn có chuyển động (zoom/pan); không dùng màn rỗng. Ưu tiên quay màn hình (`screenrec.sh`) hơn ảnh.
- Phim đinh lemo-opuscar (`L-xxx`, trước 0.5.0 là `F-xxx`): không dùng cho TikTok/Reels/Shorts/kênh video chính (toàn hình dựng, dính A8 `no_real_footage`); chỉ cho blog/landing/store khi strategist ghi trong CALENDAR. (Tập phim `F-xxx` của chế độ series là thứ khác: dựng bằng engine `mkt/bin/series/`, chấm thang tập phim, không áp A8.)

## 10 khuôn video V1–V10 (thay "phong cách xoay vòng" cũ)

Khi `SERIES: on`: V1–V9 chỉ còn cho make-reel ngoài MXH (store, landing, website, quay màn hình app); V10 nhường cho tập phim (mục V10 dưới). Tập phim không ghi `videos/STYLE.md` và không tính luật xoay khuôn.

Luật xoay: **không quá 2 video liên tiếp cùng khuôn**, **không khuôn nào >40% số video trong tuần** (đếm `videos/STYLE.md`). Analyst giết/nhân bản khuôn sau mỗi 10 video (WEEKLY_REPORT). Ví dụ dưới dùng hai app mẫu: **Vào Ca** (VN, chấm công ca cho quán nhỏ — chủ quán + nhân viên part-time) và **Geomsu** (KR, luyện JLPT cho người Hàn). Ví dụ chỉ minh hoạ cách dựng; tính năng nêu trong video thật phải `merged` (hoặc "sắp có" ở `pre`).

Nguồn hình ghi theo đúng cú pháp shot list của brief: `screenrec` (quay màn hình app thật), `footage:<file>` (clip người thật trong `mkt/footage/INBOX/`), `broll:<từ khoá>` (Pexels/Pixabay qua `broll.py`), `screen:<ảnh>` (ảnh chụp app), `card` (chữ trên nền màu).

### V1 — Chuyện tin nhắn
- **Là gì**: đoạn chat chủ–nhân viên / bạn bè hiện từng tin trên cảnh thật, kết bằng một cú twist ai cũng từng gặp. Người xem tự thấy mình → tag người kia.
- **Cảnh**: 0–1,5s cảnh thật + tin đầu (chính là hook) · 1,5–15s mỗi tin một cú 1–2s, đổi góc b-roll mỗi tin, lời đọc thì thầm hoặc chỉ nhạc · 15–20s tin twist (dừng 1,5s cho đọc) · cuối ≤2s câu chốt.
- **Nguồn**: `broll`/`footage` đúng bối cảnh (quầy quán, bàn học) > `screenrec`. Tin nhắn là chữ `text` của từng cảnh, bong bóng trung tính — **không giả giao diện Zalo/Messenger/KakaoTalk**.
- **Giọng**: có đọc lời thì mỗi tin một vai — cảnh ghi `"voice": {"role": "<vai>"}` (vd `chu`, `nhanvien`), giọng từng vai trong map `voices` của reel (cú pháp: mục Series & nhân vật).
- **VN**: hook "Chị ơi em tới rồi nha (6:58)" → "Sổ ghi em 7:12 đó em" → "Em có chụp hình lúc 6:58 nè chị" → "Ừ thôi lần này chị bỏ qua" → chữ chốt "Ai làm ca rồi mới hiểu". `launch/live`: thêm 2s quay màn hình bấm vào ca hiện giờ thật.
- **KR**: "시험 어땠어?" → "청해는 괜찮았는데 독해에서 한자가 하나도 안 읽혔어" → "단어장 매일 봤잖아" → "뜻만 외우고 읽는 법은 안 외웠지…" → chữ chốt "나만 이런 거 아니죠?"

### V2 — POV trên cảnh thật
- **Là gì**: "POV: <vai> lúc <khoảnh khắc>" trên footage/b-roll thật, lời kể như người trong cuộc, có nhịp tăng dần.
- **Cảnh**: 0–1,5s chữ POV + cảnh đang hành động · 1,5–20s 6–10 cú ≤2s theo diễn biến · 20–25s cao trào/đồng cảm · `launch/live` có thể kết bằng 2–3s app giải quyết.
- **Nguồn**: `footage` > `broll` > `screenrec`.
- **VN**: "POV: 6:59, còn 1 phút là trễ ca" — gửi xe vội, đẩy cửa quán, đồng hồ treo tường, chị chủ ngẩng lên nhìn; lời: "Một phút thôi mà cả tháng bị nhắc."
- **KR**: "POV: JLPT 3일 전인데 한자 파트 아직 안 봄" — 책상 위 단어장, 형광펜, 새벽 시계, 한숨; 말: "괜찮아, 아직 72시간 있어."

### V3 — Trả lời bình luận
- **Là gì**: một bình luận **thật** trên kênh mình (từ `mkt/creative/COMMENTS.md`) làm chữ mở đầu, trả lời bằng cảnh thật/demo. Khi đăng TikTok dùng tính năng trả lời bình luận bằng video nếu có. Không bịa bình luận.
- **Cảnh**: 0–1,5s bình luận nguyên văn chữ to trên cảnh · 1,5–25s trả lời, mỗi ý ≤4s (2 cú) · cuối "còn câu nào, để dưới bình luận".
- **Nguồn**: `screenrec`/`footage` cho phần trả lời; handle người bình luận che hoặc để nền tảng tự hiển thị.
- **VN**: bình luận "Quán 3 người thì cần gì app, ghi sổ là được" → 3 cú sổ chấm công thật bị gạch xoá, cộng giờ bằng máy tính cầm tay → "Ghi sổ được, cho tới ngày tính lương."
- **KR**: "N3 독학으로 진짜 돼요?" → 기출 1회분, 매일 10문제, 틀린 것만 다시 → "돼요. 대신 이 순서로요."

### V4 — Đố / quiz
- **Là gì**: 3–5 câu đố ngắn, đếm ngược 3s, đáp án, "được mấy câu?" — kéo bình luận và xem lại.
- **Cảnh**: 0–1,5s câu đố khó nhất trước ("Đọc được không?") · mỗi câu: đề 1s + đếm ngược 3s + đáp án 1,5s (cảnh nền đổi mỗi câu) · cuối "Được mấy câu? Ghi số dưới bình luận".
- **Nguồn**: đề đặt bằng `text` trên `broll`/`screenrec` (màn quiz của app quay thật) — tránh dựng cả clip bằng `card` (card ≤25%, A9).
- **VN**: "Ca 7h–15h, nghỉ trưa 30 phút, tới trễ 12 phút. Tính lương mấy tiếng?" → đếm 3s → "7 tiếng 18 phút" (kèm phép tính 1 dòng).
- **KR**: "이 한자 읽을 수 있어요? 約束" → 3초 → "やくそく (약속)"; "〜わけにはいかない 뜻은?" → "~할 수는 없다".

### V5 — Danh sách đáng lưu
- **Là gì**: 3 mẹo / 3 câu / 3 sai lầm — giá trị đủ để bấm lưu. Mỗi ý ≤4s.
- **Cảnh**: 0–1,5s "3 … mà ai cũng …" + cảnh ý số 1 · mỗi ý: số to + 2 cú ≤2s + 1 câu lời · cuối "Lưu lại kẻo quên".
- **Nguồn**: `broll`/`footage` minh hoạ từng ý > `screenrec`.
- **VN**: "3 lỗi chấm công làm quán mất tiền mà không biết": làm tròn giờ, không ghi giờ nghỉ, đổi ca bằng miệng.
- **KR**: "N3 청해에 자주 나오는 표현 3개": 〜ことになった · 〜てもらえる? · 〜わけじゃない (mỗi câu có nghĩa + 1 tình huống).

### V6 — Khoảnh khắc ăn tiền
- **Là gì**: quay màn hình app thật: một thao tác → kết quả đáng giá nhất, ≤15s. Không giải thích tính năng, chỉ cho thấy.
- **Cảnh**: 0–1,5s kết quả hoặc câu tình huống ("Cuối tháng, lương tự ra") · 1,5–12s thao tác thật (`screenrec.sh` + mobile-mcp, dữ liệu demo đẹp), zoom vào chỗ quan trọng, mỗi cú ≤2s · 12–15s kết quả + CTA.
- **Nguồn**: `screenrec` (bắt buộc) > `screen` (ảnh app, chỉ khi không quay được).
- **Giai đoạn `pre`**: không mở bằng màn app — 0–3s là tình huống (cảnh thật/b-roll + chữ, không tên app/logo), màn app xuất hiện từ giây 3 (REVIEW.md A5). Video V6 tính là video nhắc app.
- **VN**: bấm "Vào ca" → giờ ghi 6:58 → mở bảng lương cuối tháng đã tự cộng.
- **KR**: 1분 퀴즈 3문제 풀기 → 틀린 문제가 오답노트에 바로 쌓이는 화면.

### V7 — Remix trend
- **Là gì**: lấy **cấu trúc** của một `SW-xxx` đang lên (nhịp cắt, kiểu hook, kiểu chữ, kiểu kết) và thay bằng nội dung của mình. Không chép lời, hình, giọng của người khác.
- **Cảnh**: theo SW tham chiếu; brief ghi rõ "Giữ: … / Đổi: …".
- **Nguồn**: như SW gốc nhưng hình của mình. Nhạc trend có bản quyền **không** nhúng vào file — dùng bài LIBRARY cùng mood, hoặc publisher chọn âm thanh Commercial Music Library khi đăng (CHANNELS.md mục Công bố AI & nhạc).
- **VN**: trend "Những thứ chỉ dân … mới hiểu" → "Những thứ chỉ dân làm ca mới hiểu": nhóm chat ca lúc 11h đêm, xin đổi ca phút chót, nhìn bảng lương đếm từng giờ.
- **KR**: trend "~하는 사람 특징" → "JLPT 준비하는 사람 특징": 폰 언어 일본어로 바꿈, 편의점 일본 과자 성분표 읽음, 단어장 3권 시작만 함.

### V8 — Founder/team (người thật)
- **Là gì**: clip người thật do anh/nhân viên/người dùng thử quay và thả vào `mkt/footage/INBOX/` (20–40s), giữ âm gốc + phụ đề cụm từ. Đây là khuôn duy nhất được không có nhạc (A4 miễn). Cảnh footage người nói đặt `"keep_audio": true` trong `reel.json` (giữ âm gốc; `say` khi đó chỉ làm phụ đề, không đọc TTS).
- **Cảnh**: 0–1,5s câu mạnh nhất của clip đưa lên đầu · thân: cắt bỏ ngập ngừng, chia clip thành nhiều cảnh ≤2s (`in`/`out` liền nhau, `zoom` xen kẽ kiểu punch-in) để không dính A3 · cuối 1 câu hỏi cho người xem.
- **Nguồn**: `footage` (bắt buộc, ghi `footage/LOG.md`). Người trong hình phải đồng ý.
- **VN**: chủ quán thật kể "Tháng rồi tôi trả dư tiền giờ vì sổ ghi sai" (chỉ khi chuyện có thật). Ở `pre` không mở bằng "Tôi đang làm app…" (A5) — mở bằng vấn đề.
- **KR**: chỉ khi có người Hàn thật (người dùng thử/cộng tác) đồng ý quay, vd "시험장에서 제일 당황했던 순간". Không có → app KR không dùng V8 (strategist ghi trong STRATEGY).

### V9 — Trước/sau thật
- **Là gì**: cách cũ **quay thật** (sổ, bảng tính, tin nhắn) vs cách mới (quay màn hình app). Không dựng cảnh "trước" giả.
- **Cảnh**: 0–1,5s cảnh "trước" tệ nhất + chữ "Cách cũ" · 1,5–8s cách cũ 3–4 cú · 8–18s cách mới (`screenrec`) · 18–22s so sánh — con số chỉ khi đo thật trong chính video (đồng hồ bấm giờ trên màn).
- **Nguồn**: `footage`/`broll` cho "trước", `screenrec` cho "sau"; chia đôi khung khi hai bên cùng nhịp.
- **VN**: cộng công cả tháng bằng sổ + máy tính cầm tay (đồng hồ bấm giờ chạy) vs mở bảng lương đã tự tính.
- **KR**: 손으로 오답 정리하기 (공책, 형광펜) vs 앱에서 틀린 문제만 모아 다시 풀기.

### V10 — Series nhân vật

> **`SERIES: on`** → series nhân vật trên MXH là **phim nhiều tập** (SERIES.md): sổ phim `mkt/series/`, tập `F-xxx`, showrunner + director; không dựng V10 bằng make-reel. Phần dưới chỉ còn cho `SERIES` khác `on`.
- **Là gì**: một tập của series cố định (mục Series & nhân vật): cùng tên series, cùng nhân vật, cùng giọng, số tập trên frame 0 và dòng 1 caption. Mỗi tập một tình huống. Giọng nhân vật: chép map giọng của series trong STRATEGY vào `voices` của reel, mỗi cảnh có lời ghi `"voice": {"role": "<vai>"}` (cú pháp: mục Series & nhân vật).
- **Cảnh**: 0–1,5s tên series + số tập + câu tình huống · thân theo một khuôn V1–V9 bất kỳ (ghi trong brief) · cuối câu cửa miệng cố định của nhân vật.
- **Nguồn**: như khuôn gốc của tập.
- **VN**: "Chuyện làm ca #7: Bạn part-time quên bấm ra ca" — chị chủ quán (giọng nữ miền Nam, dí dỏm) + bạn part-time (giọng trẻ), kết bằng câu cửa miệng "Ca sau nhớ nha em".
- **KR**: "N3 1분 퀴즈 #12" — 같은 쌤 목소리, 같은 시작 멘트 "오늘도 1분만요", 3문제.

`videos/STYLE.md` ghi mỗi video một dòng `| ID | khuôn | SW tham chiếu | nhạc | engine giọng | ngày |` (TRACKER.md) — creative/PM đếm để xoay khuôn.

## Series & nhân vật

- **`SERIES: on` → series phim là nguồn duy nhất của nhân vật và giọng**: nhân vật, ngoại hình, trang phục khoá, câu cửa miệng ở `mkt/series/characters/<id>.md`; giọng Gemini khoá ở dòng `Giọng: gemini/<tên>` của hồ sơ (không edge-tts, không `--style` — thẻ cảm xúc inline `[…]`); tên phim, hashtag, luật drama ở `mkt/series/BIBLE.md` + `SERIES.json`. STRATEGY `## Series` chỉ trỏ về BIBLE (showrunner là chủ). Make-reel còn lại (store/landing) muốn dùng nhân vật thì chép giọng từ hồ sơ vào map `voices`, không đặt giọng mới. Các gạch đầu dòng dưới áp cho `SERIES` khác `on`.
- Mỗi app có **≥1 series có tên** + nhân vật/giọng cố định, ghi trong `mkt/STRATEGY.md` (tên series, nhân vật ≤2, tính cách 1 dòng, giọng + style TTS, câu mở/câu cửa miệng, hashtag series). Ví dụ: Vào Ca — "Chuyện làm ca #n" (chị chủ quán + bạn part-time); Geomsu — "N3 1분 퀴즈 #n" (giọng 쌤 cố định).
- **Giọng theo vai** (cú pháp `reel.json`, mục chuẩn — agent dẫn về đây): engine chọn **chung cả reel** (`auto` có thể lùi engine), nên mỗi vai ghi một tên giọng cho **từng engine** trong map `voices` của reel:
  ```json
  "voices": {"chu": {"gemini": "Kore", "chirp": "vi-VN-Chirp3-HD-Kore", "fpt": "banmai", "elevenlabs": "<id>", "edge": "vi-VN-HoaiMyNeural", "style": "nữ miền Nam, dí dỏm", "rate": 1.0}}
  ```
  Cảnh có lời ghi `"voice": {"role": "<vai>", "voice": "<tên>", "style": "<chỉ dẫn>", "rate": 1.0}` — mọi khoá tuỳ chọn; viết gọn chuỗi `"voice": "<vai>"` = `{"role": "<vai>"}`. Cảnh không ghi vai dùng người kể (`GIỌNG:` của STATE). Không có map → make-reel tự chọn giọng khác giới cho vai thứ hai (nên vẫn ghi map để giữ giọng nhân vật cố định qua các tập). `render.json`: `tts.voices` = giọng thực dùng, `tts.roles` = `{vai: giọng}` — reviewer/analyst đối chiếu ở đây. Brief ghi vai cho từng cú có lời (TRACKER.md mẫu `brief.md`).
- Series chiếm ≥1/3 số video tuần (`SERIES: on`: 100% video MXH là tập phim); số tập tăng liên tục, không đánh lại.
- Trên tài khoản VN dùng chung (CHANNELS.md), series là cách người xem nhận ra app: dòng 1 caption = tên series + số tập; hashtag series riêng từng app.
- Nhân vật hư cấu được phép (giải trí), nhưng không giả làm người dùng thật, không lời chứng thực ("tôi dùng app này và…") từ nhân vật.

## Hook (3 giây đầu / dòng đầu)

- **3 biến thể mỗi video**, khác nhau thật: tình huống / câu hỏi / con số / phản đề — không phải 3 cách nói một câu. Chọn 1 cho `out.mp4`, 2 cái còn lại thành `out-h2`, `out-h3` (đăng kênh phụ), ghi `hooks.md`.
- Frame 0 có chữ (≤8 từ) + hình động. Lời hook ≤1,5s.
- Hook nêu **người xem** (nghề, tình huống), **con số có nguồn**, hoặc **câu họ đã tự hỏi**. Không mở bằng tên app, logo, "Xin chào", "Hôm nay", "Giới thiệu…", "Bạn có biết…".
- Lấy cảm hứng từ `mkt/creative/HOOKS.md` + SWIPE (hook nào đã thắng theo METRICS ưu tiên dùng lại công thức, không lặp đúng câu trong 30 ngày).
- VN: xưng hô theo nhóm (anh em thợ, các mẹ, chủ quán, bạn); KR: 해요체 mặc định (반말 chỉ khi STRATEGY ghi kênh dùng 반말); global: "you", trực tiếp, không "we are excited".

**10 công thức hook — vi**

| # | Công thức | Ví dụ |
|---|---|---|
| 1 | `<việc làm đúng> mà vẫn <kết quả oan>?` | "Tới sớm mà vẫn bị ghi trễ?" |
| 2 | `POV: <vai> lúc <khoảnh khắc>` | "POV: 6:59, còn 1 phút là trễ ca" |
| 3 | `<nhóm người> ơi, <lệnh ngắn>` | "Chủ quán ơi, coi cái này" |
| 4 | `Cái sai <nhóm> nào cũng mắc: <X>` | "Cái sai quán nào cũng mắc: làm tròn giờ" |
| 5 | `<niềm tin phổ biến> — sai.` (phản đề) | "Quán nhỏ ghi sổ là đủ — sai." |
| 6 | `<n> giây: bạn trả lời được không?` | "10 giây: tính lương ca này giúp mình" |
| 7 | Câu thoại đời thường nghe lén | "“Em tưởng hôm nay em nghỉ mà chị?”" |
| 8 | `Đừng <hành động quen> trước khi xem cái này` | "Đừng trả lương tháng này trước khi xem cái này" |
| 9 | `Thứ <nhóm> không ai nói với bạn` | "Thứ không ai nói khi bạn mở quán" |
| 10 | `Tôi đã thử <X> <n> ngày` (chỉ khi có thật) | "Tôi thử chấm công bằng sổ đúng 30 ngày" |

**10 công thức hook — ko**

| # | Công thức | Ví dụ |
|---|---|---|
| 1 | `이거 읽을 수 있어요? <단어>` | "이거 읽을 수 있어요? 約束" |
| 2 | `POV: <상황>` | "POV: JLPT 3일 전인데 한자 0개" |
| 3 | `<대상>라면 이거 꼭 알아야 돼요` | "N3 준비생이라면 이거 꼭 알아야 돼요" |
| 4 | `이거 틀리면 <레벨> 아직이에요` | "이거 틀리면 N3 아직이에요" |
| 5 | `다들 <방법>으로 하는데, 그래서 <결과>` (반대 주장) | "다들 단어장으로 외우는데, 그래서 까먹어요" |
| 6 | `<n>초 안에 맞혀 보세요` | "3초 안에 맞혀 보세요" |
| 7 | `<목표> 준비하면서 제일 후회한 것` | "JLPT 준비하면서 제일 후회한 것" |
| 8 | `일본 사람은 절대 이렇게 말 안 해요` | "일본 사람은 이 상황에서 이렇게 말 안 해요" |
| 9 | `<사람> 특징` (공감형) | "독학으로 N3 준비하는 사람 특징" |
| 10 | `하루 <n>분, <기간> 해 봤더니` (실제 있을 때만) | "하루 10분, 3주 해 봤더니" |

## Cụm "văn AI" cấm (reviewer A10, localizer, writer)

Cấm trong lời đọc (`say`), chữ trên hình (`text`, `hooks`), caption, bài chữ, tin KOC — và lời thoại, chữ trên hình (SCRIPT §3–§4), caption của tập phim (localizer L1/L2; tập phim không chấm A10 nhưng localizer vẫn diệt các cụm này). Ngoại lệ duy nhất: trích nguyên văn bình luận thật (V3) hoặc lời người thật trong footage (V8). Dùng nghĩa sát thay thế ("giúp quán tính lương đúng" thay "giải pháp tối ưu"). Reviewer/analyst thấy mẫu mới lặp lại → thêm vào bảng (ghi ngày).

| vi | ko | en | ja |
|---|---|---|---|
| giải pháp (toàn diện/thông minh) | 솔루션 | game-changer | ソリューション |
| tối ưu / tối ưu hoá | 최적화 | seamless / seamlessly | 最適化 / 最適な |
| trải nghiệm liền mạch | 혁신적인 | unlock (your potential…) | シームレスな体験 |
| nâng tầm | ~하는 것이 중요합니다 | elevate | 〜することが重要です |
| đột phá / cách mạng hoá | 획기적인 | revolutionize | 革新的な / 画期的な |
| hãy cùng (… khám phá) | 함께 알아볼까요? | let's dive in / dive into | さあ、一緒に見ていきましょう |
| đừng bỏ lỡ | 놓치지 마세요 | don't miss out | お見逃しなく / 見逃せない |
| trong thời đại số / thời đại 4.0 | 지금 바로 시작하세요 | in today's fast-paced world | 現代社会において / 今すぐ始めましょう |
| không chỉ … mà còn … | ~를 경험해 보세요 | it's not just X, it's Y | 〜だけでなく〜も / 〜を体験してください |
| dễ dàng hơn bao giờ hết | 원활한 | effortless / effortlessly | これまで以上に簡単に |
| một cách hiệu quả / hiệu quả vượt trội | 효율적으로 / 극대화 | boost your productivity | 効率的に / 生産性を最大化 |
| tiết kiệm thời gian và công sức | 한 단계 업그레이드 | take it to the next level | 次のレベルへ / ワンランク上の |
| người bạn đồng hành / trợ thủ đắc lực | 새로운 차원의 | your ultimate companion | 頼れるパートナー / 新たな次元の |
| hành trình (… của bạn) | 여정 | embark on a journey | 〜への旅 / 旅路 |
| chìa khoá (thành công) | 스마트하게 | the key to success | 成功への鍵 / スマートに |
| mang đến cho bạn | ~에 대해 알아보겠습니다 | harness the power of | 〜についてご紹介します / 〜の力を活用 |
| thay đổi cuộc chơi | 게임 체인저 | cutting-edge | ゲームチェンジャー / 最先端の |
| Xin chào các bạn, hôm nay mình sẽ… | 안녕하세요 여러분, 오늘은… | Hey guys, today I'm going to… | みなさん、こんにちは！今日は… |
| Bạn có biết…? (mở đầu) | 알고 계셨나요? (첫 문장) | Did you know…? (opener) | ご存知ですか？（冒頭） |
| bọn mình đang làm app… (ở đầu) | 저희가 만든 앱… / 저희 앱은 (첫 3초) | we're building an app… (opener) | 私たちが開発したアプリ…（冒頭3秒） |
| bọn mình đã đọc <n> review | AI가 쓴 초안 / AI가 만든 (자기 소개) | we're excited to announce | 〜をお知らせできることを嬉しく思います |
| sứ mệnh / tầm nhìn | ~에 있어서 (번역투) | leverage / streamline | 〜において（翻訳調）/ 〜を可能にします |
| vô cùng tiện lợi | ~를 통해 ~할 수 있습니다 (번역투) | look no further | 〜を通じて〜することができます（翻訳調） |
| đáp ứng mọi nhu cầu | 다양한 기능을 제공합니다 | whether you're a … or a … | 多彩な機能を提供します / あらゆるニーズに応える |
| hãy để <app> lo | 완벽한 | say goodbye to … | 完璧な / 〜にさよならしましょう |

## Luật hình ảnh

- **Không badge phủ khung** (A1): không "MOCKUP", "DỰNG LẠI", "ảnh minh hoạ", "demo", "개발 중 화면", "예시 상황이에요", "sample"… trên hình. Cần công bố thì công bố đúng chỗ: caption + cờ nền tảng (CHANNELS.md mục Công bố AI).
- Thứ tự ưu tiên nguồn hình: **quay màn hình app thật** (`screenrec`) > **footage người thật** (`footage/INBOX`) > **b-roll có giấy phép** (`broll.py`, ghi `assets/SOURCES.md`) > ảnh chụp app thật (mockup designer chỉ khi app chưa có màn đó) > card. Cảnh đời thường (người, quán, phố, tiền) thì footage thật INBOX > b-roll **châu Á đúng nước** (thêm từ khoá nước: "vietnam"/"korea"); b-roll phương Tây chỉ khi hình không lộ người/chữ/tiền (REVIEW.md S2).
- Mockup chỉ khi app chưa có màn đó; không đặt nhãn trên hình; caption thêm một câu "giao diện đang hoàn thiện".
- Cấm dựng ảnh giả giao diện app khác/đối thủ, giả giao diện Zalo/Messenger/KakaoTalk, giả bình luận, giả số view/đánh giá.
- Mỗi video ≥1 cảnh nguồn video thật (A8); ảnh tĩnh ≤30% (A3); card chữ ≤25% (A9).
- Cover: theo kiểu cover series trong STRATEGY (chữ to, nhận diện series — designer làm, hoặc frame 0 khi cảnh 1 dùng `text_style: "big"`), không phải frame 0 chỉ có mảnh phụ đề; không badge.

## Bài chữ (Threads / X / Facebook / LinkedIn)

- **Giọng một người** (nhân vật của series hoặc founder), không giọng brand, không "bọn mình đọc n review", không "chúng tôi tự hào".
- **Dòng 1 là tình huống hoặc ý kiến** khiến người đọc muốn trả lời (đồng ý/cãi/kể chuyện của họ); kết bằng câu hỏi mở thật, không "bạn nghĩ sao?" chung chung.
- Giai đoạn `pre`: ≤1/4 bài chữ trong tuần nhắc app; nhắc thì ở cuối, một câu.
- Không cụm "văn AI" (bảng trên); câu ngắn, văn nói; mỗi bài một ý.
- Qua localizer trước reviewer (ghi mục `## Loc` cuối file bài — TRACKER.md).

Khuôn bài chữ (xoay vòng, không quá 30%/tuần cùng khuôn):

1. **Nỗi đau cụ thể** — "Bạn mất X phút mỗi ngày để…?" → chốt bằng cách làm khác (app là một trong các cách).
2. **Sai lầm thường gặp** — "3 sai lầm khi …" (chỉ dùng số có nguồn, không thì bỏ số).
3. **Mẹo làm được ngay** — một thao tác làm được ngay, không cần app.
4. **Ý kiến gây tranh luận** — một quan điểm thật của nhân vật/founder, kèm lý do.
5. **Hậu trường** — bảng Kanban `qa/`, quyết định thiết kế (từ `qa/DESIGN_REVIEW.md`), con số tuần ("Tuần 2: 37 người dùng thử, 12 góp ý, 5 đã làm").
6. **Hỏi ý** — "Bạn muốn nút này ở đâu?" (2 mockup) — tạo reply, lấy feedback thật.
7. **So sánh cách làm** — thủ công vs bảng tính vs app (không nêu tên đối thủ).
8. **Câu chuyện người dùng** — chỉ khi có người thật đồng ý, trích đúng lời; không bịa.
9. **Thông báo ra mắt / cập nhật** — "Có gì mới" từ `RELEASE_NOTES` viết lại thành lợi ích.

## CTA theo giai đoạn

- `pre`: vào nhóm dùng thử (link nhóm Zalo/FB/Discord), bình luận "tôi" để được mời TestFlight, theo dõi để xem ngày ra.
- `launch`: tải app (link store + UTM ở bình luận đầu/bio), đánh giá 5 sao nếu thấy hữu ích.
- `live`: xem video tiếp, lưu bài, chia sẻ cho đồng nghiệp, gửi góp ý.
- Mỗi bài **một** CTA.

## Bài blog SEO/GEO (writer, 800–1.500 từ)

Tiêu đề = câu người dùng tìm ("cách chụp ảnh có toạ độ và giờ trên Android"); mở bài trả lời thẳng trong 2 câu; H2 theo từng bước/câu hỏi phụ; một bảng so sánh; FAQ 4–6 câu (schema FAQPage); đoạn "app này dành cho ai / không dành cho ai"; link store. Trang "app là gì" của website: tên app + một câu việc nó làm + 3 nhóm người dùng + 5 tính năng + giá + link store + ảnh — đây là trang AI (ChatGPT/Gemini) đọc để gợi ý app.

## Chuỗi tin Zalo OA / email sau cài

Ngày 0: cảm ơn + 1 việc làm ngay · Ngày 2: tính năng đáng tiền nhất · Ngày 5: hỏi "có vướng gì không?" (trả lời thẳng vào OA) · Ngày 10: xin đánh giá nếu đã dùng ≥3 lần · Mỗi bản cập nhật: "có gì mới". Mỗi tin ≤3 câu, một nút.
