# IMPL-PLAN — triển khai SPEC 2026-12-06 (izi-marketing 0.5.0, phim manga nhiều tập)

Nguồn: `docs/2026-12-06-series-SPEC.md` (gọi tắt "SPEC"; tên chốt ở SPEC §2). Plan đã duyệt: `docs/2026-12-06-series-PLAN.md`.

Nhánh tích hợp: `claude/series-plan` (đang có PLAN, SPEC và file này). Mỗi gói chạy trong một git worktree với nhánh riêng tách từ commit SPEC. **File không giao nhau** nên gộp không xung đột. Mỗi gói commit khi xong (một hoặc vài commit, message tiếng Việt, kết bằng `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`). Điều phối gộp từng nhánh vào `claude/series-plan`, chạy §Kiểm, rồi push và mở PR.

## Gói việc

| Gói | Agent | Nhánh / worktree | File được sửa (độc quyền) | Mục SPEC |
|---|---|---|---|---|
| **A — Engine phim + TTS** | general-purpose (Opus) | `claude/series-a-engine` · `../izi-marketing-wt-a` | **Mới:** `plugins/izi-marketing/scripts/series/**` (`series.py`, `library/{batch.py,jobs.py,cutout.py,style_suffix.txt}`, `template/**`, `tests/**`). **Sửa:** `plugins/izi-marketing/scripts/video/tts.py`, `scripts/video/check-tools.sh`, `scripts/video/tests/run.sh`, `scripts/video/tests/mock_api.py` | §3 (định dạng máy đọc), §4.1, §4.4–4.10, §5, §6, §7.3–7.8 (phần script) |
| **B — Agent mới + SERIES.md** | general-purpose (Opus) | `claude/series-b-agents-new` · `../izi-marketing-wt-b` | **Mới:** `plugins/izi-marketing/agents/showrunner.md`, `agents/director.md`, `skills/mkt-playbook/SERIES.md` | §1, §3, §4, §7, §9, §11.1 |
| **C — Playbook cũ** | general-purpose (Opus) | `claude/series-c-playbook` · `../izi-marketing-wt-c` | `plugins/izi-marketing/skills/mkt-playbook/{REVIEW.md,CHANNELS.md,TRACKER.md,FORMATS.md,SKILL.md}` | §8, §11.2, §4.9 (POSTS), §12.1 (mẫu STATE trong TRACKER) |
| **D — Agent cũ** | general-purpose (Opus) | `claude/series-d-agents-old` · `../izi-marketing-wt-d` | `plugins/izi-marketing/agents/{video,reviewer,publisher,analyst,localizer,creative,strategist}.md` | §8 (reviewer), §10, §12.6 (analyst) |
| **E — Điều phối, setup, phiên bản, README** | general-purpose (Opus) | `claude/series-e-orch` · `../izi-marketing-wt-e` | `plugins/izi-marketing/skills/mkt/SKILL.md`, `skills/mkt-setup/SKILL.md`, `plugins/izi-marketing/.claude-plugin/plugin.json`, `/.claude-plugin/marketplace.json`, `/README.md` | §2 (lệnh), §7.1–7.2, §7.8–7.9 (phần điều phối), §12, §13, §15 |
| **F — izi-company** | điều phối tự làm, hoặc general-purpose (Sonnet) | repo `/Volumes/Code/product/izi-company-plugin`, nhánh `claude/series-ceo-gate` tách từ `origin/main` · worktree `/Volumes/Code/product/izi-company-wt/series-gate` | `plugins/izi-company/skills/company-playbook/PIPELINE.md`, `plugins/izi-company/.claude-plugin/plugin.json`, `/.claude-plugin/marketplace.json` (chỉ mục `izi-company`) | §14 |
| **G — Vận hành (không phải code)** | điều phối giao `/izi-marketing:mkt-setup` + `/izi-marketing:mkt` ở từng app, **sau khi cài 0.5.0** | workspace `/Volumes/Code/izi-company/company1/apps/{vao-ca,geomsu-jlpt}` | `mkt/` của app | §16 |

Kiểm chéo: không file nào có mặt ở hai gói. `plugins/izi-marketing/scripts/*.sh` (hook), `hooks/hooks.json`, `.mcp.json` và các agent khác (`writer`, `designer`, `aso`, `community`, `koc`, `researcher`, `engager`) không thuộc gói nào và không được sửa.

**Phụ thuộc:** các gói chỉ phụ thuộc vào **tên** đã chốt ở SPEC §2: agent, file, cờ, lệnh `series.py`, khoá STATE, mã P1–P8, tín hiệu. Không gói nào phải chờ gói nào.
- Gói B/C/D/E mô tả lệnh đúng như SPEC §5–§6, kể cả khi gói A chưa xong.
- Gói A làm đúng giao diện CLI và định dạng file như SPEC, kể cả khi agent chưa có.
- Gói nào thấy SPEC thiếu hoặc mâu thuẫn thì làm theo cách hợp lý nhất, ghi một dòng `QUYẾT-ĐỊNH:` trong commit message và báo cáo, không sửa file ngoài phạm vi.

