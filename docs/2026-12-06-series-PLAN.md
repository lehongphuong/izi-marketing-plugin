# PLAN — Phim manga nhiều tập thay video make-reel (izi-marketing 0.5.0)

Ngày 2026-12-06 · thay hướng video của SPEC 2026-12-05 §2 · trạng thái: **chờ anh duyệt**

## 1. Những gì anh đã chốt
| # | Quyết định |
|---|---|
| 1 | Bỏ video make-reel (quay màn hình + b-roll + chữ) làm video chính, vì nhìn quảng cáo lộ liễu. Video chính = **phim manga lồng tiếng nhiều tập**, dựng bằng code theo lemo-opuscar. |
| 2 | Có cốt truyện nối tiếp. Mỗi tập vẫn hài/dễ thương, thêm **khung drama kiểu phim ngắn**: phản diện, bí mật, cuối tập dừng đúng chỗ căng. |
| 3 | Có **sổ phim** để giữ nhân vật không đổi giữa các tập. Nhân vật mới phải được tạo hồ sơ và vẽ kho hình trước rồi mới dùng. |
| 4 | Hình vẽ bằng **Gemini image theo cách kho hình**: vẽ kho nhân vật một lần, mỗi tập ghép bằng code, thêm ≤3 hình mới. Vẽ hoàn toàn bằng code thì bị chê xấu. |
| 5 | Giọng: Gemini TTS, không dùng Microsoft/edge-tts. Mỗi nhân vật một giọng cố định. |
| 6 | Nhịp **1 tập/ngày/app**, xem lại sau 1 tuần rồi mới quyết tăng. |
| 7 | Chia model: model mạnh viết kịch bản và cốt truyện, model rẻ hơn dựng video. |
| 8 | Geomsu cũng làm phim theo cách này. |
| 9 | Tiền ảnh Gemini anh cho chi thoải mái (vẫn ghi từng lần gọi). Mọi khoản chi khác vẫn qua G5. |

## 2. Hiện trạng (tối 2026-12-06)
**Vào Ca: "Chuyện làm ca", Mùa 1 có 14 tập. Đã xong 6 tập** (`apps/vao-ca/mkt/videos/F-001…F-006`):

| Tập | Tên | Dài | Chi phí riêng tập |
|---|---|---|---|
| 1 | Sổ không biết nói dối | 38 s | ≈ ₫42.000 (vẽ mới hết, trước khi có kho) |
| 2 | Một ca | 40 s | ≈ ₫6.600 |
| 3 | Người mới biết đếm | 45 s | ≈ ₫7.600 |
| 4 | Mèo tên Công | 46 s | ≈ ₫6.100 |
| 5 | Ca đôi | 45 s | ≈ ₫3.100 |
| 6 | Mưa chiều | 45 s | ≈ ₫1.900 |

**Sổ phim** `apps/vao-ca/mkt/series/`:
- `BIBLE.md`: luật phim, có §3b luật drama.
- `SEASON-1.md`: dàn 14 tập kèm cliffhanger. Bản cũ ở `archive/`.
- `CONTINUITY.md`: sự thật đã xảy ra, các tập sau không được nói ngược.
- `characters/`: 7 hồ sơ (Thu, Minh, Vy, mèo Công, chú Tư, ông Khang, Thu 19 tuổi).
- `library/`: khoảng 100 hình (cả nhân vật và bối cảnh) kèm `INDEX.md`, cùng công cụ `batch.py` (Batch API, giá 50%) và `cutout.py`.
- `COST.md`: ghi mọi lần gọi.

**Chi tiêu Gemini thật:**
- Số dư trước khi làm kho: ₫107.721. Anh nạp thêm ₫200.000.
- Kho hình cộng Tập 2–6 tốn khoảng **₫165.000** (≈ $6,5). Trong đó khoảng ₫50.600 đã đối chiếu số dư AI Studio, phần còn lại ước theo đơn giá.
- Khoảng ₫140.000 trong số đó là vẽ nhân vật một lần, dùng cho cả mùa.
- Số dư ước còn khoảng **₫140.000** (₫257.132 lúc trước Tập 3, trừ khoảng ₫114.000). Sẽ đối chiếu lại trên AI Studio.

**Đang dở:**
- Khoảng 13 câu ở Tập 5–6 phải đọc bằng model TTS phụ, vì model chính giới hạn 100 câu/ngày và hôm nay đã hết. Khi hạn mức mở lại (khoảng 07/12 15:00) sẽ đọc lại 13 câu này rồi dựng lại.
- Hồ sơ chú Tư sửa thành "tóc bạc rất ngắn" cho khớp hình đã vẽ.
- Các video make-reel cũ V-004…V-008 **bỏ** (đã ghi STATE, không render).

