# PLAN — triển khai SPEC 2026-12-05 (izi-marketing 0.4.0)

Nhánh tích hợp: `claude/viral-content` (từ `main` 131dfca). Mỗi gói việc chạy trong một git worktree + nhánh riêng tách từ commit SPEC, **file không giao nhau** → gộp không xung đột. Mỗi gói commit khi xong (một hoặc vài commit). Điều phối gộp từng nhánh vào `claude/viral-content`, chạy kiểm, rồi push + PR.

| Gói | Agent | Nhánh / worktree | File được sửa (độc quyền) | Mục SPEC |
|---|---|---|---|---|
| A — Engine video | general-purpose (Opus) | `claude/viral-a-engine` · `../izi-marketing-wt-a` | `plugins/izi-marketing/scripts/video/**` (mới: make-reel.py, tts.py, broll.py, screenrec.sh, fetch-assets.sh, voice-test.sh, tests/; sửa check-tools.sh) | §2 |
| B — Playbook | general-purpose (Opus) | `claude/viral-b-playbook` · `../izi-marketing-wt-b` | `plugins/izi-marketing/skills/mkt-playbook/**` | §5 (REVIEW.md), §6, §7, §8, bảng vai trong SKILL.md |
| C — Agent mới | general-purpose (Opus) | `claude/viral-c-agents-new` · `../izi-marketing-wt-c` | `plugins/izi-marketing/agents/{creative,koc,localizer}.md` | §4 |
| D — Agent cũ | general-purpose (Opus) | `claude/viral-d-agents-old` · `../izi-marketing-wt-d` | `plugins/izi-marketing/agents/{video,reviewer,researcher,community,strategist,writer,analyst,publisher,engager,designer}.md` | §5 (reviewer), §9 |
| E — Điều phối, setup, phiên bản | general-purpose (Opus) | `claude/viral-e-orch` · `../izi-marketing-wt-e` | `plugins/izi-marketing/skills/mkt/SKILL.md`, `skills/mkt-setup/SKILL.md`, `.claude-plugin/plugin.json`, `/.claude-plugin/marketplace.json`, `README.md` | §10, §11, §13 |
| F — izi-company | điều phối tự làm | repo izi-company-plugin, nhánh `claude/mkt-koc-free-keys` | `plugins/izi-company/skills/company-playbook/PIPELINE.md` | §12 |
| G — Dừng nội dung cũ (vận hành) | izi-marketing:publisher | workspace company1 (không phải code) | `apps/*/mkt/POSTS.md`, evidence | §1.1 |

Phụ thuộc: chỉ phụ thuộc vào **tên** (agent, file, cờ, CLI) đã chốt trong SPEC — không gói nào chờ gói nào. Gói nào thấy SPEC thiếu/mâu thuẫn → làm theo cách hợp lý nhất, ghi một dòng `QUYẾT-ĐỊNH:` trong commit message và báo cáo, không sửa file ngoài phạm vi.

## Thứ tự
1. Commit SPEC + PLAN lên `claude/viral-content`.
2. Tạo 5 worktree, giao A–E song song (nền). Làm F song song.
3. Mỗi gói xong → điều phối `git merge --no-ff` vào `claude/viral-content`.
4. Kiểm (§Kiểm).
5. Một agent soát chéo độc lập (đọc toàn bộ diff, chỉ báo lỗi nhất quán tên/luồng) → sửa.
6. Bump đã có ở E; push `claude/viral-content`, mở PR, gộp vào `main` (theo cách các PR #1–#6 trước đã làm), xoá worktree tạm; `claude plugin marketplace update izi-marketing` + `claude plugin update izi-marketing@izi-marketing` để máy dùng bản mới.
7. Sau khi cài: chạy `/mkt-setup check`-tương đương cho 2 app (chép script mới, fetch-assets, voice-test) và làm lại 2 video mẫu/app bằng pipeline mới để anh so.

## Kiểm
- `bash plugins/izi-marketing/scripts/video/tests/run.sh` → `PASS n/n`.
- `python3 -m py_compile` mọi file .py; `bash -n` mọi .sh.
- Frontmatter 3 agent mới hợp lệ (name/description/tools/model/effort) giống agent cũ.
- Nhất quán tên: grep `creative|koc|localizer|make-reel|render.json|brief.md|loc.md|SWIPE|A1…A10|V1…V10` khớp giữa SPEC, playbook, agent, điều phối.
- JSON hợp lệ: plugin.json, marketplace.json (`python3 -m json.tool`).
- `claude plugin validate` nếu có.