## Ghi chú riêng từng gói

**A — Engine phim + TTS**
- Nguồn để đóng gói (đọc, không sửa): `/Volumes/Code/izi-company/company1/apps/vao-ca/mkt/videos/F-006-mua-chieu/` (`kit.js`, `film.js`, `mix.py`, `build.sh`, `index.html`, `tools/*`), `…/F-005-ca-doi/tools/prep.py` (`--noacc`), `…/vao-ca/mkt/series/library/tools/{batch.py,cutout.py,prompts.py}`. Thư viện ở `~/lemo-opuscar` (`core/render/*.mjs`, `core/audio/sfx.py`, `.venv`).
- Tổng quát hoá theo SPEC §5.3. Test §5.6 mục 2 bắt mọi chữ còn riêng của Vào Ca.
- **Không chép** `style_suffix.txt`, `STYLE.md` hay tài liệu `*.md` của lemo (CC BY-NC). Phải tự viết `library/style_suffix.txt`. `template/CREDITS` có thông báo MIT của phần code phỏng theo demo.
- Template phải kèm một **tập mẫu chạy được** (3 cảnh + `recap`/`black`/`stamp`, ảnh và giọng giả sinh lúc test) để test render `QUICK=1`.
- `tts.py` giữ tương thích với `make-reel.py` (`import tts`; tham số mới dạng keyword-only). Mọi test cũ của `scripts/video/tests/run.sh` phải PASS.
- Không đổi `make-reel.py`, `make-short.py`, `broll.py`, `screenrec.sh`, `fetch-assets.sh`, `voice-test.sh`.

**B — Agent mới + SERIES.md**
- Frontmatter đúng SPEC §9 (thứ tự `name`, `description`, `tools`, `model`, `effort` như agent cũ).
- Thân agent viết tiếng Việt, cùng giọng với `agents/creative.md` và `agents/localizer.md`: đọc trước, việc, không làm, mẫu báo cáo ≤20 dòng.
- `SERIES.md` theo mục lục SPEC §11.1. Định dạng file chép từ SPEC §3–§4 (đây là nguồn chuẩn cho agent).
- Không chép tài liệu lemo.

**C — Playbook cũ**
- Thêm, không viết lại phần đang đúng của make-reel và bài chữ. Thang 5 trục + A1–A10 giữ nguyên cho make-reel và bài chữ.
- `TRACKER.md`: mẫu STATE có đúng 6 khoá §12.1, danh sách tín hiệu đủ các tên §2.

**D — Agent cũ**
- Làm đúng bảng SPEC §10.
- Frontmatter: `publisher` → `model: claude-haiku-5-5`, `effort: medium`; `reviewer` → `model: claude-sonnet-5-5`, `effort: medium`; `analyst` thêm `mcp__claude-in-chrome__*` vào `tools`.
- Mục "Tập phim" của publisher viết thành các bước đánh số ngắn, máy móc, vì chạy trên Haiku.
- Description của từng agent cập nhật cho khớp vai mới.

**E — Điều phối, setup, phiên bản, README**
- `skills/mkt/SKILL.md` làm theo SPEC §12. Bảng MODEL đúng §12.2.
- Tham số mới vào dòng `$ARGUMENTS` và description.
- Cổng duyệt tuần phim 1–2 dưới công ty là `Loại: TAY` (§12.2 "Cổng").
- `mkt-setup` làm theo SPEC §13.
- `plugin.json` và `marketplace.json` đổi sang **0.5.0** cùng description mới.
- README theo SPEC §15.

**F — izi-company**
- `git -C /Volumes/Code/product/izi-company-plugin fetch origin`, tạo worktree từ `origin/main`. Nhánh local `main` đang cũ (0.5.0), đừng dùng.
- Sửa `PIPELINE.md` theo SPEC §14 mục 1–4.
- Bump **minor** từ bản trên `origin/main` (hiện 0.6.4 → 0.7.0) ở `plugin.json` và mục `izi-company` của `marketplace.json`; `izi-staff` giữ nguyên.
- Message commit kiểu `izi-company 0.7.0: …`.

