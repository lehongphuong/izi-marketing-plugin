---
name: mkt-setup
description: Chuẩn bị dự án để chạy /mkt — hỏi MỘT lần về app, giai đoạn, thị trường, kênh và chế độ duyệt; tạo cấu trúc mkt/, ghi .claude/settings.local.json (allowlist), kiểm tra token Post for Me, ffmpeg/edge-tts/lemo-opuscar, nối sang qa/ của izi-team nếu có. Dùng một lần cho mỗi dự án trước khi gõ /mkt.
---

Làm lần lượt. Chỉ hỏi người dùng ở bước 1 (một AskUserQuestion gộp), các bước khác tự làm.

0. **Chạy không người** (`echo "${IZI_UNATTENDED:-0}${IZI_COMPANY:-0}"` có số `1`): không gọi AskUserQuestion ở bước 1. Câu trả lời lấy theo thứ tự: `$ARGUMENTS` → mục `## Trả lời sẵn cho izi-marketing` trong `CLAUDE.md` của dự án → bộ bàn giao izi-scout và `qa/` → mặc định: giai đoạn `pre` (có `qa/release/RELEASE_NOTES.md` thì `launch`), thị trường theo brief (không có brief → `vn`), kênh = **bộ kênh của app** trong workspace izi-company (`company/BRAND.md` bảng `## App → bộ kênh` → các dòng bảng `## Kênh` cùng Phạm vi; chưa có dòng của app → kênh để `chờ kênh — chờ brand`, không đoán), không có workspace thì các tài khoản `connected` của `pfm.sh accounts` (dự án độc lập; nhiều tài khoản cùng nền tảng → chỉ lấy tài khoản có tên/handle gần tên app nhất, còn lại ghi vào BLOCKERS để người dùng chọn) — **không bao giờ** lấy mọi tài khoản đã nối khi có workspace, vì đó là kênh của app/nước khác, chế độ duyệt `auto`, ngân sách `0`. Không có brief, không có `qa/SPEC.md` và không có mô tả app trong trả lời sẵn → vẫn tạo `mkt/`, ghi `mkt/STATE.md` `STATUS: NEED_HUMAN`, `Lý do: chưa biết app là gì`, `Cần làm: chạy /mkt-setup có người hoặc thêm mô tả app vào CLAUDE.md`, rồi dừng.
1. **Hỏi một lần** (bỏ câu nào tự đọc được từ `qa/STATE.md`, `qa/SPEC.md`, `qa/STORE.md`, `qa/release/store/listing.md`, bộ bàn giao của izi-scout (tìm TRƯỚC khi hỏi, xem bước 6) hoặc `$ARGUMENTS`):
   - App là gì (tên, một câu việc nó làm, nhóm người dùng) — có `qa/SPEC.md` thì tự tóm tắt và chỉ xác nhận.
   - Giai đoạn: `t0` (chưa quyết build, thử ý tưởng) · `pre` (đang build) · `launch` (vừa/sắp ra, tuần 0–2) · `live` (đã có người dùng). Ngày ra mắt dự kiến.
   - Thị trường: `vn` · `global` · `both` (ngôn ngữ, múi giờ, bộ kênh theo CHANNELS.md), và **nước chính** (`NƯỚC`, mã ISO 2 chữ: `vn`, `us`, `kr`, `in`…; `global` không ghi nước → `us`) — ngôn ngữ bài và giờ đăng theo nước (bảng "Nước, ngôn ngữ, giờ" của CHANNELS.md). Workspace izi-company: đọc dòng `Thị trường:` trong `company/apps/<slug>.md`, không hỏi.
   - Kênh đã có tài khoản và đã nối vào Post for Me (liệt kê bằng `bash mkt/bin/pfm.sh accounts` nếu có token; chưa nối → có Quyền tự làm thì nối ở bước 5, không thì hướng dẫn nối trên dashboard Post for Me rồi chạy lại). Zalo OA id nếu có. Nhóm dùng thử (link Zalo/FB/Discord) nếu có.
   - Chế độ duyệt: `review-all` (mọi bài chờ `/mkt approve`) · `auto` (reviewer ≥80 là đăng, trừ `needs_human`). Mặc định của IZI: `auto`.
   - Ngân sách tiền mặt cho KOC/Spark Ads: `0` (mặc định) hay số cụ thể/tháng — có tiền thì analyst mới được đề xuất chi, và mọi khoản chi vẫn là NEED_HUMAN.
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
      "mcp__plugin_izi-marketing_post-for-me__*", "mcp__post-for-me__*", "mcp__claude-in-chrome__*"
    ],
    "deny": [ "Bash(rm -rf /*)", "Bash(git push --force*)", "Bash(git add .env*)" ]
  }
}
```
3. **Tạo `mkt/`** theo TRACKER.md của skill `mkt-playbook`: thư mục `posts/ videos/ assets/ aso/ community/ reviews/ research/ evidence/ runs/ bin/`; `POSTS.md` với header bảng; `BLOCKERS.md`, `PRODUCT_FEEDBACK.md`, `METRICS.md` rỗng có tiêu đề; `CHANNELS.md` ghi kênh + cột `Tài khoản` (`@handle · <id>` của đúng bộ kênh app — từ `company/BRAND.md` khi có workspace, đối chiếu `pfm.sh accounts`) + **tên biến** token, không ghi giá trị. `STATE.md` thêm `NƯỚC:` và `NGÔN NGỮ:`. Thêm `.gitignore`: `mkt/bin/`, `mkt/evidence/`, `mkt/videos/**/*.mp4`, `mkt/videos/**/*.mp3`, `mkt/.agents/`, `mkt/.pm-sessions`, `mkt/.mkt-continues`, `.env`. Repo đã có `.env` trong git → `git rm --cached .env` và cảnh báo người dùng xoay token.
4. **Chép script**: `P="${CLAUDE_PLUGIN_ROOT:-$(ls -d ~/.claude/plugins/cache/*/izi-marketing/*/ 2>/dev/null | sort -V | tail -1)}"; mkdir -p mkt/bin/video && cp "$P/scripts/pfm.sh" "$P/scripts/state-trim.sh" mkt/bin/ && cp "$P/scripts/video/"* mkt/bin/video/ && chmod +x mkt/bin/*.sh mkt/bin/video/*.sh`.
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

   `bash mkt/bin/pfm.sh accounts` liệt kê tài khoản `connected`; kênh trong `CHANNELS.md`/`Trả lời sẵn` chưa nối hoặc `disconnected` → có Quyền tự làm thì nối luôn qua Chrome theo mục "Nối kênh qua Chrome" của agent `publisher` (hoặc giao publisher), không thì ghi BLOCKERS; `bash mkt/bin/video/check-tools.sh` (ffmpeg, edge-tts, node, lemo-opuscar, font tiếng Việt) — thiếu gì in lệnh cài 1 dòng, không chặn setup; `/mcp` phải thấy `plugin:izi-marketing:post-for-me` connected (MCP đọc `POST_FOR_ME_API_KEY` từ môi trường shell khởi động Claude — chưa có thì `export` rồi mở lại phiên).
6. **Nối izi-team**: có `qa/` → ghi vào `mkt/STATE.md` dòng `QA_DIR: qa/` để strategist/writer đọc SPEC, FEATURES, DESIGN_SYSTEM, ảnh `qa/evidence/screens/`, `qa/release/store/listing.md`; không có → ghi `QA_DIR: none` và nhắc rằng ảnh chụp app cần đặt vào `mkt/assets/screens/`.
   **Nối izi-scout**: tìm `MARKETING_BRIEF.md` theo thứ tự `handoff/` (gốc dự án) → `scout/handoff/IDEA-*/` → `../scout/handoff/IDEA-*/`. Nhiều IDEA → lấy IDEA có mã ở dòng đầu `qa/REQUIREMENTS.md` hoặc trong `$ARGUMENTS`; vẫn không rõ → hỏi gộp ở bước 1. Có → ghi `BRIEF: <đường dẫn>` và `IDEA: IDEA-xxx` vào `mkt/STATE.md`, lấy tên app, người dùng mục tiêu, thị trường, ngân sách từ brief (chỉ xác nhận, không hỏi lại); không có → `BRIEF: none`. Giai đoạn `t0`: ghi thêm `T0_IDEAS: IDEA-xxx, IDEA-yyy` — các ý tưởng có `VALIDATION.md` chứa mục "Test nội dung t0" (tối đa 3).
7. **Ghi `mkt/STATE.md`** (mẫu trong TRACKER.md) với `STATUS: PAUSED`, `MODE: loop`, giai đoạn, thị trường, `REVIEW_MODE`, `APP`, `NGÀY RA MẮT`, `NGÂN SÁCH`, `TUẦN: 0`, `CHUYẾN: C0`. Ghi `mkt/STRATEGY.md` phần đầu bằng câu trả lời của người dùng (strategist sẽ hoàn thiện ở tuần 1).
8. In: "Sẵn sàng. Gõ `/mkt` để chạy vòng lặp (tuần 1 strategist lên STRATEGY + CALENDAR 12 tuần rồi hỏi anh duyệt thông điệp một lần). Tham số: `/mkt pre|launch|live`, `/mkt vn|global|both`, `/mkt review-all|auto`, `/mkt tick` (một lượt ngắn cho cron), `/mkt week` (đóng tuần), `/mkt approve P-012 V-003`, `/mkt reject P-012 \"lý do\"`, `/mkt stop`."
