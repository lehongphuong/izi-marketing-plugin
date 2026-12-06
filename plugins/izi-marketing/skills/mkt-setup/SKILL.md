---
name: mkt-setup
description: Chuẩn bị dự án để chạy /mkt — hỏi MỘT lần về app, giai đoạn, thị trường, kênh, chế độ duyệt, giọng thương hiệu, KOC và phim nhiều tập; tạo cấu trúc mkt/ (cả swipe/, creative/, koc/, footage/INBOX/, assets/music|fonts|broll), ghi .claude/settings.local.json (allowlist), chép script video (make-reel, tts, broll, screenrec…) và engine phim (scripts/series → mkt/bin/series), tải font, kiểm tra token Post for Me, lấy khoá miễn phí (Gemini/Pexels/FPT…) qua Chrome khi chạy dưới izi-company, chạy voice-test, kiểm ffmpeg/Pillow/lemo-opuscar, nối sang qa/ của izi-team nếu có. `/mkt-setup series init [--adopt] [title=…] [hashtag=…]` dựng sổ phim mkt/series/, khoá STATE phim, rồi giao showrunner làm kho hình đầu tiên và chọn giọng nhân vật. Dùng một lần cho mỗi dự án trước khi gõ /mkt, và một lần khi bật phim.
---

Làm lần lượt. Chỉ hỏi người dùng ở bước 1 (một AskUserQuestion gộp), các bước khác tự làm.

**`$ARGUMENTS` có `series init`** (cú pháp `series init [--adopt] [title=…] [hashtag=…]`): dự án đã có `mkt/STATE.md` → bỏ bước 0–3 và 5–7, chỉ chạy bước 4 (chép script, gồm engine phim) rồi bước **7b — Series**, in dòng của bước 7b.7 rồi dừng. Chưa có `mkt/STATE.md` → chạy đủ các bước, bước 7b chạy như đã chọn phim `on`.