## 3. Quy trình mỗi tuần và mỗi ngày
```
Chủ nhật  showrunner (Opus, effort cao)
  → viết kịch bản 7 tập của tuần (SCRIPT.md từng tập)
  → nếu có nhân vật mới: casting + kho hình qua Batch, xong trước khi dựng
  → (tuần 1–2) anh duyệt dàn tuần; từ tuần 3: CEO duyệt, anh chỉ xem báo cáo

Mỗi ngày (trước giờ đăng ≥1 ngày, luôn giữ đệm ≥2 tập đã duyệt)
  director (Sonnet)  dựng tập từ SCRIPT + kho → mp4, contact, srt, caption
  localizer (Opus)   soát thoại như người bản xứ (đã có, giữ nguyên)
  reviewer           chấm theo thang tập phim (mục 5); trượt → director sửa
  anh duyệt (chỉ tuần đầu) → publisher (Haiku) đăng theo khung giờ
  analyst            đo theo từng tập (mục 7), cuối tuần báo cáo
```
- Hai app, hoặc hai tập cùng app, **dựng song song** được: mỗi tập dùng file job riêng (`JOBS=… BATCH_STATE=…`), ghi `SERIES-NOTES.md` trong thư mục tập, điều phối gộp vào sổ phim. Hôm nay đã chạy thử cách này 3 lần, không xung đột.
- Tốc độ đo được: **25–45 phút một tập** không có nhân vật mới; khoảng 60 phút nếu có casting.

## 4. Chia model và chi phí
| Việc | Agent | Model | Lý do |
|---|---|---|---|
| Cốt truyện mùa, kịch bản tuần, casting, giữ continuity | **showrunner** (mới) | Opus · effort cao | Quyết định độ cuốn hút, làm 1 lần/tuần |
| Soát lời thoại bản xứ | localizer | Opus | Thoại sai là mất người xem ngay |
| Dựng tập (ghép kho, chữ, giọng, mix) | **director** (mới) | Sonnet · effort vừa | Làm theo SCRIPT, kỹ thuật lặp lại |
| Chấm tập | reviewer | Sonnet cho bản hằng ngày, Opus khi đóng tuần | Tiết kiệm hạn mức |
| Đăng, kiểm bài đã lên | publisher | **Haiku** | Thao tác đơn giản |
| Số liệu tuần | analyst | Sonnet | giữ nguyên |

**Gemini mỗi tập:** khoảng ₫2.000–8.000 (≤3 hình mới cộng 20–25 câu TTS).
- 8 tập còn lại của Mùa 1 cộng nhân vật phụ (ba nhân viên còn lại, trang phục Tết): ước **₫50.000–70.000**, đủ trong số dư hiện có.
- Geomsu cần kho riêng một lần, khoảng ₫60.000–80.000. **Có thể phải nạp thêm khoảng ₫100.000** khi làm Geomsu.

**Hạn mức TTS:** model chính cho 100 câu/ngày trên mỗi khoá.
- Một tập dùng 20–30 câu, tính cả đọc lại. Hai app mỗi ngày vẫn dưới 100 câu.
- Không dựng hơn 2 tập cùng ngày trên một khoá.
- Hết hạn mức thì chờ hạn mức mở lại, không trộn model phụ vào tập sắp đăng, trừ khi đó là tập đệm.

**Hạn mức Claude:** showrunner chạy 1 lần/tuần; dựng 1 tập mỗi ngày. Sau tuần đầu sẽ đo và ghi % hạn mức tuần cho từng tập vào METRICS.

## 5. Plugin izi-marketing 0.5.0: thay đổi gì
| Phần | Nội dung |
|---|---|
| `agents/showrunner.md` (mới) | Viết mùa và tuần. Casting nhân vật mới (hồ sơ, giọng, kho hình qua Batch). Giữ `CONTINUITY`. Luật drama: hook 2 s, cliffhanger bắt buộc, mỗi tập tự đứng được, khoảng 70% hài / 30% drama, không bạo lực, không sến, phản diện thua vì bằng chứng. Không nêu tên app trong thoại. |
| `agents/director.md` (mới) | Dựng một tập từ `SCRIPT.md` bằng engine mẫu. Bù lỗi hình bằng code. Kiểm Whisper và readcheck, xem contact sheet bằng mắt. Ghi `SERIES-NOTES.md`. |
| `scripts/series/` (mới) | Đóng gói engine đã chạy ở F-006: `film.js`, `kit.js`, `build.sh`, `mix.py`, `prep.py` (có `--noacc`), `stt.py`, `cues.py`, công cụ kho (`batch.py` có `JOBS`/`BATCH_STATE`, `cutout.py`, `prompts.py`), script gộp `SERIES-NOTES`. Có test như `scripts/video/tests`. |
| `skills/mkt-playbook/SERIES.md` (mới) | Cấu trúc `mkt/series/`, khuôn hồ sơ nhân vật, khuôn SCRIPT, bài học vẽ ảnh (ref chỉ có chính nhân vật đó; ghi rõ "MANGA INK, NOT a photograph"; mỗi hình sinh lại tối đa 2 lần), luật chi tiền ảnh. |
| `REVIEW.md` | Thang chấm tập phim: Hook 2 s (20), Hài/cảm xúc của tập (20), Cliffhanger (20), Nhất quán nhân vật + continuity (20), Không quảng cáo lộ liễu + đúng luật (20); ngưỡng 80. Trượt cứng khi nhân vật sai ngoại hình, nói ngược CONTINUITY, chữ sai dấu, hoặc thoại nêu tên app. |
| `skills/mkt/SKILL.md` | Chế độ series: tick hằng ngày giữ đệm ≥2 tập; Chủ nhật gọi showrunner. Video make-reel chỉ còn cho store/landing/khi cần quay màn hình app. |
| `skills/mkt-setup` | Lệnh `series init`: tạo `mkt/series/`, chép engine, dựng kho đầu tiên, chọn giọng. |
| `tts.py` | Sửa lỗi `--style` bị đọc thành lời. Dùng thẻ inline (`[laughing]`, `[whispering]`). Cho chọn model TTS và **cấm tự lùi sang model phụ** với tập sắp đăng. |
| `publisher.md` | Tiêu đề `Chuyện làm ca #n: <câu hook>`, hashtag series, playlist/series trên YouTube và TikTok. Link store để ở bình luận đầu và bio, không đưa vào phim. |
| `analyst.md` | Số liệu theo tập (mục 7). |
| izi-company `PIPELINE.md` | CEO duyệt dàn tuần từ tuần 3. Chi tiền ảnh Gemini dưới mức trần tháng không cần G5. |