## Thứ tự
1. Commit SPEC + IMPL-PLAN lên `claude/series-plan` (đã làm ở bước viết tài liệu; chưa push).
2. Tạo 5 worktree `../izi-marketing-wt-{a,b,c,d,e}` từ đầu `claude/series-plan`, giao A–E song song (chạy nền). Cùng lúc làm F trong repo izi-company.
3. Gói nào xong thì điều phối `git merge --no-ff` nhánh đó vào `claude/series-plan`. Thứ tự gộp gợi ý: A → B → C → D → E. Không có xung đột vì file độc quyền.
4. Chạy §Kiểm trên `claude/series-plan`.
5. Một agent soát chéo độc lập: đọc toàn bộ diff `main...claude/series-plan` + SPEC, **chỉ** báo lệch tên/luồng/định dạng giữa SPEC, agent, playbook, điều phối, script. Điều phối giao lại đúng gói để sửa, trên nhánh tích hợp hoặc worktree của gói.
6. Push `claude/series-plan`, mở PR vào `main` (như PR #1–#9), gộp, xoá worktree tạm. F làm tương tự trong repo izi-company (PR riêng).
7. Cài lên máy: `claude plugin marketplace update izi-marketing` + `claude plugin update izi-marketing@izi-marketing`; `claude plugin marketplace update izi-company` + `claude plugin update izi-company@izi-company`.
8. Gói G (vận hành): Vào Ca `series init --adopt` → showrunner adopt + week (Tập 7, WK-02) → anh duyệt F-001…F-006, WK-02. Đọc lại các câu model phụ của F-005/F-006 sau 07/12 15:00. Tập 7 (13/12) là tập đầu dựng bằng 0.5.0. Geomsu `series init` → bootstrap → 3 tập đệm chờ kênh.

## Kiểm
Chạy ở gốc repo izi-marketing trên `claude/series-plan` sau khi gộp đủ A–E:
- `bash plugins/izi-marketing/scripts/video/tests/run.sh` → `PASS n/n`: mọi test cũ + test TTS mới (SPEC §6.8).
- `bash plugins/izi-marketing/scripts/series/tests/run.sh` → `PASS n/n`: SPEC §5.6 mục 1–9 luôn chạy, mục 10 (render `QUICK=1`) chạy vì máy có `~/lemo-opuscar` + `.venv`; SKIP chỉ được phép trên máy không có LIB.
- `python3 -m py_compile` mọi `.py` dưới `plugins/izi-marketing/scripts/`.
- `bash -n` mọi `.sh` dưới `plugins/izi-marketing/scripts/` (gồm `template/build.sh`, `template/tools/*.sh`).
- `node --check` mọi `.js` dưới `scripts/series/template/` (chép tạm sang `.mjs` vì là ES module dùng `import` + top-level `await`).
- Frontmatter `agents/showrunner.md`, `agents/director.md` hợp lệ: đủ `name`/`description`/`tools`/`model`/`effort`, `name` trùng tên file. Model/effort đúng SPEC §2: showrunner `claude-opus-5-5`/`high`, director `claude-sonnet-5-5`/`medium`, publisher `claude-haiku-5-5`/`medium`, reviewer `claude-sonnet-5-5`/`medium`; analyst có `mcp__claude-in-chrome__*`.
- JSON hợp lệ: `python3 -m json.tool` cho `plugins/izi-marketing/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `hooks/hooks.json`, và mọi `.json` trong `scripts/series/` (fixture, template). Phiên bản `0.5.0` khớp ở plugin.json và marketplace.json.
- Nhất quán tên: mỗi tên dưới đây phải xuất hiện đúng chính tả ở SPEC và ở các file liên quan (agent, playbook, skill, script). Không được có biến thể (vd `SERIES_TIME`, `IMG_BUDGET`, `--fallback_model`, `WK-1`):
  ```
  grep -rnoE "showrunner|director|SERIES_SLOT|SERIES_WEEK|SERIES_HUMAN_UNTIL|SERIES_STATUS|IMG_BUDGET_MONTH|SERIES\.json|episode\.json|SERIES-NOTES\.md|FACTS\.tsv|weeks/WK-|series\.py (init|new|scaffold|check|merge|cost|status)|--fallback-model|--usage|quota_day|NEED_CASTING|TTS_QUOTA|BUDGET_OVER|FALLBACK_LINES|WK_READY|SEASON_NEW|SLOT_SHIFT|SERIES_DECISION|\bP[1-8]\b|episode\.mp4|render\.json|L-xxx" plugins/izi-marketing docs/2026-12-06-series-SPEC.md | sort | uniq -c
  ```
  Thêm vài grep phủ định: `grep -rn "Say in a" plugins/izi-marketing/scripts/video/tts.py` không ra gì; `grep -rniE "vào ca|chuyện làm ca|0B8A3E" plugins/izi-marketing/scripts/series/template` không ra gì; `grep -rn "style_suffix" plugins/izi-marketing` chỉ trỏ tới `scripts/series/library/style_suffix.txt`.
- `claude plugin validate plugins/izi-marketing` và `claude plugin validate .` (marketplace) → không lỗi.
- izi-company (gói F): `python3 -m json.tool` cho plugin.json và marketplace.json; phiên bản minor mới khớp hai nơi; `grep -n "IMG_BUDGET_MONTH\|duyệt phim\|WK-03\|SERIES_STATUS" plugins/izi-company/skills/company-playbook/PIPELINE.md` có đủ các dòng của SPEC §14; `claude plugin validate plugins/izi-company`.