0. **Chạy không người** (`echo "${IZI_UNATTENDED:-0}${IZI_COMPANY:-0}"` có số `1`): không gọi AskUserQuestion ở bước 1. Câu trả lời lấy theo thứ tự: `$ARGUMENTS` → mục `## Trả lời sẵn cho izi-marketing` trong `CLAUDE.md` của dự án → bộ bàn giao izi-scout và `qa/` → mặc định: giai đoạn `pre` (có `qa/release/RELEASE_NOTES.md` thì `launch`), thị trường theo brief (không có brief → `vn`), kênh = **bộ kênh của app** trong workspace izi-company (`company/BRAND.md` bảng `## App → bộ kênh` → các dòng bảng `## Kênh` cùng Phạm vi; chưa có dòng của app → app `NƯỚC: vn` dùng bộ kênh `tt:vn` của công ty (tài khoản dùng chung VN, CHANNELS.md), nước khác để `chờ kênh — chờ brand`, không đoán), không có workspace thì các tài khoản `connected` của `pfm.sh accounts` (dự án độc lập; nhiều tài khoản cùng nền tảng → chỉ lấy tài khoản có tên/handle gần tên app nhất, còn lại ghi vào BLOCKERS để người dùng chọn) — **không bao giờ** lấy mọi tài khoản đã nối khi có workspace, vì đó là kênh của app/nước khác, chế độ duyệt `auto`, ngân sách `0`, giọng = chọn sau voice-test (bước 5c), `KOC: on` khi `IZI_COMPANY=1` (chỉ `IZI_UNATTENDED=1` → `off`), phim `on` khi `Trả lời sẵn` có `Phim: on` (không có → `off`; `SERIES: off`, bật sau bằng `/mkt-setup series init`). Không có brief, không có `qa/SPEC.md` và không có mô tả app trong trả lời sẵn → vẫn tạo `mkt/`, ghi `mkt/STATE.md` `STATUS: NEED_HUMAN`, `Lý do: chưa biết app là gì`, `Cần làm: chạy /mkt-setup có người hoặc thêm mô tả app vào CLAUDE.md`, rồi dừng.
1. **Hỏi một lần** (bỏ câu nào tự đọc được từ `qa/STATE.md`, `qa/SPEC.md`, `qa/STORE.md`, `qa/release/store/listing.md`, bộ bàn giao của izi-scout (tìm TRƯỚC khi hỏi, xem bước 6) hoặc `$ARGUMENTS`):
   - App là gì (tên, một câu việc nó làm, nhóm người dùng) — có `qa/SPEC.md` thì tự tóm tắt và chỉ xác nhận.
   - Giai đoạn: `t0` (chưa quyết build, thử ý tưởng) · `pre` (đang build) · `launch` (vừa/sắp ra, tuần 0–2) · `live` (đã có người dùng). Ngày ra mắt dự kiến.
   - Thị trường: `vn` · `global` · `both` (ngôn ngữ, múi giờ, bộ kênh theo CHANNELS.md), và **nước chính** (`NƯỚC`, mã ISO 2 chữ: `vn`, `us`, `kr`, `in`…; `global` không ghi nước → `us`) — ngôn ngữ bài và giờ đăng theo nước (bảng "Nước, ngôn ngữ, giờ" của CHANNELS.md). Workspace izi-company: đọc dòng `Thị trường:` trong `company/apps/<slug>.md`, không hỏi.
   - Kênh đã có tài khoản và đã nối vào Post for Me (liệt kê bằng `bash mkt/bin/pfm.sh accounts` nếu có token; chưa nối → có Quyền tự làm thì nối ở bước 5, không thì hướng dẫn nối trên dashboard Post for Me rồi chạy lại). Zalo OA id nếu có. Nhóm dùng thử (link Zalo/FB/Discord) nếu có.
   - Chế độ duyệt: `review-all` (mọi bài chờ `/mkt approve`) · `auto` (reviewer ≥80 là đăng, trừ `needs_human`). Mặc định của IZI: `auto`.
   - Ngân sách tiền mặt cho KOC/Spark Ads: `0` (mặc định) hay số cụ thể/tháng — có tiền thì analyst mới được đề xuất chi, và mọi khoản chi vẫn là NEED_HUMAN.
   - **Giọng thương hiệu** (engine/giọng/style cho lời đọc video): mặc định "chọn sau voice-test" (bước 5c) — chỉ hỏi nếu người dùng đã có giọng muốn dùng.
   - **Phim nhiều tập** (chế độ series: video chính của MXH là 1 tập phim manga lồng tiếng/ngày, showrunner viết, director dựng; make-reel chỉ còn cho store/landing/quay màn hình): `on` · `off`. Khuyên `on` khi đã có `GEMINI_API_KEY` dùng được ảnh (tài khoản đã nạp tiền) và lemo-opuscar. `on` → hỏi gộp luôn tên phim, hashtag (bỏ trống = showrunner đặt ở bootstrap), màu điểm (bỏ trống = màu chính của app). Trả lời dùng ở bước 7b.
   - **KOC**: `on` (agent `koc` tự tìm nano KOC và nhắn bằng tài khoản của app, đổi tài khoản Pro lấy 1 video thật, không tiền) · `off` (luôn chặn nhắn, kể cả dưới công ty). Mặc định `on` dưới công ty; chạy riêng khuyên `on` khi đã có tài khoản app để nhắn — koc chỉ nhắn được khi Claude in Chrome đã nối và đăng nhập tài khoản app (dòng `Trình duyệt:` hoặc `list_connected_browsers`); không có Chrome thì koc chỉ soạn tin vào `community/QUEUE.md` cho người thật gửi.