Thực hiện theo cách cũ: 4 gói song song trên worktree riêng, không file nào trùng nhau (A engine + test, B agents mới, C playbook + review, D điều phối/setup/publisher/analyst + phiên bản), rồi soát chéo, PR, cài lên máy. Ước nửa ngày. Tuần đầu có sẵn 6 tập đệm nên việc làm plugin **không làm chậm lịch đăng**.

## 6. Lịch đăng Vào Ca tuần đầu
Theo `CHANNELS.md` (tài khoản chung VN @izisoft.official):
- TikTok 12:00;
- Instagram Reels và YouTube Shorts 19:00;
- Facebook Reels 19:30.

| Ngày | Tập | Ghi chú |
|---|---|---|
| CN 07/12 | 1 Sổ không biết nói dối | |
| T2 08/12 | 2 Một ca | |
| T3 09/12 | 3 Người mới biết đếm | ngày ra mắt app: link store ở bình luận đầu |
| T4 10/12 | 4 Mèo tên Công | |
| T5 11/12 | 5 Ca đôi | đọc lại giọng trước khi đăng |
| T6 12/12 | 6 Mưa chiều | đọc lại giọng trước khi đăng |
| T7 13/12 | 7 Đổi ca | dựng bằng plugin 0.5.0 (bản chạy thật đầu tiên) |
| CN 14/12 | 8 Một ngày làm chủ | **họp xem lại tuần 1** |

Tuần đầu anh duyệt từng tập trước khi đăng. Tập 1–6 đã sẵn, anh có thể duyệt một lượt.

## 7. Đo gì và xem lại sau 1 tuần (14/12)
- **Mỗi tập:**
  - % người xem còn ở lại sau 2 s và 3 s;
  - thời gian xem trung bình và % xem hết;
  - **% người xem tới khung cliffhanger**;
  - số follow mới trong 48 giờ;
  - lượt lưu, chia sẻ, bình luận trên 1.000 view;
  - số bình luận hỏi "tập sau";
  - lượt bấm link store theo UTM.
- **Mốc để quyết:**
  - Xem hết ≥35% và follow tăng đều → giữ hướng, cân nhắc 2 tập/ngày hoặc làm thêm bản phát lại theo cụm.
  - Xem hết <20% → showrunner đổi nhịp mở đầu, rút còn khoảng 35 s.
  - Có tập vượt trội → làm thêm tập phụ cho nhân vật đó.
- Quyết Mùa 2 khi đăng tới khoảng tập 10.

## 8. Geomsu
**Ý tưởng đề xuất "N3 합격 일지":** một nhân viên văn phòng Hàn Quốc ôn thi JLPT N3 cùng một "쌤" khó tính. Mỗi tập lồng 1–2 từ N3 vào tình huống công sở; tuyến drama là kỳ thi tháng 7 và một đồng nghiệp đối thủ. Giọng Gemini: nữ Kore, nam chọn khi casting. Thoại tiếng Hàn và từ tiếng Nhật qua localizer.

**Vướng kênh:** Geomsu chưa có kênh tiếng Hàn. Không tạo được YouTube con, đây là việc anh phải làm tay (H-016), và không được đăng lên kênh chung tiếng Việt.

Đề xuất: làm sổ phim, kho hình và **3 tập đệm** trước, đăng khi có kênh. Chưa có người Hàn/Nhật thật soát bản cuối thì vẫn để cờ `needs_human` (giống V-013).

## 9. Cần anh chốt
1. Duyệt plan này để làm plugin 0.5.0.
2. Lịch đăng mục 6: bắt đầu đăng Tập 1 vào **CN 07/12**? Anh duyệt Tập 1–6 một lượt hay từng ngày?
3. Giữ tên phim **"Chuyện làm ca"**?
4. Geomsu: làm 3 tập đệm chờ kênh, hay chờ có kênh rồi mới làm?
5. Từ tuần 3 CEO duyệt dàn tuần và anh chỉ xem báo cáo: anh đồng ý không?