2. **Ghi `.claude/settings.local.json`** (merge nếu đã có — dự án chạy chung izi-team thường đã có file này; chỉ thêm dòng còn thiếu, giữ nguyên dòng khác, giữ `autoCompactWindow`):
```json
{
  "autoCompactWindow": 200000,
  "permissions": {
    "allow": [
      "Read", "Glob", "Grep", "Write", "Edit", "MultiEdit", "Agent", "WebFetch", "WebSearch",
      "Bash(git *)", "Bash(npm *)", "Bash(npx *)", "Bash(node *)", "Bash(python3 *)", "Bash(pip3 *)",
      "Bash(ffmpeg *)", "Bash(ffprobe *)", "Bash(edge-tts *)", "Bash(curl *)", "Bash(jq *)",
      "Bash(ls *)", "Bash(cat *)", "Bash(grep *)", "Bash(find *)", "Bash(head *)", "Bash(tail *)", "Bash(wc *)",
      "Bash(mkdir *)", "Bash(cp *)", "Bash(mv *)", "Bash(sed *)", "Bash(date *)", "Bash(file *)",
      "Bash(bash mkt/bin/*)", "Bash(python3 mkt/bin/*)", "Bash(claude plugin *)",
      "Bash(bash mkt/bin/video/*)", "Bash(python3 mkt/bin/video/*)", "Bash(xcrun simctl *)", "Bash(adb *)",
      "Bash(python3 mkt/bin/series/*)", "Bash(sh mkt/videos/*)", "Bash(python3 mkt/videos/*)", "Bash(*lemo-opuscar/.venv/bin/python *)",
      "mcp__plugin_izi-marketing_post-for-me__*", "mcp__post-for-me__*", "mcp__claude-in-chrome__*",
      "mcp__mobile-mcp__*", "mcp__plugin_izi-team_mobile-mcp__*"
    ],
    "deny": [ "Bash(rm -rf /*)", "Bash(git push --force*)", "Bash(git add .env*)" ]
  }
}
```
3. **Tạo `mkt/`** theo TRACKER.md của skill `mkt-playbook`: thư mục `posts/ videos/ assets/ aso/ community/ reviews/ research/ evidence/ runs/ bin/` và `swipe/frames/ creative/ koc/msgs/ footage/INBOX/ assets/music/ assets/fonts/ assets/broll/`; `POSTS.md` với header bảng; `BLOCKERS.md`, `PRODUCT_FEEDBACK.md`, `METRICS.md` rỗng có tiêu đề; `swipe/SWIPE.md`, `creative/HOOKS.md`, `creative/COMMENTS.md`, `koc/PIPELINE.md`, `koc/CODES.md`, `footage/LOG.md` (cột "người trong hình đồng ý" bắt buộc), `assets/music/LIBRARY.md`, `assets/SOURCES.md` có tiêu đề + header bảng theo TRACKER.md (có rồi thì giữ); `CHANNELS.md` ghi kênh + cột `Tài khoản` (`@handle · <id>` của đúng bộ kênh app — từ `company/BRAND.md` khi có workspace, đối chiếu `pfm.sh accounts`; app VN chưa có bộ riêng → bộ `tt:vn` dùng chung) + **tên biến** token, không ghi giá trị. App dùng `tt:vn` → tạo mục `## Khung giờ trên tài khoản chung` khởi tạo theo bảng của CHANNELS.md (playbook) theo thứ tự app trong `company/BRAND.md`; từ tuần 1 mục này do strategist ghi (publisher chỉ đọc), setup chạy lại không ghi đè mục đã có. `STATE.md` thêm `NƯỚC:`, `NGÔN NGỮ:`, `GIỌNG:`, `KOC:` và `SERIES: off` (bước 7b đổi khi bật phim). Thêm `.gitignore`: `mkt/bin/`, `mkt/evidence/`, `mkt/videos/**/*.mp4`, `mkt/videos/**/*.mp3`, `mkt/videos/**/rec/`, `mkt/assets/broll/`, `mkt/assets/music/*.mp3`, `mkt/footage/INBOX/`, `mkt/.agents/`, `mkt/.pm-sessions`, `mkt/.mkt-continues`, `.env`, và phần dựng lại được của tập phim: `mkt/videos/F-*/out/`, `mkt/videos/F-*/img/`, `mkt/videos/F-*/stills/`, `mkt/videos/F-*/fonts/`, `mkt/videos/F-*/voice/takes/`, `mkt/series/.lock` (kho `mkt/series/library/raw|cut|refs` **giữ trong git** — tài sản đã trả tiền). Repo đã có `.env` trong git → `git rm --cached .env` và cảnh báo người dùng xoay token.
4. **Chép script + tài nguyên** (`cp -R` vì `scripts/video/` có thư mục con `tests/`; `cp dir/*` sẽ lỗi và dừng chuỗi `&&`):
   ```bash
   P="${CLAUDE_PLUGIN_ROOT:-$(ls -d ~/.claude/plugins/cache/*/izi-marketing/*/ 2>/dev/null | sort -V | tail -1)}"
   mkdir -p mkt/bin/video mkt/bin/series && cp "$P/scripts/pfm.sh" "$P/scripts/state-trim.sh" mkt/bin/ && cp -R "$P/scripts/video/." mkt/bin/video/ && cp -R "$P/scripts/series/." mkt/bin/series/ && chmod +x mkt/bin/*.sh mkt/bin/video/*.sh
   python3 -c 'import PIL' 2>/dev/null || pip3 install --user Pillow
   bash mkt/bin/video/fetch-assets.sh mkt/assets
   ```
   Engine phim `scripts/series/` (`series.py`, `library/`, `template/`) chép mỗi lần như script video (plugin cập nhật thì app có bản mới; tập đã dựng không bị đụng vì `series.py scaffold` không ghi đè file của tập). `fetch-assets.sh` tải font OFL (Be Vietnam Pro, Noto Sans KR/JP, Inter) vào `mkt/assets/fonts/` + `LICENSES.md`; có rồi bỏ qua; lỗi mạng chỉ cảnh báo (make-reel lùi về font hệ thống). Nhạc và b-roll không tải ở đây — creative làm thư viện nhạc ở tuần 1, video tải b-roll bằng `broll.py` khi cần.
5. **Kiểm tra key Post for Me** (không bao giờ in giá trị). Post for Me dùng **một key cấp công ty** cho mọi app:
   ```bash
   ws=$(d=$PWD; while [ "$d" != / ] && [ ! -f "$d/company/CONFIG.md" ]; do d=$(dirname "$d"); done; [ -f "$d/company/CONFIG.md" ] && echo "$d")
   [ -n "$ws" ] && bash "$ws/company/bin/company.sh" secret-has POST_FOR_ME_API_KEY
   ```
   - **Có workspace và `yes`** → dùng key công ty, ghi vào `.env` qua đường ống (giá trị không qua ngữ cảnh), không tạo key mới:
     ```bash
     touch .env && sed -i '' '/^POST_FOR_ME_API_KEY=/d' .env
     printf 'POST_FOR_ME_API_KEY=%s\n' "$(bash "$ws/company/bin/company.sh" secret-get POST_FOR_ME_API_KEY)" >> .env
     ```
   - **Có workspace và `no`** (công ty chưa có key), `CLAUDE.md` có `## Quyền tự làm (izi-company)` và dashboard Post for Me đã đăng nhập trong profile Chrome công ty → **tự tạo key dùng chung cả công ty**, tên `izi-<tên thư mục workspace>` (`basename "$ws"`); không tạo key cho từng app. `select_browser` deviceId ở dòng `Trình duyệt:` của CLAUDE.md, tab mới → dashboard → Settings → API Keys → Create (tên trên) → bấm Copy (không đọc, không in giá trị). Lưu qua clipboard, giá trị không qua ngữ cảnh:
     ```bash
     pbpaste | bash "$ws/company/bin/company.sh" secret-set POST_FOR_ME_API_KEY; pbcopy </dev/null
     bash "$ws/company/bin/company.sh" secret-has POST_FOR_ME_API_KEY   # phải ra yes
     touch .env && sed -i '' '/^POST_FOR_ME_API_KEY=/d' .env
     printf 'POST_FOR_ME_API_KEY=%s\n' "$(bash "$ws/company/bin/company.sh" secret-get POST_FOR_ME_API_KEY)" >> .env
     ```
     Thêm một dòng `company/OPS_LOG.md` (ngày giờ, Ai = `<slug>.mkt` — slug = tên thư mục app dưới `apps/`, Post for Me, tạo API key `izi-<workspace>`, kết quả). Trang đòi đăng nhập lại → `bash "$ws/company/bin/company.sh" secret-get` cho đúng trang đó; vướng mã 2 bước → dòng dưới.
   - **Không có workspace** → `.env` có `POST_FOR_ME_API_KEY` thì dùng; thiếu → dòng dưới.
   - Không có mục Quyền tự làm (hoặc vướng mã 2 bước) → in hướng dẫn: Post for Me dashboard → Settings → API Keys, dán vào `.env`.

   `bash mkt/bin/pfm.sh accounts` liệt kê tài khoản `connected`; kênh trong `CHANNELS.md`/`Trả lời sẵn` chưa nối hoặc `disconnected` → có Quyền tự làm thì nối luôn qua Chrome theo mục "Nối kênh qua Chrome" của agent `publisher` (hoặc giao publisher), không thì ghi BLOCKERS; `/mcp` phải thấy `plugin:izi-marketing:post-for-me` connected (MCP đọc `POST_FOR_ME_API_KEY` từ môi trường shell khởi động Claude — chưa có thì `export` rồi mở lại phiên).

5b. **Khoá miễn phí cho giọng đọc và b-roll** (không bao giờ in giá trị; **KHÔNG bật billing, không nhập thẻ** ở bất kỳ trang nào). Thứ tự và nơi lấy:

   | Khoá | Lấy ở | Khi nào |
   |---|---|---|
   | `GEMINI_API_KEY` | aistudio.google.com/apikey (tài khoản Google công ty, free tier) | luôn |
   | `PEXELS_API_KEY` | pexels.com/api → Your API key | luôn |
   | `PIXABAY_API_KEY` | pixabay.com/api/docs (key hiện khi đã đăng nhập) | tuỳ chọn |
   | `FPT_TTS_API_KEY` | console.fpt.ai → API key (100k ký tự/tháng free) | chỉ `NGÔN NGỮ: vi` |
   | `GOOGLE_TTS_API_KEY` | console.cloud.google.com → Credentials, giới hạn Text-to-Speech API | chỉ khi project GCP công ty **đã có** billing; không tự bật |

   Với từng khoá `K` (cùng `ws` ở bước 5):
   - **Có workspace và `secret-has K` = `yes`** → chép vào `.env` qua đường ống: `touch .env && sed -i '' "/^K=/d" .env; printf 'K=%s\n' "$(bash "$ws/company/bin/company.sh" secret-get K)" >> .env` (thay `K` bằng tên khoá).
   - **Có workspace, `no`, và `CLAUDE.md` có `## Quyền tự làm (izi-company)`** → tự lấy qua Chrome profile công ty (`select_browser` deviceId ở dòng `Trình duyệt:`, tab mới): mở trang ở bảng → tạo key (tên `izi-<workspace>`; Gemini chọn project có sẵn hoặc để AI Studio tạo project mới, bỏ qua mọi lời mời "Set up billing") → bấm Copy (không đọc, không in) → `pbpaste | bash "$ws/company/bin/company.sh" secret-set K; pbcopy </dev/null` → `secret-has K` phải ra `yes` → chép vào `.env` như trên. Mỗi khoá một dòng `company/OPS_LOG.md` (ngày giờ, Ai = `<slug>.mkt`, nền tảng, tạo API key `K` free tier, kết quả). Trang đòi đăng nhập lại → `company.sh secret-get` cho đúng trang đó. Cần **tạo tài khoản mới**, mã 2 bước, xác minh số điện thoại hoặc trang chỉ cho tạo key khi bật billing → bỏ khoá đó, thêm dòng `Việc người thật` "lấy <K> ở <trang> (free, không bật billing), lưu bằng `pbpaste | company.sh secret-set <K>`"; không chặn setup (tts tự lùi engine kế, cuối cùng edge-tts; thiếu b-roll thì video dùng quay màn hình + footage).
   - **Không có workspace** → `.env` có thì dùng; thiếu → in một dòng mỗi khoá: "lấy <K> ở <trang> (miễn phí), thêm `K=…` vào `.env`".

   Rồi `bash mkt/bin/video/check-tools.sh` — in ffmpeg, Pillow, edge-tts, node, lemo-opuscar, font trong `mkt/assets/fonts`, whisper (tuỳ chọn), `xcrun simctl`/`adb`, và **tên khoá** `có`/`chưa` (GEMINI_API_KEY, GOOGLE_TTS_API_KEY, FPT_TTS_API_KEY, ELEVENLABS_API_KEY, PEXELS_API_KEY, PIXABAY_API_KEY), không in giá trị; thiếu công cụ thì in lệnh cài 1 dòng, không chặn setup.

5c. **Nghe thử giọng**: `bash mkt/bin/video/voice-test.sh <NGÔN NGỮ> mkt/evidence/voice-test/` (mọi engine đang có khoá + edge, mỗi engine 2 giọng → `index.html`). Người dùng đã chỉ định giọng ở bước 1 → ghi `GIỌNG: <engine>/<giọng> · style "<style>"`. Chưa → `GIỌNG: mặc định <engine>/<giọng đầu tiên không phải edge> · style "<style theo chân dung>"` (chỉ có edge → `GIỌNG: mặc định edge/<giọng> · style "…" (tạm, chưa có khoá)`). Dòng `GIỌNG:` là nguồn duy nhất của giọng người kể (STRATEGY `## Giọng đọc` chỉ là đề xuất ban đầu); `mặc định` = chưa chọn, và thêm `Việc người thật`: "nghe `mkt/evidence/voice-test/index.html`, chọn giọng bằng `/mkt giọng <engine>/<giọng>`". Dưới công ty (`IZI_COMPANY=1`) và có ≥1 engine không phải edge → ghi thêm `QUYẾT` chọn giọng ở bước 7 (`Phương án` = các engine/giọng trong voice-test, `Khuyên` = cái đầu tiên không phải edge); video vẫn dùng giọng mặc định trong lúc chờ.
6. **Nối izi-team**: có `qa/` → ghi vào `mkt/STATE.md` dòng `QA_DIR: qa/` để strategist/writer đọc SPEC, FEATURES, DESIGN_SYSTEM, ảnh `qa/evidence/screens/`, `qa/release/store/listing.md`; không có → ghi `QA_DIR: none` và nhắc rằng ảnh chụp app cần đặt vào `mkt/assets/screens/` (video vẫn quay màn hình được nếu có bản build chạy trên simulator/emulator).
   **Nối izi-scout**: tìm `MARKETING_BRIEF.md` theo thứ tự `handoff/` (gốc dự án) → `scout/handoff/IDEA-*/` → `../scout/handoff/IDEA-*/`. Nhiều IDEA → lấy IDEA có mã ở dòng đầu `qa/REQUIREMENTS.md` hoặc trong `$ARGUMENTS`; vẫn không rõ → hỏi gộp ở bước 1. Có → ghi `BRIEF: <đường dẫn>` và `IDEA: IDEA-xxx` vào `mkt/STATE.md`, lấy tên app, người dùng mục tiêu, thị trường, ngân sách từ brief (chỉ xác nhận, không hỏi lại); không có → `BRIEF: none`. Giai đoạn `t0`: ghi thêm `T0_IDEAS: IDEA-xxx, IDEA-yyy` — các ý tưởng có `VALIDATION.md` chứa mục "Test nội dung t0" (tối đa 3).
7. **Ghi `mkt/STATE.md`** (mẫu trong TRACKER.md) với `STATUS: PAUSED`, `MODE: loop`, giai đoạn, thị trường, `REVIEW_MODE`, `APP`, `NGÀY RA MẮT`, `NGÂN SÁCH`, `GIỌNG`, `KOC: on|off`, `TUẦN: 0`, `CHUYẾN: C0`, mục `Việc người thật` (khoá còn thiếu, chọn giọng, "quay 1–2 clip thật 20–40s thả vào `mkt/footage/INBOX/` kèm tên người quay + người trong hình đã đồng ý (ghi vào `footage/LOG.md` hoặc tên file)"). Có QUYẾT chọn giọng (bước 5c) → `STATUS: NEED_HUMAN` + khối `Lúc`/`Loại: QUYẾT`/`Phương án`/`Khuyên` theo mục "Dưới công ty" của skill `mkt` (`/mkt` đọc quyết định CEO rồi chạy tiếp). Ghi `mkt/STRATEGY.md` phần đầu bằng câu trả lời của người dùng (strategist sẽ hoàn thiện ở tuần 1).
7b. **Series — phim nhiều tập** (chạy khi `$ARGUMENTS` có `series init`, hoặc setup lần đầu đã chọn phim `on` / `Trả lời sẵn` có `Phim: on`; không thì bỏ qua). Playbook `SERIES.md` của skill `mkt-playbook` mô tả sổ phim và engine.
   1. **Chép engine**: `mkdir -p mkt/bin/series && cp -R "$P/scripts/series/." mkt/bin/series/` (bước 4 đã làm; chạy lại không sao).
   2. **Kiểm lemo-opuscar** (engine gọi `$LIB/core/render/*.mjs`, `$LIB/core/audio/sfx.py`, `$LIB/.venv/bin/python`):
      ```bash
      LIB="${LIB:-$HOME/lemo-opuscar}"
      { [ -f "$LIB/core/render/video.mjs" ] && [ -x "$LIB/.venv/bin/python" ]; } && echo "lemo: ok" || echo "lemo: thiếu"
      L=$(ls -d ~/.claude/plugins/cache/*/lemo-opuscar/*/skills/lemo-opuscar 2>/dev/null | sort -V | tail -1); echo "skill: ${L:-không có}"
      ```
      - Thiếu mà có skill → `LEMO_OPUSCAR_HOME="$LIB" sh "$L/scripts/setup.sh"` rồi `LEMO_OPUSCAR_HOME="$LIB" sh "$L/scripts/setup.sh" deps voice` (chạy nền, vài phút; không chờ — chỉ cần lúc director dựng).
      - Không có skill → thêm `Việc người thật`: "cài lemo-opuscar: `claude plugin marketplace add lemomo-ai/lemo-opuscar` + `claude plugin install lemo-opuscar@lemolab`, rồi chạy lại `/mkt-setup series init`". Không chặn các bước dưới (showrunner viết và vẽ kho không cần lemo).
      - `bash mkt/bin/video/check-tools.sh` in trạng thái (lemo-opuscar, node, lemo .venv, `GEMINI_TTS_MODEL`).
   3. **Tạo sổ phim** bằng `series.py init`: đã có `mkt/series/BIBLE.md` → thêm `--adopt` (không ghi đè file đã có); chưa có → mới. Tham số lấy theo thứ tự `$ARGUMENTS` (`title=…`, `hashtag=…`, `--adopt`) → `Trả lời sẵn` (`Phim:`, `Tên phim:`, `Hashtag:`, `Màu điểm:`) → câu trả lời bước 1 → mặc định:
      - tên phim, hashtag: chưa có thì **bỏ cờ** `--title`/`--hashtag` (không bắt buộc; JSON của `init` báo `todo`) và dặn showrunner đặt trong `SERIES.json` (`title`, `title_upper`, `hashtag`) ở bootstrap trước khi viết WK-01;
      - màu điểm (`--accent`) = mã `#RRGGBB` màu chính trong `mkt/assets/BRAND.md` hoặc `qa/DESIGN_SYSTEM.md`; không có → `#D7263D` tạm (showrunner chỉnh khi có nhận diện);
      - `--sign` = tên app; `--app-names` = tên app + bản không dấu + tên package ngắn (đuôi bundle id / applicationId nếu đọc được), cách nhau dấu phẩy;
      - `--lang` = `NGÔN NGỮ` (0.5.0 chỉ `vi` · `ko` · `ja`; ngôn ngữ khác → ghi `mkt/BLOCKERS.md` "phim chưa hỗ trợ <lang>", giữ `SERIES: off`, bỏ phần còn lại của 7b); `--country` = `NƯỚC`.
      ```bash
      python3 mkt/bin/series/series.py init --mkt mkt [--title "<T>"] [--hashtag "<H>"] --sign "<S>" --app-names "<A,B,C>" --lang <vi|ko|ja> --country <NƯỚC> --accent "<#RRGGBB>" [--adopt]
      ```
      Exit khác 0 → ghi `mkt/BLOCKERS.md` (dòng lỗi), giữ `SERIES: off`, bỏ phần còn lại của 7b.
   4. **STATE** (ghi đè tại chỗ, giữ giá trị đã có của `SERIES_SLOT`/`IMG_BUDGET_MONTH` khi chạy lại): `SERIES: init`, `SERIES_SLOT: 20:00`, `SERIES_WEEK: WK-01`, `SERIES_HUMAN_UNTIL: WK-02`, `SERIES_STATUS: chưa có tập · chờ showrunner <bootstrap|adopt>`, `IMG_BUDGET_MONTH: 300000`. App thứ 2 trở đi trên tài khoản chung `tt:vn`: đọc `SERIES_SLOT:` của các app cùng bộ kênh (`../*/mkt/STATE.md`, chỉ đọc) và lấy slot trống kế tiếp cách ≥30 phút (20:00 → 20:30 → 21:00 → 19:30 …).
   5. **`.gitignore` + allowlist**: dự án cũ (setup trước 0.5.0) thêm các dòng phim của bước 3 vào `.gitignore` và các dòng `python3 mkt/bin/series/*`, `sh mkt/videos/*`, `python3 mkt/videos/*`, `*lemo-opuscar/.venv/bin/python *` của bước 2 vào `.claude/settings.local.json` nếu còn thiếu (`Bash(node *)` đã có).
   6. **Kho đầu tiên + chọn giọng**: giao `showrunner` (một Agent, chạy nền) chế độ `bootstrap` (sổ mới: tên phim + hashtag nếu `init` còn để trống, BIBLE, SEASON-1, 2–4 nhân vật chính, casting + kho đầu tiên ~25–35 hình gồm 4–6 bối cảnh qua Gemini Batch, thử giọng Gemini và khoá giọng từng nhân vật theo mục Casting của `SERIES.md`, WK-01) hoặc `adopt` (sổ có sẵn: `FACTS.tsv` từ CONTINUITY, dòng `ID:/Giọng:/Refs:`, Prompt khoá, `Cấm vẽ`, `weeks/WK-01.md` từ SEASON). Prompt tự đủ theo "QUY TẮC GIAO VIỆC" của skill `mkt` (dòng STATE, "KHÔNG hỏi người dùng; kẹt thì ghi mkt/BLOCKERS.md và báo BLOCKED"). Ghi `Agent đang chạy` vào STATE rồi in ngay dòng 7b.7 và bước 8, không chờ (không `sleep`); agent xong tự đánh thức → đọc báo cáo ≤20 dòng, ghi một dòng Nhật ký, xoá khỏi `Agent đang chạy`. Phần còn lại của Bước S0 (localizer L1, reviewer opus, anh duyệt SEASON-1 + WK-01) do `/mkt` chạy.
      - `GEMINI_API_KEY` thiếu, hoặc showrunner báo BLOCKED vì ảnh bị từ chối (tài khoản free, chưa nạp tiền) → dưới công ty ghi `NEED_HUMAN` `Loại: QUYẾT`, `Phương án: a) nạp tiền AI Studio cho ảnh phim (G5) · b) chưa bật phim, make-reel chạy như 0.4`, `Khuyên: a`, `Dự phòng: b`; chạy riêng → `Việc người thật` "nạp tiền AI Studio cho ảnh phim (không dùng free tier được), rồi `/mkt-setup series init`". Trong lúc chờ giữ `SERIES: init` (make-reel chạy như 0.4).
   7. **In thêm một dòng**: "Phim: `SERIES: init` — showrunner đang <bootstrap|adopt>; `/mkt` chạy tiếp (localizer, reviewer, anh duyệt SEASON-1 + WK-01). Lệnh phim: `/mkt series on|off`, `/mkt slot <HH:MM>`, `/mkt budget <₫>`, `/mkt human-until WK-nn|none`, `/mkt approve WK-01 F-001`."
8. In: "Sẵn sàng. Gõ `/mkt` để chạy vòng lặp (tuần 1 strategist lên STRATEGY + CALENDAR 12 tuần, creative lập kho mẫu SWIPE + thư viện nhạc, video đầu tiên lên ngay trong ngày; hỏi anh duyệt thông điệp một lần). Tham số: `/mkt pre|launch|live`, `/mkt vn|global|both`, `/mkt review-all|auto`, `/mkt giọng <engine>/<giọng>`, `/mkt koc on|off`, `/mkt series on|off`, `/mkt slot <HH:MM>`, `/mkt budget <₫>`, `/mkt human-until WK-nn|none`, `/mkt tick` (một lượt ngắn cho cron), `/mkt week` (đóng tuần), `/mkt approve P-012 V-003 WK-02 F-007`, `/mkt reject P-012 \"lý do\"`, `/mkt stop`." Kèm một dòng: khoá miễn phí nào còn `chưa` và đường dẫn nghe thử giọng; đã chạy 7b thì kèm dòng của 7b.7. Phim đang `off` → thêm: "bật phim nhiều tập bằng `/mkt-setup series init` (cần `GEMINI_API_KEY` có quyền ảnh + lemo-opuscar)".
