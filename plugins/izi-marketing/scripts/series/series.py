#!/usr/bin/env python3
"""series.py — sổ phim (mkt/series/) và thư mục tập (mkt/videos/F-<nnn>-<slug>/) cho phim manga nhiều tập của izi-marketing.

Chỉ dùng thư viện chuẩn, Python ≥ 3.9. Chép sang app ở mkt/bin/series/series.py. Không bao giờ in giá trị khoá.

Lệnh (--mkt mặc định "mkt"):
  init     --mkt mkt [--title T] [--hashtag H] --sign S --app-names "A,B" --lang vi|ko|ja --country vn --accent "#RRGGBB" [--adopt]
           tạo mkt/series/ (SERIES.json, BIBLE/SEASON-1/CONTINUITY khung, FACTS.tsv header, COST.md có marker, library/INDEX.md khung,
           library/prompts/_suffix.txt, weeks/, casting/, voice-cast/, characters/, archive/). Không bao giờ ghi đè file đã có.
           --adopt (sổ có sẵn): chỉ thêm SERIES.json, FACTS.tsv, weeks/, casting/ và marker COST. In JSON tóm tắt
           (thiếu --title/--hashtag → "todo": showrunner đặt ở bootstrap). Bắt buộc: --sign, --app-names, --accent.
  new      --mkt mkt --n 7 --slug doi-ca --title "Đổi ca" [--next-title …] [--wk WK-01] [--air ISO] [--season S] [--e E]
           tạo videos/F-007-doi-ca/ + episode.json + SCRIPT.md khung; thư mục đã có thì chỉ cập nhật episode.json.
  scaffold <dir> [--force-engine]
           chép template/ vào thư mục tập, không ghi đè; --force-engine chỉ ghi đè kit.js, index.html, CREDITS, tools/* (trừ tools/beats.py,
           tools/images.txt). Làm mới episode.json.series từ SERIES.json.
  check    <dir> [--script] [--air ISO] [--json]
           kiểm tự động (P1–P8, NEED_CASTING); có trượt cứng → exit 6.
  merge    --mkt mkt <notes…>
           gộp SERIES-NOTES.md / casting/<id>-NOTES.md vào CONTINUITY.md, FACTS.tsv, library/INDEX.md, COST.md (khoá mkt/series/.lock).
  cost     --mkt mkt month [--month YYYY-MM]
           --mkt mkt add --notes <file> --kind img_batch|img_std|tts --n N --what "…"
           --mkt mkt check --img <số hình> [--kind img_batch]      (exit 5 khi vượt trần IMG_BUDGET_MONTH)
  status   --mkt mkt [--json]

Mã thoát: 0 ok · 2 sai tham số · 5 vượt trần ảnh · 6 kiểm thấy trượt cứng · 8 khoá sổ đang bận (>60 s, đổi bằng env SERIES_LOCK_WAIT).
"""
import argparse, datetime, glob, json, os, re, shutil, sys, time, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "template")
STYLE_SUFFIX = os.path.join(HERE, "library", "style_suffix.txt")

COST_MARKER = "<!-- series.py: bảng tháng bên dưới, đừng sửa tay -->"
FACTS_HEADER = "key\tđúng\tsai_regex\ttừ_tập\tghi_chú"
NOTES_COST_HEADER = "| Ngày giờ | Việc | Loại | Số lần | Đơn giá ₫ | Thành tiền ₫ |"
COST_TABLE_HEADER = "| # | Ngày giờ | Nguồn | Việc | Loại | Số lần | Đơn giá ₫ | Thành tiền ₫ |"
COST_KINDS = ("img_batch", "img_std", "tts")
DEFAULT_BUDGET = 300000
ID_RE = re.compile(r"^[a-z][a-z0-9]{1,15}$")
EP_DIR_RE = re.compile(r"^F-(\d{3})(?:-|$)")
FORCE_ENGINE = ("kit.js", "index.html", "CREDITS")
NEVER_FORCE = ("film.js", "mix.py", "build.sh", "tools/beats.py", "tools/images.txt")
TZ = {"vn": "Asia/Ho_Chi_Minh", "kr": "Asia/Seoul", "ko": "Asia/Seoul", "jp": "Asia/Tokyo", "ja": "Asia/Tokyo", "th": "Asia/Bangkok",
      "id": "Asia/Jakarta", "ph": "Asia/Manila", "sg": "Asia/Singapore", "my": "Asia/Kuala_Lumpur", "tw": "Asia/Taipei",
      "us": "America/New_York", "gb": "Europe/London", "uk": "Europe/London", "au": "Australia/Sydney", "in": "Asia/Kolkata"}

LANG_DEFAULTS = {
    "vi": {"fonts": {"balloon": "Noto Serif:wght@900", "heavy": "Be Vietnam Pro:wght@900", "sfx": "Dela Gothic One",
                     "label": "Barlow Condensed:ital,wght@1,800", "hand": "Patrick Hand"},
           "labels": {"corner": "{TITLE} · TẬP {n}", "recap": "TẬP {n}", "stamp": "{TITLE}|#{n}", "next": "Tập {n} · {title}",
                      "flashback": "{k} NĂM TRƯỚC"},
           "readcheck": {"latin_cps": 17, "cjk_cps": 4.5, "pad": 0.8, "min": 1.5}},
    "ko": {"fonts": {"balloon": "Noto Serif KR:wght@900", "heavy": "Black Han Sans", "sfx": "Black Han Sans",
                     "label": "Noto Sans KR:wght@900", "hand": "Gaegu"},
           "labels": {"corner": "{TITLE} · {n}화", "recap": "{n}화", "stamp": "{TITLE}|#{n}", "next": "{n}화 · {title}",
                      "flashback": "{k}년 전"},
           "readcheck": {"latin_cps": 17, "cjk_cps": 7, "pad": 0.8, "min": 1.5}},
    "ja": {"fonts": {"balloon": "Noto Serif JP:wght@900", "heavy": "Dela Gothic One", "sfx": "Dela Gothic One",
                     "label": "Noto Sans JP:wght@900", "hand": "Yomogi"},
           "labels": {"corner": "{TITLE} · 第{n}話", "recap": "第{n}話", "stamp": "{TITLE}|#{n}", "next": "第{n}話 · {title}",
                      "flashback": "{k}年前"},
           "readcheck": {"latin_cps": 17, "cjk_cps": 6, "pad": 0.8, "min": 1.5}},
}


class Fail(Exception):
    def __init__(self, msg, code=2):
        super().__init__(msg); self.code = code


def die(msg, code=2):
    raise Fail(msg, code)


# ───────────────────────── tiện ích chung ─────────────────────────
def nfc(s):
    return unicodedata.normalize("NFC", s or "")


def read(p, default=None):
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        if default is not None: return default
        raise


def write(p, text):
    """Ghi nguyên tử (file tạm + đổi tên)."""
    os.makedirs(os.path.dirname(os.path.abspath(p)) or ".", exist_ok=True)
    tmp = p + ".tmp%d" % os.getpid()
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, p)


def write_if_changed(p, text):
    if os.path.exists(p) and read(p) == text: return False
    write(p, text); return True


def load_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def dump_json(p, obj):
    write(p, json.dumps(obj, ensure_ascii=False, indent=1) + "\n")


def out(obj):
    print(json.dumps(obj, ensure_ascii=False))


def now():
    return datetime.datetime.now()


def stamp_now():
    return now().strftime("%Y-%m-%d %H:%M")


def parse_iso(s):
    """ISO 8601 → datetime có múi giờ (không ghi múi → giờ máy)."""
    if not s: return None
    s = s.strip().replace("Z", "+00:00")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}", s): s = s.replace(" ", "T")
    try:
        d = datetime.datetime.fromisoformat(s)
    except ValueError:
        die(f"thời điểm không đúng ISO 8601: {s!r}")
    return d if d.tzinfo else d.astimezone()


def zoned(s, tzname):
    """'YYYY-MM-DD HH:MM' (giờ địa phương của series, như POSTS.md) hoặc ISO → ISO có múi giờ của series."""
    s = (s or "").strip()
    if not s: return None
    try:
        d = datetime.datetime.fromisoformat(s.replace("Z", "+00:00").replace(" ", "T", 1) if re.match(r"\d{4}-\d{2}-\d{2} \d", s) else s.replace("Z", "+00:00"))
    except ValueError:
        return s
    if d.tzinfo is None:
        try:
            from zoneinfo import ZoneInfo
            d = d.replace(tzinfo=ZoneInfo(tzname))
        except Exception:
            d = d.astimezone()
    return d.isoformat()


def to_int(s, default=0):
    d = re.sub(r"[^\d-]", "", str(s or ""))
    try:
        return int(d) if d not in ("", "-") else default
    except ValueError:
        return default


def vnd(x):
    return f"{int(x):,}".replace(",", ".")


def split_row(line):
    """Một dòng bảng markdown → các ô (bỏ ô rỗng hai đầu). Không tách ở `\\|` hay `|` nằm trong `…`."""
    s = line.strip()
    if not s.startswith("|"): return None
    cells, cur, tick, i = [], "", False, 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur += "|"; i += 2; continue
        if c == "`": tick = not tick
        if c == "|" and not tick:
            cells.append(cur); cur = ""
        else:
            cur += c
        i += 1
    if cur.strip(): cells.append(cur)
    cells = cells[1:] if cells and cells[0].strip() == "" else cells
    return [c.strip() for c in cells]


def is_sep(cells):
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells if c)


def tables(text):
    """Mọi bảng trong đoạn văn (bỏ phần trong khối ```): [(header_cells, [row_cells…])]."""
    res, cur, fence = [], None, False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence; cur = None; continue
        if fence: continue
        cells = split_row(line)
        if cells is None:
            cur = None; continue
        if cur is None:
            cur = (cells, []); res.append(cur); continue
        if is_sep(cells): continue
        cur[1].append(cells)
    return res


def col(header, *prefixes):
    for i, h in enumerate(header):
        hh = h.strip("* `").lower()
        if any(hh.startswith(p.lower()) for p in prefixes): return i
    return None


def sections(text, level=2):
    """'## Tên' (ngoài khối ```) → {tên: thân}; giữ thứ tự. Tên = phần sau '## '."""
    mark = "#" * level + " "
    res, name, buf, fence = {}, None, [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"): fence = not fence
        if not fence and line.startswith(mark):
            if name is not None: res[name] = "\n".join(buf)
            name, buf = line[len(mark):].strip(), []
            continue
        if name is not None: buf.append(line)
    if name is not None: res[name] = "\n".join(buf)
    return res


def find_section(secs, prefix):
    for k, v in secs.items():
        if k.lower().startswith(prefix.lower()): return v
    return None


def code_block(body):
    """Nội dung khối ``` (hoặc ````) đầu tiên trong thân; không có → None."""
    if body is None: return None
    m = re.search(r"^(`{3,})[^\n]*\n(.*?)^\1\s*$", body, re.S | re.M)
    return m.group(2) if m else None


def empty_marker(s):
    return s is None or s.strip() in ("", "(không)", "(none)", "none", "-")


# ───────────────────────── mkt / sổ phim ─────────────────────────
class Mkt:
    def __init__(self, mkt):
        self.mkt = os.path.abspath(mkt)
        self.series = os.path.join(self.mkt, "series")
        self.videos = os.path.join(self.mkt, "videos")
        self.library = os.path.join(self.series, "library")

    def p(self, *a):
        return os.path.join(self.series, *a)

    def sj(self, required=True):
        p = self.p("SERIES.json")
        if not os.path.exists(p):
            if required: die(f"chưa có {p} (chạy series.py init trước)")
            return {}
        return load_json(p)

    def state(self, key, default=None):
        txt = read(os.path.join(self.mkt, "STATE.md"), "")
        for line in txt.splitlines():
            m = re.match(rf"^\s*{re.escape(key)}\s*:\s*(\S+)", line)
            if m: return m.group(1)
        return default

    def budget(self):
        v = to_int(self.state("IMG_BUDGET_MONTH"), -1)
        return v if v >= 0 else DEFAULT_BUDGET

    def episodes(self):
        res = []
        for d in sorted(glob.glob(os.path.join(self.videos, "F-*"))):
            m = EP_DIR_RE.match(os.path.basename(d))
            if not m or not os.path.isdir(d): continue
            ep = None
            if os.path.exists(os.path.join(d, "episode.json")):
                try: ep = load_json(os.path.join(d, "episode.json"))
                except ValueError: ep = None
            n = int(m.group(1))
            res.append({"n": n, "id": f"F-{n:03d}", "dir": d, "ep": ep})
        return sorted(res, key=lambda e: e["n"])

    def episode_dir(self, n):
        for e in self.episodes():
            if e["n"] == n: return e["dir"]
        return None

    def characters(self):
        res = {}
        for f in sorted(glob.glob(self.p("characters", "*.md"))):
            cid = os.path.basename(f)[:-3]
            res[cid] = parse_character(f)
        return res


def parse_character(path):
    txt = nfc(read(path))
    lines = txt.splitlines()
    c = {"id": os.path.basename(path)[:-3], "name": "", "engine": "", "voice": "", "tags": "", "refs": [], "lock": "", "forbidden": [],
         "path": path}
    if lines and lines[0].startswith("# "):
        c["name"] = re.split(r"\s+[—–-]\s+", lines[0][2:].strip(), 1)[0].strip()
    for line in lines:
        if re.match(r"^\s*ID\s*:", line):
            for part in line.split("·"):
                if ":" not in part: continue
                k, v = part.split(":", 1); k = k.strip().lower(); v = v.strip()
                if k == "id" and v: c["id"] = v
                elif k.startswith("giọng"):
                    if "/" in v: c["engine"], c["voice"] = [x.strip() for x in v.split("/", 1)]
                    else: c["voice"] = v
                elif k.startswith("thẻ"): c["tags"] = v
        if re.match(r"^\s*Refs\s*:", line):
            c["refs"] = [os.path.splitext(os.path.basename(x.strip()))[0] for x in line.split(":", 1)[1].split(",") if x.strip()]
    secs = sections(txt)
    lock = code_block(find_section(secs, "Prompt khoá") or find_section(secs, "Prompt khóa"))
    c["lock"] = (lock or "").strip()
    forb = find_section(secs, "Cấm vẽ")
    if forb:
        for line in forb.splitlines():
            m = re.match(r"^\s*[-*]\s+(.*)$", line)
            if not m: continue
            ph = re.split(r"\s{2,}|\t", m.group(1).strip(), 1)[0].strip().strip("`\"'")
            if ph: c["forbidden"].append(ph)
    return c


def series_from_episode(ep_dir):
    """Thư mục tập → Mkt (theo episode.json.library = ../../series/library)."""
    ep = load_json(os.path.join(ep_dir, "episode.json"))
    lib = os.path.normpath(os.path.join(ep_dir, ep.get("library") or "../../series/library"))
    return Mkt(os.path.dirname(os.path.dirname(lib))), ep


# ───────────────────────── notes (SERIES-NOTES.md / casting) ─────────────────────────
NOTES_SKELETON = """MERGED: no
# {src} → sổ phim
## CONTINUITY
(không)
## FACTS
(không)
## INDEX
(không)
## COST
{cost_header}
|---|---|---|---|---|---|
## CHARACTERS
(không)
## ĐỀ NGHỊ
(không)
"""


def notes_skeleton(src):
    return NOTES_SKELETON.format(src=src, cost_header=NOTES_COST_HEADER)


def notes_source(text, path):
    for line in text.splitlines()[:5]:
        m = re.match(r"^#\s+(F-\d{3}|cast-[a-z][a-z0-9]*)\b", line.strip())
        if m: return m.group(1)
    base = os.path.basename(os.path.dirname(os.path.abspath(path)))
    m = EP_DIR_RE.match(base)
    if m: return f"F-{int(m.group(1)):03d}"
    m = re.match(r"^([a-z][a-z0-9]*)-NOTES\.md$", os.path.basename(path))
    if m: return f"cast-{m.group(1)}"
    return "?"


def notes_merged_flag(text):
    first = text.splitlines()[0].strip() if text.strip() else ""
    if not first.startswith("MERGED:"): return None
    return first.split(":", 1)[1].strip()


def notes_cost_rows(text):
    body = sections(text).get("COST")
    rows = []
    if body is None: return rows
    for header, rr in tables(body):
        ia, iw, ik, i_n, iu, it = (col(header, "Ngày"), col(header, "Việc"), col(header, "Loại"), col(header, "Số lần"),
                                   col(header, "Đơn giá"), col(header, "Thành tiền"))
        if ik is None: continue
        for r in rr:
            g = lambda i: r[i] if i is not None and i < len(r) else ""
            kind = g(ik).strip("` ")
            if kind not in COST_KINDS: continue
            n = to_int(g(i_n)); unit = to_int(g(iu)); total = to_int(g(it), n * unit)
            rows.append({"at": g(ia).strip(), "what": g(iw), "kind": kind, "n": n, "unit": unit, "total": total})
    return rows


def unmerged_notes(m):
    files = sorted(glob.glob(os.path.join(m.videos, "F-*", "SERIES-NOTES.md"))) + sorted(glob.glob(m.p("casting", "*-NOTES.md")))
    res = []
    for f in files:
        t = read(f, "")
        if notes_merged_flag(t) == "no": res.append((f, t))
    return res


def notes_add_cost(path, src, kind, n, unit, what, at=None):
    """Thêm một dòng vào mục ## COST của notes (tạo notes/mục nếu chưa có)."""
    text = read(path, "") or notes_skeleton(src)
    row = f"| {at or stamp_now()} | {what} | {kind} | {n} | {unit} | {n * unit} |"
    lines = text.splitlines()
    idx = next((i for i, l in enumerate(lines) if l.strip() == "## COST"), None)
    if idx is None:
        lines += ["## COST", NOTES_COST_HEADER, "|---|---|---|---|---|---|", row]
    else:
        end = next((j for j in range(idx + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
        body = lines[idx + 1:end]
        if not any("Loại" in l and l.strip().startswith("|") for l in body):
            body = [l for l in body if not empty_marker(l)] + [NOTES_COST_HEADER, "|---|---|---|---|---|---|"]
        while body and not body[-1].strip(): body.pop()
        body.append(row)
        lines = lines[:idx + 1] + body + lines[end:]
    write(path, "\n".join(lines) + "\n")
    return row


def notes_add_index(path, src, sub, row):
    """Thêm dòng vào khối ```text của mục ## INDEX, dưới '### <sub>' (tạo khối/mục nếu chưa có)."""
    text = read(path, "") or notes_skeleton(src)
    lines = text.splitlines()
    idx = next((i for i, l in enumerate(lines) if l.strip() == "## INDEX"), None)
    if idx is None:
        lines.append("## INDEX"); idx = len(lines) - 1
    end = next((j for j in range(idx + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
    body = lines[idx + 1:end]
    block = code_block("\n".join(body))
    inner = block.splitlines() if block is not None else []
    keep = [] if block is not None else [l for l in body if l.strip() and not empty_marker(l)]
    if f"### {sub}" not in [l.strip() for l in inner]:
        inner += [f"### {sub}"] + (["| file | lần | lý do |", "|---|---|---|"] if sub == "Loại" else [])
    k = [l.strip() for l in inner].index(f"### {sub}")
    e = next((j for j in range(k + 1, len(inner)) if inner[j].startswith("### ")), len(inner))
    inner = inner[:e] + [row] + inner[e:]
    if block is not None:
        s0 = next(i for i, l in enumerate(body) if l.lstrip().startswith("```"))
        s1 = next(i for i in range(s0 + 1, len(body)) if body[i].lstrip().startswith("```"))
        new_body = body[:s0] + ["```text"] + inner + ["```"] + body[s1 + 1:]
    else:
        new_body = keep + ["```text"] + inner + ["```"]
    lines = lines[:idx + 1] + new_body + lines[end:]
    write(path, "\n".join(lines) + "\n")


# ───────────────────────── COST.md ─────────────────────────
def cost_parse(text):
    if COST_MARKER in text:
        head, body = text.split(COST_MARKER, 1)
    else:
        head, body = text.rstrip("\n") + "\n\n", ""
    months, cur = {}, None
    for line in body.splitlines():
        m = re.match(r"^## (\d{4}-\d{2})\s*$", line)
        if m:
            cur = months.setdefault(m.group(1), {"rows": [], "extra": []}); continue
        if cur is None: continue
        cells = split_row(line)
        if cells is not None:
            if is_sep(cells) or (cells and cells[0] == "#"): continue
            if len(cells) >= 8:
                cur["rows"].append({"at": cells[1], "src": cells[2], "what": cells[3], "kind": cells[4], "n": to_int(cells[5]),
                                    "unit": to_int(cells[6]), "total": to_int(cells[7])})
            continue
        if line.startswith("Ảnh tháng:"): continue
        if line.strip(): cur["extra"].append(line)
    return head, months


def cost_render(head, months, budget):
    out_lines = [head.rstrip("\n"), "", COST_MARKER] if head.strip() else [COST_MARKER]
    for mo in sorted(months):
        rows = sorted(months[mo]["rows"], key=lambda r: r["at"])
        img = sum(r["total"] for r in rows if r["kind"].startswith("img"))
        tts = sum(r["total"] for r in rows if r["kind"] == "tts")
        out_lines += ["", f"## {mo}", COST_TABLE_HEADER, "|---|---|---|---|---|---|---|---|"]
        for i, r in enumerate(rows, 1):
            out_lines.append(f"| {i} | {r['at']} | {r['src']} | {r['what']} | {r['kind']} | {r['n']} | {r['unit']} | {r['total']} |")
        out_lines.append(f"Ảnh tháng: ₫{vnd(img)} / trần IMG_BUDGET_MONTH ₫{vnd(budget)} · TTS tháng: ₫{vnd(tts)} · Tổng: ₫{vnd(img + tts)}")
        out_lines += months[mo]["extra"]
    return "\n".join(out_lines) + "\n"


def month_of(at):
    m = re.match(r"(\d{4}-\d{2})", at or "")
    return m.group(1) if m else now().strftime("%Y-%m")


def cost_month(m, month=None):
    month = month or now().strftime("%Y-%m")
    _, months = cost_parse(read(m.p("COST.md"), ""))
    rows = months.get(month, {"rows": []})["rows"]
    img = sum(r["total"] for r in rows if r["kind"].startswith("img"))
    tts = sum(r["total"] for r in rows if r["kind"] == "tts")
    pending = 0
    for _, t in unmerged_notes(m):
        for r in notes_cost_rows(t):
            if r["kind"].startswith("img") and month_of(r["at"]) == month: pending += r["total"]
    budget = m.budget()
    left = budget - img - pending
    return {"month": month, "img": img, "tts": tts, "pending_img": pending, "budget": budget, "left": left, "over": left < 0}


def unit_price(sj, kind):
    c = sj.get("cost") or {}
    return int({"img_batch": c.get("img_batch", 1000), "img_std": c.get("img_std", 2000), "tts": c.get("tts_line", 100)}[kind])


def cost_check(m, n_img, kind="img_batch"):
    """→ (ok, info). Dùng chung cho batch.py."""
    sj = m.sj()
    cm = cost_month(m)
    need = n_img * unit_price(sj, kind)
    after = cm["budget"] - cm["img"] - cm["pending_img"] - need
    info = {"month": cm["month"], "img": cm["img"], "pending_img": cm["pending_img"], "need": need, "budget": cm["budget"],
            "left_after": after, "ok": after >= 0}
    return after >= 0, info


# ───────────────────────── khoá sổ ─────────────────────────
class Lock:
    def __init__(self, path):
        self.path = path; self.wait = float(os.environ.get("SERIES_LOCK_WAIT", "60"))

    def __enter__(self):
        end = time.time() + self.wait
        while True:
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, f"{os.getpid()} {stamp_now()}\n".encode()); os.close(fd); return self
            except FileExistsError:
                try:
                    pid = int((read(self.path, "") or "0").split()[0])
                except (ValueError, IndexError):
                    pid = 0
                alive = False
                if pid > 0:
                    try: os.kill(pid, 0); alive = True
                    except PermissionError: alive = True
                    except OSError: alive = False
                if not alive:
                    try: os.remove(self.path)
                    except OSError: pass
                    continue
                if time.time() > end: die(f"khoá sổ đang bận: {self.path} (pid {pid})", 8)
                time.sleep(0.3)

    def __exit__(self, *a):
        try: os.remove(self.path)
        except OSError: pass


# ───────────────────────── init ─────────────────────────
def bible_skeleton(title):
    return f"""# BIBLE — {title or '(tên phim: showrunner đặt)'}

## 1. Một câu

## 2. Thế giới
| Nhân vật | Vai | Từ tập | Hồ sơ | Giọng |
|---|---|---|---|---|

## 3. Giọng phim

## 3b. Luật drama
1. ~70% hài / 30% drama tính trên cả mùa (tập ấm được tới 45%); mỗi tập có ≥2 gag tự buồn cười khi xem lẻ.
2. Hook 2 s là hồi tưởng tập trước.
3. Cliffhanger bắt buộc, sau đó 0,4 s đen lặng rồi con dấu.
4. Phản diện lịch sự và thua vì bằng chứng.
5. Giải quyết bằng minh bạch, không nói khẩu hiệu.
6. Không bạo lực, không sến, khóc thật ≤2 s.
7. Hình drama có ngữ pháp riêng; chuyển hài–drama ≤3 lần một tập.
8. Bí mật nào cũng có vật chứng vẽ được.

## 4. Luật cứng
Không tên app, không quảng cáo, không demo app, không CTA trong thân phim; thương hiệu chỉ ở con dấu cuối; một màu điểm; nhân vật đúng người nước đó; trang phục khoá; chữ đủ dấu; gắn nhãn AI.

## 5. Cách làm một tập

## 6. Khung cố định
Nhãn góc frame 0 · hồi tưởng 0–2 s · khung cliffhanger · đen 0,4 s · con dấu + chữ ký + dòng `Tập n+1 · <tên>` · câu cửa miệng.
"""


def season_skeleton(title):
    return f"""# SEASON-1 — {title or '(tên phim)'}

Mâu thuẫn mùa:

## Tuyến ngầm
1.

## Dàn tập
| # | Tên | Giọng (hài/ấm/drama) | Tình huống hài | Cú drama | Cliffhanger | Ai xuất hiện | Hình mới (≤3) |
|---|---|---|---|---|---|---|---|
"""


def continuity_skeleton(title):
    return f"""# CONTINUITY — {title or '(tên phim)'}

Chỉ `series.py merge` ghi file này (từ SERIES-NOTES.md của tập đã duyệt).

## Cố định từ đầu
"""


def index_skeleton(title):
    return f"""# Kho hình — {title or '(tên phim)'}

| Thư mục | Nội dung |
|---|---|
| `raw/` | hình gốc Gemini (nhân vật trên nền xanh thuần #00FF00; vật màu điểm vẽ đỏ thuần) — giữ trong git |
| `cut/` | nhân vật đã tách nền (cutout.py) |
| `refs/` | ảnh tham chiếu nhân vật, 768 px |
| `prompts/` | prompt từng hình + `_suffix.txt` |
| `rejected/` | hình loại |

## Bối cảnh
| File | Khung | Mô tả | Hướng | Ghi chú soát |
|---|---|---|---|---|

## Hình riêng theo tập

## Loại (rejected/)
| file | lần | lý do |
|---|---|---|
"""


def cost_skeleton(title):
    return f"""# COST — chi Gemini cho phim {title or ''}

Đơn giá ước theo SERIES.json (cost). Mỗi lần gọi ảnh (kể cả lần hỏng có tính phí) và mỗi lượt lồng tiếng ghi một dòng; lần 429 không ghi.

{COST_MARKER}
"""


def cmd_init(a):
    m = Mkt(a.mkt)
    lang = a.lang
    if lang not in LANG_DEFAULTS: die(f"--lang phải là vi | ko | ja (đang: {lang})")
    if not a.sign: die("thiếu --sign (chữ ký ở con dấu = tên app)")
    if not a.app_names: die('thiếu --app-names "Tên app,Ten app,package"')
    if not a.accent or not re.fullmatch(r"#[0-9A-Fa-f]{6}", a.accent): die('thiếu hoặc sai --accent "#RRGGBB"')
    d = LANG_DEFAULTS[lang]
    title = nfc(a.title or "").strip()
    sj = {"version": 1, "title": title, "title_upper": title.upper(), "hashtag": (a.hashtag or "").lstrip("#"), "sign": nfc(a.sign),
          "app_names": [nfc(x).strip() for x in a.app_names.split(",") if x.strip()], "lang": lang, "country": a.country.lower(),
          "style": "manga-panels", "size": [1080, 1920], "fps": 24,
          "colors": {"paper": "#F3F0E8", "ink": "#121212", "accent": a.accent.upper(), "source_accent": "red"},
          "fonts": dict(d["fonts"]), "labels": dict(d["labels"]), "readcheck": dict(d["readcheck"]),
          "tts": {"engine": "gemini", "model": "gemini-3.8-flash-tts", "fallback_model": "gemini-3.1-flash-tts-preview", "daily_limit": 100},
          "image": {"model": "gemini-3.1-flash-image", "max_new_per_episode": 3, "max_regen": 2},
          "cost": {"currency": "VND", "img_batch": 1000, "img_std": 2000, "tts_line": 100},
          "episode": {"min_s": 30, "target_s": [38, 46], "max_s": 60}}
    created, kept = [], []

    def mk(rel, content=None):
        p = m.p(rel)
        if rel.endswith("/"):
            if os.path.isdir(p): kept.append(rel)
            else: os.makedirs(p, exist_ok=True); created.append(rel)
            return
        if os.path.exists(p): kept.append(rel); return
        if callable(content): content = content()
        write(p, content); created.append(rel)

    os.makedirs(m.series, exist_ok=True)
    mk("SERIES.json", json.dumps(sj, ensure_ascii=False, indent=1) + "\n")
    mk("FACTS.tsv", FACTS_HEADER + "\n")
    mk("weeks/"); mk("casting/")
    cost_p = m.p("COST.md")
    if a.adopt:
        if os.path.exists(cost_p):
            t = read(cost_p)
            if COST_MARKER not in t:
                write(cost_p, t.rstrip("\n") + "\n\n" + COST_MARKER + "\n"); created.append("COST.md (marker)")
            else: kept.append("COST.md")
        else:
            mk("COST.md", cost_skeleton(title))
    else:
        mk("BIBLE.md", bible_skeleton(title)); mk("SEASON-1.md", season_skeleton(title)); mk("CONTINUITY.md", continuity_skeleton(title))
        mk("COST.md", cost_skeleton(title)); mk("library/INDEX.md", index_skeleton(title))
        for sub in ("raw/", "cut/", "refs/", "prompts/", "rejected/"): mk("library/" + sub)
        mk("library/prompts/_suffix.txt", lambda: read(STYLE_SUFFIX))
        for sub in ("characters/", "voice-cast/", "archive/"): mk(sub)
    todo = [k for k in ("title", "hashtag") if not sj[k]] if "SERIES.json" in created else []
    out({"mode": "adopt" if a.adopt else "new", "series": m.series, "created": created, "kept": kept, "todo": todo})
    return 0


# ───────────────────────── new / scaffold ─────────────────────────
SCRIPT_SKELETON = """# {id} · "{title}" — SCRIPT ({stitle} #{n})
Mùa: {season} · Tập: {e} · WK: {wk} · Lên sóng dự kiến: {air} · Giọng tập: hài | ấm | drama · Hài/drama: 70/30 · Dài: ~42 s
Nhân vật: <id>, <id> · Nhân vật mới: none
Hình mới (≤3): none
Hook 2s: hồi tưởng TẬP {prev} = <hình cliffhanger {prev_id}> + "<hộp ≤6 chữ>" · 2,0 s: <âm thanh lạ / câu mới>
Cliffhanger: <câu hỏi bỏ ngỏ, rủi ro thật> · Trả lời ở: {next_id} 0–2 s
Gag tự đứng: 1) … 2) …
Sự thật mới (→ CONTINUITY/FACTS khi lên sóng): - …
## 1. Logline
## 2. Vì sao viết vậy
## 3. Bảng khung
| # | t (s) | Khung / máy | Hình (`kho/<tên>` · `[riêng] <tên>` · code) | Chữ trên hình | Lời (ai · thẻ) | SFX / nhạc |
|---|---|---|---|---|---|---|
## 4. Lời thoại (nguồn của voice/lines.tsv)
| id | ai (char id) | thẻ (tiếng Anh) | lời (số viết bằng chữ) |
|---|---|---|---|
## 5. Caption gợi ý
Hook tiêu đề: <câu hook ≤60 ký tự, không tên app>
"""


def cmd_new(a):
    m = Mkt(a.mkt); sj = m.sj()
    if a.n < 1: die("--n phải ≥ 1")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", a.slug or ""): die("--slug chỉ gồm chữ thường không dấu, số và '-'")
    fid = f"F-{a.n:03d}"
    d = m.episode_dir(a.n)
    created = d is None
    if created: d = os.path.join(m.videos, f"{fid}-{a.slug}")
    os.makedirs(d, exist_ok=True)
    ep_p = os.path.join(d, "episode.json")
    ep = load_json(ep_p) if os.path.exists(ep_p) else {}
    prev_dir = m.episode_dir(a.n - 1) if a.n > 1 else None
    prev_ep = load_json(os.path.join(prev_dir, "episode.json")) if prev_dir and os.path.exists(os.path.join(prev_dir, "episode.json")) else {}
    season = a.season or ep.get("season") or prev_ep.get("season") or 1
    if a.e: e = a.e
    elif ep.get("e") and not a.season: e = ep["e"]
    elif prev_ep and prev_ep.get("season") == season and prev_ep.get("e"): e = prev_ep["e"] + 1
    elif a.season and prev_ep.get("season") and prev_ep.get("season") != season: e = 1
    else: e = a.n
    nxt = dict(ep.get("next") or {}); nxt["n"] = a.n + 1
    if a.next_title is not None: nxt["title"] = nfc(a.next_title)
    nxt.setdefault("title", "")
    ep.update({"id": fid, "n": a.n, "season": season, "e": e, "slug": a.slug, "title": nfc(a.title),
               "next": nxt, "prev": {"n": a.n - 1, "id": f"F-{a.n - 1:03d}"} if a.n > 1 else None,
               "wk": a.wk or ep.get("wk") or f"WK-{(a.n - 1) // 7 + 1:02d}",
               "air": a.air if a.air is not None else ep.get("air"),
               "library": ep.get("library") or "../../series/library", "series": sj})
    if a.air: parse_iso(a.air)
    order = ["id", "n", "season", "e", "slug", "title", "next", "prev", "wk", "air", "library", "series"]
    ep = {k: ep[k] for k in order if k in ep} | {k: v for k, v in ep.items() if k not in order}
    dump_json(ep_p, ep)
    sp = os.path.join(d, "SCRIPT.md")
    script_created = False
    if not os.path.exists(sp):
        air = ep["air"] or "—"
        pa = parse_iso(ep["air"]) if ep["air"] else None
        write(sp, SCRIPT_SKELETON.format(id=fid, title=ep["title"], stitle=sj.get("title") or "?", n=a.n, season=season, e=e, wk=ep["wk"],
                                         air=pa.strftime("%Y-%m-%d %H:%M") if pa else air, prev=a.n - 1, prev_id=f"F-{a.n - 1:03d}",
                                         next_id=f"F-{a.n + 1:03d}"))
        script_created = True
    out({"id": fid, "dir": d, "created": created, "script_created": script_created})
    return 0


def cmd_scaffold(a):
    d = os.path.abspath(a.dir)
    if not os.path.exists(os.path.join(d, "episode.json")): die(f"không thấy {d}/episode.json (chạy series.py new trước)")
    m, ep = series_from_episode(d)
    copied, kept, over = [], [], []
    for root, _, files in os.walk(TEMPLATE):
        for f in files:
            if f.startswith(".") or f.endswith(".pyc") or "__pycache__" in root: continue
            src = os.path.join(root, f); rel = os.path.relpath(src, TEMPLATE).replace(os.sep, "/")
            dst = os.path.join(d, rel)
            forceable = rel in FORCE_ENGINE or (rel.startswith("tools/") and rel not in NEVER_FORCE)
            if os.path.exists(dst):
                if a.force_engine and forceable:
                    shutil.copy2(src, dst); over.append(rel)
                else:
                    kept.append(rel)
                continue
            os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(src, dst); copied.append(rel)
            if rel.endswith(".sh"): os.chmod(dst, 0o755)
    ep["series"] = m.sj()
    dump_json(os.path.join(d, "episode.json"), ep)
    for sub in ("voice", "img", "out", "fonts", "stills"): os.makedirs(os.path.join(d, sub), exist_ok=True)
    out({"dir": d, "copied": copied, "overwritten": over, "kept": kept})
    return 0


# ───────────────────────── check ─────────────────────────
def script_texts(script):
    """SCRIPT.md → (texts [(nguồn, chuỗi)], char_ids, new_images)."""
    texts, chars, new_imgs = [], [], []
    secs = sections(script)
    s3 = find_section(secs, "3.") or ""
    for header, rows in tables(s3):
        ic = col(header, "Chữ")
        if ic is None: continue
        for r in rows:
            if ic < len(r) and r[ic] and r[ic] not in ("—", "-"):
                stamp = any(re.search(r"con dấu|\bstamp\b", c, re.I) for c in r)   # hàng con dấu: chữ ký thương hiệu được phép (P4)
                texts.append((f"SCRIPT §3 khung {r[0] if r else '?'}" + (" [con dấu]" if stamp else ""), r[ic]))
    s4 = find_section(secs, "4.") or ""
    for header, rows in tables(s4):
        il, ia, ii = col(header, "lời"), col(header, "ai"), col(header, "id")
        if il is None: continue
        for r in rows:
            lid = r[ii] if ii is not None and ii < len(r) else "?"
            if il < len(r): texts.append((f"SCRIPT §4 {lid}", r[il]))
            if ia is not None and ia < len(r):
                cid = r[ia].strip("` ").lower()
                if ID_RE.match(cid): chars.append(cid)
    for line in script.splitlines():
        mm = re.match(r"^\s*Nhân vật\s*:\s*(.*)$", line)
        if mm:
            for tok in re.split(r"[,·]", mm.group(1).split("· Nhân vật mới")[0]):
                tok = tok.strip().strip("`").lower()
                if ID_RE.match(tok): chars.append(tok)
        mm = re.match(r"^\s*Hình mới[^:]*:\s*(.*)$", line)
        if mm:
            for tok in re.findall(r"\b(ep\d+_[a-z0-9_]+)\b", mm.group(1)): new_imgs.append(tok)
        mm = re.match(r"^\s*Hook tiêu đề\s*:\s*(.*)$", line)
        if mm: texts.append(("SCRIPT §5 hook", mm.group(1)))
    return texts, list(dict.fromkeys(chars)), list(dict.fromkeys(new_imgs))


def read_lines_tsv(p):
    rows = []
    for i, line in enumerate(read(p, "").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"): continue
        parts = line.split("\t")
        if len(parts) < 4:
            rows.append({"line": i, "bad": True, "raw": line}); continue
        rows.append({"line": i, "id": parts[0].strip(), "char": parts[1].strip(), "voice": parts[2].strip(), "text": "\t".join(parts[3:])})
    return rows


def facts_rows(text):
    rows = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("key\t") or line.lstrip().startswith("#"): continue
        p = line.split("\t")
        if len(p) < 4: continue
        rows.append({"key": p[0].strip(), "right": p[1].strip(), "regex": p[2], "from": to_int(p[3], 0), "note": p[4].strip() if len(p) > 4 else ""})
    return rows


def norm_cmp(s):
    s = nfc(s).replace("|", " ").replace("\\", " ")
    s = re.sub(r"[*`\"“”«»]", "", s)
    return re.sub(r"\s+", " ", s).strip().casefold()


def name_re(name):
    return re.compile(r"(?<![\w])" + re.escape(nfc(name)) + r"(?![\w])", re.I)


def caption_texts(caption):
    res, sec = [], ""
    for line in caption.splitlines():
        if line.startswith("## "):
            sec = line[3:].strip(); continue
        if sec.lower().startswith("bình luận đầu") or sec.lower().startswith("cờ"): continue
        if line.strip() and not line.startswith("# "): res.append((f"caption.md {sec or 'đầu'}", line))
    return res


def loc_verdicts(loc):
    head, _, tail = loc.partition("## Caption")
    v = lambda s: re.search(r"^VERDICT:\s*(NATURAL|REWRITTEN)\b", s, re.M) is not None
    return v(head), v(tail) if tail else False


def cmd_check(a):
    d = os.path.abspath(a.dir)
    if not os.path.exists(os.path.join(d, "episode.json")): die(f"không thấy {d}/episode.json")
    m, ep = series_from_episode(d)
    sj = m.sj(required=False) or ep.get("series") or {}
    n, fid = int(ep.get("n") or 0), ep.get("id") or os.path.basename(d)[:5]
    hard, warn, need = [], [], []
    chars = m.characters()
    files = ["SCRIPT.md", "voice/lines.tsv"] + ([] if a.script else ["beats.json", "caption.md", "loc.md"])
    for rel in files:                                            # P3: chuỗi phải ở dạng NFC (kiểm trên file gốc, trước khi chuẩn hoá)
        raw = read(os.path.join(d, rel), "")
        if raw and not unicodedata.is_normalized("NFC", raw): hard.append(f"P3: {rel} có chuỗi không ở dạng NFC")
    script = nfc(read(os.path.join(d, "SCRIPT.md"), ""))
    if not script: hard.append("P8: thiếu SCRIPT.md")
    texts, script_chars, new_imgs = script_texts(script)
    raw_texts = list(texts)
    lines = read_lines_tsv(os.path.join(d, "voice", "lines.tsv"))
    for r in lines:
        if r.get("bad"): warn.append(f"voice/lines.tsv dòng {r['line']}: cần 4 cột TAB (id, char, voice, text)"); continue
        if not r["text"].startswith("reuse:"): raw_texts.append((f"lines.tsv {r['id']}", r["text"]))
    beats = None
    if not a.script:
        bp = os.path.join(d, "beats.json")
        if os.path.exists(bp):
            beats = load_json(bp)
            for l in beats.get("lines", []):
                if l.get("kind") in ("sign",): continue
                raw_texts.append((f"beats.json {l.get('id')}", l.get("text", "")))
        cap = read(os.path.join(d, "caption.md"), "")
        raw_texts += caption_texts(cap)
    if not sj.get("title"): warn.append("SERIES.json chưa có title (showrunner đặt ở bootstrap)")

    all_texts = [(src, nfc(s)) for src, s in raw_texts]

    # P4 — tên app (trừ hàng con dấu và mục ## Bình luận đầu)
    app_rx = [(name, name_re(name)) for name in sj.get("app_names") or []]
    for src, s in all_texts:
        if "[con dấu]" in src: continue
        hit = next((name for name, rx in app_rx if rx.search(s)), None)   # một dòng P4 cho mỗi chỗ
        if hit: hard.append(f"P4: tên app «{hit}» ở {src}: {s[:60]}")

    # P2 — FACTS (FACTS.tsv + notes chưa merge của tập nhỏ hơn)
    facts = facts_rows(read(m.p("FACTS.tsv"), ""))
    for f, t in unmerged_notes(m):
        src = notes_source(t, f)
        if src.startswith("F-") and int(src[2:]) >= n: continue
        blk = code_block(sections(t).get("FACTS"))
        if blk: facts += facts_rows(blk)
    for fr in facts:
        if fr["from"] >= n: continue
        try:
            rx = re.compile(fr["regex"], re.I)
        except re.error as ex:
            warn.append(f"FACTS {fr['key']}: regex lỗi ({ex})"); continue
        for src, s in all_texts:
            mm = rx.search(s)
            if mm: hard.append(f"P2: {fr['key']} — «{mm.group(0)}» ở {src} (đúng: {fr['right']})")

    # NEED_CASTING + P6 giọng
    used = list(script_chars) + [r["char"] for r in lines if not r.get("bad")]
    for cid in dict.fromkeys(used):
        if cid and cid not in chars: need.append(cid)
    for r in lines:
        if r.get("bad") or r["char"] not in chars: continue
        want = chars[r["char"]]["voice"]
        if want and r["voice"] != want: hard.append(f"P6: {r['id']} giọng {r['voice']} ≠ hồ sơ {r['char']} ({want})")
        if chars[r["char"]]["engine"] and chars[r["char"]]["engine"] not in ("gemini",):
            warn.append(f"{r['char']}: Giọng engine {chars[r['char']]['engine']} (phim dùng gemini)")
    if a.script:
        for cid in need: hard.append(f"NEED_CASTING: {cid}")

    # P1 — prompt ảnh mới
    jobs_p = os.path.join(m.library, f"jobs-{fid}.json")
    jobs = load_json(jobs_p) if os.path.exists(jobs_p) else []
    names = list(dict.fromkeys(new_imgs + [j["name"] for j in jobs] +
                               [os.path.basename(p)[:-4] for p in glob.glob(os.path.join(m.library, "prompts", f"ep{n}_*.txt"))]))
    jchars = {j["name"]: j.get("chars") or [] for j in jobs}
    for nm in names:
        pp = os.path.join(m.library, "prompts", nm + ".txt")
        if not os.path.exists(pp): continue
        ptxt = nfc(read(pp)).casefold()
        cs = jchars.get(nm) or [cid for cid, c in chars.items() if c["lock"] and c["lock"][:60].casefold() in ptxt]
        for cid in cs:
            for ph in chars.get(cid, {}).get("forbidden", []):
                if nfc(ph).casefold() in ptxt: hard.append(f"P1: prompt {nm} có cụm Cấm vẽ của {cid}: «{ph}»")
    maxn = int((sj.get("image") or {}).get("max_new_per_episode", 3))
    if len(names) > maxn: warn.append(f"new_images>{maxn}: {len(names)} hình mới ({', '.join(names)})")

    if not a.script:
        # P5 — loc.md
        loc = read(os.path.join(d, "loc.md"), "")
        l1, l2 = loc_verdicts(loc)
        if not l1: hard.append("P5: loc.md thiếu VERDICT L1 (SCRIPT)")
        if not l2: hard.append("P5: loc.md thiếu VERDICT L2 (## Caption)")
        # P3 — chữ trên hình phải nằm trong SCRIPT/loc.md
        if beats:
            pool = norm_cmp(script + "\n" + loc)
            for l in beats.get("lines", []):
                if l.get("kind") in ("label", "stamp", "next", "sign"): continue
                t = norm_cmp(l.get("text", ""))
                if t and t not in pool: hard.append(f"P3: chữ trên hình {l.get('id')} «{l.get('text', '')[:40]}» không có trong SCRIPT/loc.md")
        # render.json
        rp = os.path.join(d, "render.json")
        if not os.path.exists(rp):
            hard.append("P8: chưa có render.json (chưa dựng xong)")
        else:
            r = load_json(rp)
            flags = set(r.get("flags") or [])
            tts = r.get("tts") or {}
            if tts.get("engine") == "edge" or "edge_tts" in flags: hard.append("P6: giọng edge-tts/Microsoft")
            fb = tts.get("fallback_lines") or []
            if fb:
                air = parse_iso(a.air) if a.air else (parse_iso(ep["air"]) if ep.get("air") else None)
                if air is None: warn.append(f"tts_fallback: {', '.join(fb)} (không có --air để xét cửa sổ 24 h)")
                elif (air - datetime.datetime.now().astimezone()).total_seconds() <= 24 * 3600:
                    hard.append(f"P6: còn câu model phụ trong tập lên sóng ≤24 h: {', '.join(fb)}")
                else: warn.append(f"tts_fallback: {', '.join(fb)} — đọc lại bằng model chính trước cửa sổ 24 h")
            mg = r.get("missing_glyphs") or []
            if mg or "missing_glyph" in flags: hard.append(f"P3: thiếu glyph {mg}")
            if r.get("readcheck") != "ok" or "readcheck_fail" in flags: hard.append(f"P7: readcheck {r.get('readcheck')}")
            if r.get("silent_lines") or "silent_line" in flags: hard.append(f"P7: câu im lặng {r.get('silent_lines')}")
            st = r.get("stt") or {}
            if st.get("missed") or "stt_miss" in flags: hard.append(f"P7: STT không nghe ra {st.get('missed')}")
            if r.get("has_audio") is False or "no_audio" in flags: hard.append("P7: không có tiếng")
            size = list(sj.get("size") or [1080, 1920])
            if list(r.get("size") or []) != size: hard.append(f"P8: kích thước {r.get('size')} ≠ {size}")
            maxs = float((sj.get("episode") or {}).get("max_s", 60))
            if float(r.get("duration") or 0) > maxs or "over_60s" in flags: hard.append(f"P8: dài {r.get('duration')} s > {maxs:g} s")
            opener = int(ep.get("e") or 0) == 1
            if (n >= 2 and not opener and not r.get("recap")) or "no_recap" in flags: hard.append("P8: thiếu hồi tưởng (recap)")
            if not r.get("black") or "no_black" in flags: hard.append("P8: thiếu đen 0,4 s (black)")
            if r.get("stamp_t") is None or "no_stamp" in flags: hard.append("P8: thiếu con dấu (stamp)")
            if "new_images>3" in flags: warn.append("render.json: new_images>3")
    res = {"id": fid, "hard": list(dict.fromkeys(hard)), "warn": list(dict.fromkeys(warn)), "need_casting": need}
    if a.json:
        out(res)
    else:
        for h in res["hard"]: print("HARD", h)
        for w in res["warn"]: print("WARN", w)
        if need: print("NEED_CASTING:", ", ".join(need))
        print(f"{fid}: {'TRƯỢT' if res['hard'] else 'sạch'} ({len(res['hard'])} hard, {len(res['warn'])} warn)")
    return 6 if res["hard"] else 0


# ───────────────────────── merge ─────────────────────────
def split_blocks(text):
    """Văn bản → [(heading|None, [dòng…])] tách ở dòng '## '."""
    blocks, cur = [], (None, [])
    for line in text.splitlines():
        if line.startswith("## "):
            blocks.append(cur); cur = (line, [line]); continue
        cur[1].append(line)
    blocks.append(cur)
    return blocks


def join_blocks(blocks):
    parts = []
    for _, ls in blocks:
        while ls and not ls[-1].strip(): ls = ls[:-1]
        if ls: parts.append("\n".join(ls))
    return "\n\n".join(parts) + "\n"


def merge_continuity(text, items):
    """items: [(n, text khối '## Tập n …')] → CONTINUITY xếp theo số tập."""
    blocks = split_blocks(text)
    ep = {}
    pre, post, seen_ep = [], [], False
    for h, ls in blocks:
        mm = re.match(r"^## Tập (\d+)\b", h or "")
        if mm:
            ep[int(mm.group(1))] = ls; seen_ep = True
        elif seen_ep: post.append((h, ls))
        else: pre.append((h, ls))
    for n, blk in items:
        ep[n] = blk.strip("\n").splitlines()
    return join_blocks(pre + [(None, ep[k]) for k in sorted(ep)] + post)


def merge_facts(text, rows_text):
    lines = [l for l in text.splitlines() if l.strip()]
    if not lines or not lines[0].startswith("key\t"): lines = [FACTS_HEADER] + [l for l in lines if not l.startswith("key\t")]
    for line in rows_text.splitlines():
        if not line.strip() or line.startswith("key\t") or empty_marker(line): continue
        key = line.split("\t")[0].strip()
        idx = next((i for i, l in enumerate(lines) if i > 0 and l.split("\t")[0].strip() == key), None)
        if idx is None: lines.append(line)
        else: lines[idx] = line
    return "\n".join(lines) + "\n"


def index_section_bounds(lines, prefix):
    s = next((i for i, l in enumerate(lines) if l.startswith("## ") and l[3:].strip().lower().startswith(prefix.lower())), None)
    if s is None: return None, None
    e = next((j for j in range(s + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
    return s, e


def index_append(lines, prefix, new_lines, create_heading=None, before=None, header=None):
    s, e = index_section_bounds(lines, prefix)
    if s is None:
        block = [create_heading or f"## {prefix}"] + (header or [])
        pos = len(lines)
        if before:
            bs, _ = index_section_bounds(lines, before)
            if bs is not None: pos = bs
        lines[pos:pos] = block + [""]
        s, e = index_section_bounds(lines, prefix)
    body = lines[s + 1:e]
    end = len(body)
    while end > 0 and not body[end - 1].strip(): end -= 1
    add = [l for l in new_lines if l.strip() and l not in body]
    body = body[:end] + add + body[end:]
    lines[s + 1:e] = body
    return len(add)


def merge_index(text, src, block, chars):
    lines = text.splitlines() if text.strip() else index_skeleton("").splitlines()
    subs, cur = [], None
    for line in block.splitlines():
        if line.startswith("### "):
            cur = (line[4:].strip(), [line]); subs.append(cur); continue
        if cur is None:
            cur = (src if src.startswith("F-") else src.replace("cast-", ""), [f"### {src}"] if src.startswith("F-") else [])
            subs.append(cur)
        cur[1].append(line)
    added = 0
    for name, ls in subs:
        rows = [l for l in ls if not l.startswith("### ") and l.strip()]
        if re.fullmatch(r"F-\d{3}", name):
            s, e = index_section_bounds(lines, "Hình riêng theo tập")
            if s is None:
                lines += ["", "## Hình riêng theo tập"]; s, e = index_section_bounds(lines, "Hình riêng theo tập")
            sec = lines[s + 1:e]
            if f"### {name}" in [l.strip() for l in sec]:
                k = s + 1 + [l.strip() for l in sec].index(f"### {name}")
                ke = next((j for j in range(k + 1, e) if lines[j].startswith("### ") or lines[j].startswith("## ")), e)
                add = [r for r in rows if r not in lines[k + 1:ke]]
                while ke > k + 1 and not lines[ke - 1].strip(): ke -= 1
                lines[ke:ke] = add; added += len(add)
            else:
                added += index_append(lines, "Hình riêng theo tập", [f"### {name}"] + rows)
        elif name.lower().startswith("loại") or name.lower().startswith("rejected"):
            added += index_append(lines, "Loại", [r for r in rows if not r.startswith("| file") and not is_sep(split_row(r) or [])],
                                  create_heading="## Loại (rejected/)", header=["| file | lần | lý do |", "|---|---|---|"])
        elif name.lower().startswith("bối cảnh"):
            added += index_append(lines, "Bối cảnh", rows, header=["| File | Khung | Mô tả | Hướng | Ghi chú soát |", "|---|---|---|---|---|"])
        elif name in chars:
            c = chars[name]; label = c["name"] or name
            refs = " + ".join(f"`{r}`" for r in c["refs"]) or "—"
            data = [r for r in rows if not r.startswith("| File") and not is_sep(split_row(r) or [])]
            added += index_append(lines, label, data, create_heading=f"## {label} (0) — tham chiếu {refs}", before="Bối cảnh",
                                  header=["| File | Khung | Biểu cảm / tư thế | Hướng | Ghi chú soát |", "|---|---|---|---|---|"])
            s, e = index_section_bounds(lines, label)
            cnt = sum(1 for l in lines[s + 1:e] if split_row(l) and not is_sep(split_row(l)) and not l.startswith("| File"))
            lines[s] = re.sub(r"\(\d+\)", f"({cnt})", lines[s], 1)
        else:
            added += index_append(lines, "Hình riêng theo tập", [f"### {name}"] + rows)
    return "\n".join(lines).rstrip("\n") + "\n", added


def cmd_merge(a):
    m = Mkt(a.mkt)
    if not os.path.isdir(m.series): die(f"chưa có {m.series}")
    sj = m.sj(required=False)
    res = {"merged": [], "skipped": [], "continuity": [], "facts": 0, "index": 0, "cost": 0, "characters": [], "proposals": [], "changed": []}
    with Lock(m.p(".lock")):
        todo = []
        for f in a.notes:
            if not os.path.exists(f): die(f"không thấy {f}")
            t = read(f)
            flag = notes_merged_flag(t)
            if flag is None:
                res["skipped"].append({"file": f, "why": "thiếu dòng đầu MERGED:"}); continue
            if flag != "no":
                res["skipped"].append({"file": f, "why": f"đã merge ({flag})"}); continue
            src = notes_source(t, f)
            todo.append((int(src[2:]) if src.startswith("F-") else -1, src, f, t))
        todo.sort(key=lambda x: (x[0], x[1]))
        cont_p, facts_p, idx_p, cost_p = m.p("CONTINUITY.md"), m.p("FACTS.tsv"), m.p("library", "INDEX.md"), m.p("COST.md")
        cont, facts, idx, cost = read(cont_p, ""), read(facts_p, FACTS_HEADER + "\n"), read(idx_p, ""), read(cost_p, "")
        chars = m.characters()
        head, months = cost_parse(cost)
        cont_items = []
        for n, src, f, t in todo:
            secs = sections(t)
            blk = code_block(secs.get("CONTINUITY"))
            if not empty_marker(blk):
                mm = re.search(r"^## Tập (\d+)\b", blk, re.M)
                cont_items.append((int(mm.group(1)) if mm else n, blk)); res["continuity"].append(int(mm.group(1)) if mm else n)
            blk = code_block(secs.get("FACTS"))
            if not empty_marker(blk):
                facts = merge_facts(facts, blk)
                res["facts"] += len([l for l in blk.splitlines() if l.strip() and not l.startswith("key\t")])
            blk = code_block(secs.get("INDEX"))
            if not empty_marker(blk):
                idx, k = merge_index(idx, src, blk, chars); res["index"] += k
            for r in notes_cost_rows(t):
                mo = month_of(r["at"])
                bucket = months.setdefault(mo, {"rows": [], "extra": []})
                row = {"at": r["at"] or stamp_now(), "src": src, "what": r["what"], "kind": r["kind"], "n": r["n"], "unit": r["unit"], "total": r["total"]}
                key = (row["at"], row["src"], row["what"], row["kind"], row["n"])
                if any((x["at"], x["src"], x["what"], x["kind"], x["n"]) == key for x in bucket["rows"]): continue
                bucket["rows"].append(row); res["cost"] += 1
            for name, key in (("CHARACTERS", "characters"), ("ĐỀ NGHỊ", "proposals")):
                body = secs.get(name)
                if body and not empty_marker(body.strip()) and not body.strip().startswith("(đề nghị sửa hồ sơ"):
                    res[key].append({"src": src, "text": body.strip()})
        if cont_items:
            if not cont: cont = continuity_skeleton(sj.get("title", ""))
            cont = merge_continuity(cont, cont_items)
            if write_if_changed(cont_p, cont): res["changed"].append("CONTINUITY.md")
        if todo:
            if write_if_changed(facts_p, facts): res["changed"].append("FACTS.tsv")
            if idx and write_if_changed(idx_p, idx): res["changed"].append("library/INDEX.md")
            if res["cost"]:
                if not head.strip() and not cost: head = cost_skeleton(sj.get("title", "")).split(COST_MARKER)[0]
                if write_if_changed(cost_p, cost_render(head, months, m.budget())): res["changed"].append("COST.md")
        ts = stamp_now()
        for _, src, f, t in todo:
            ls = t.splitlines()
            ls[0] = f"MERGED: {ts}"
            write(f, "\n".join(ls) + "\n"); res["merged"].append(f)
    for c in res["characters"]: print(f"CHARACTERS ({c['src']}): {c['text']}", file=sys.stderr)
    for c in res["proposals"]: print(f"ĐỀ NGHỊ ({c['src']}): {c['text']}", file=sys.stderr)
    out(res)
    return 0


# ───────────────────────── cost ─────────────────────────
def cmd_cost(a):
    m = Mkt(a.mkt)
    if a.action == "month":
        if a.month and not re.fullmatch(r"\d{4}-\d{2}", a.month): die("--month dạng YYYY-MM")
        out(cost_month(m, a.month)); return 0
    if a.action == "add":
        if not a.notes or not a.kind or a.n is None or not a.what: die("cost add cần --notes --kind --n --what")
        if a.kind not in COST_KINDS: die(f"--kind phải là {' | '.join(COST_KINDS)}")
        if a.n < 0: die("--n phải ≥ 0")
        sj = m.sj()
        src = notes_source(read(a.notes, ""), a.notes)
        row = notes_add_cost(a.notes, src, a.kind, a.n, unit_price(sj, a.kind), nfc(a.what))
        out({"notes": a.notes, "row": row}); return 0
    if a.action == "check":
        if a.img is None or a.img < 0: die("cost check cần --img <số hình ≥ 0>")
        kind = a.kind or "img_batch"
        if kind not in ("img_batch", "img_std"): die("--kind của check là img_batch | img_std")
        ok, info = cost_check(m, a.img, kind)
        out(info)
        if not ok:
            print(f"BUDGET_OVER: tháng {info['month']} ₫{vnd(info['img'] + info['pending_img'] + info['need'])} > ₫{vnd(info['budget'])}", file=sys.stderr)
        return 0 if ok else 5
    die("cost: month | add | check")


# ───────────────────────── status ─────────────────────────
def posts_status(m):
    """POSTS.md → {n: {"status", "at", "needs_human"}} cho dòng F-xxx (nhiều dòng một tập → trạng thái xa nhất)."""
    rank = ["idea", "draft", "review", "changes", "held", "rejected", "failed", "approved", "scheduled", "published", "measured"]
    res = {}
    for header, rows in tables(read(os.path.join(m.mkt, "POSTS.md"), "")):
        i_id, i_st, i_at, i_nh = col(header, "ID"), col(header, "Status", "Trạng thái"), col(header, "Đăng lúc"), col(header, "needs_human")
        if i_id is None or i_st is None: continue
        for r in rows:
            mm = re.match(r"^F-(\d{3})$", r[i_id].strip() if i_id < len(r) else "")
            if not mm: continue
            n = int(mm.group(1))
            st = (r[i_st].split()[0].strip().lower() if i_st < len(r) and r[i_st].strip() else "")
            cur = res.get(n)
            score = rank.index(st) if st in rank else -1
            if cur is None or score > cur["_r"]:
                res[n] = {"status": st, "at": r[i_at].strip() if i_at is not None and i_at < len(r) else "",
                          "needs_human": r[i_nh].strip() if i_nh is not None and i_nh < len(r) else "", "_r": score}
    return res


def channels_video(m):
    cnt = 0
    for header, rows in tables(read(os.path.join(m.mkt, "CHANNELS.md"), "")):
        iv, ik, ist = col(header, "Vai"), col(header, "Kênh"), col(header, "Trạng thái")
        if ist is None: continue
        for r in rows:
            vai = r[iv].lower() if iv is not None and iv < len(r) else ""
            kenh = r[ik].lower() if ik is not None and ik < len(r) else ""
            st = r[ist].strip().lower() if ist < len(r) else ""
            if st.startswith("đã nối") and ("video" in vai or re.search(r"tiktok|youtube|shorts|reels|instagram|facebook", kenh)): cnt += 1
    return cnt


def cmd_status(a):
    m = Mkt(a.mkt); sj = m.sj()
    posts = posts_status(m)
    eps = m.episodes()
    aired = [n for n, p in posts.items() if p["status"] in ("published", "measured")]
    last = max(aired) if aired else 0
    scripted = [e["n"] for e in eps if e["n"] > last and os.path.exists(os.path.join(e["dir"], "SCRIPT.md"))]
    built = [e["n"] for e in eps if e["n"] > last and os.path.exists(os.path.join(e["dir"], "render.json"))]
    appr = sorted(n for n, p in posts.items() if p["status"] in ("approved", "scheduled"))
    nxt = last + 1
    country = (sj.get("country") or m.state("NƯỚC") or "vn").lower()
    tzname = TZ.get(country, "Asia/Ho_Chi_Minh")
    at = zoned(posts[nxt]["at"], tzname) if nxt in posts and posts[nxt]["at"] else None
    if at is None:
        e = next((x for x in eps if x["n"] == nxt), None)
        if e and e["ep"] and e["ep"].get("air"): at = zoned(e["ep"]["air"], tzname)
    weeks = []
    for f in sorted(glob.glob(m.p("weeks", "WK-*.md"))):
        mm = re.search(r"^STATUS:\s*(\w+)", read(f), re.M)
        weeks.append((os.path.basename(f)[:-3], mm.group(1) if mm else "draft"))
    chars = set(os.path.basename(f)[:-3] for f in glob.glob(m.p("characters", "*.md")))
    casting = []
    for e in eps:
        if e["n"] <= last: continue
        _, cs, _ = script_texts(nfc(read(os.path.join(e["dir"], "SCRIPT.md"), "")))
        for row in read_lines_tsv(os.path.join(e["dir"], "voice", "lines.tsv")):
            if not row.get("bad"): cs.append(row["char"])
        casting += [c for c in cs if c not in chars]
    for f, _ in weeks:
        for mm in re.finditer(r"^Casting:\s*(.*)$", read(m.p("weeks", f + ".md")), re.M):
            for cid, stt in re.findall(r"([a-z][a-z0-9]{1,15})\s*\((xong|chờ)\)", mm.group(1)):
                if stt == "chờ": casting.append(cid)
    fb = {}
    for e in eps:
        if e["n"] <= last: continue
        rp = os.path.join(e["dir"], "render.json")
        if os.path.exists(rp):
            lines = (load_json(rp).get("tts") or {}).get("fallback_lines") or []
            if lines: fb[e["id"]] = lines
    cm = cost_month(m)
    res = {"series": sj.get("title", ""), "slot": m.state("SERIES_SLOT", "20:00"), "tz": tzname,
           "last_aired": last, "scripted": scripted, "built": built, "approved_unaired": appr, "buffer": len(appr),
           "scripted_ahead": len(scripted), "next_air": {"n": nxt, "at": at},
           "unbuilt_next": [n for n in scripted if n not in built][:2],
           "wk": {"current": m.state("SERIES_WEEK", weeks[0][0] if weeks else None),
                  "pending": [w for w, st in weeks if st.lower() != "approved"], "human_until": m.state("SERIES_HUMAN_UNTIL")},
           "casting_pending": sorted(set(casting)), "fallback_lines": fb, "channels_video": channels_video(m),
           "cost": {"img": cm["img"] + cm["pending_img"], "budget": cm["budget"], "left": cm["left"]}}
    out(res)   # luôn JSON (--json giữ cho đồng bộ với check)
    return 0


# ───────────────────────── CLI ─────────────────────────
def main(argv=None):
    ap = argparse.ArgumentParser(prog="series.py", description="Sổ phim + thư mục tập (izi-marketing).")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("init"); p.add_argument("--mkt", default="mkt"); p.add_argument("--title"); p.add_argument("--hashtag")
    p.add_argument("--sign"); p.add_argument("--app-names"); p.add_argument("--lang", default="vi"); p.add_argument("--country", default="vn")
    p.add_argument("--accent"); p.add_argument("--adopt", action="store_true")
    p = sub.add_parser("new"); p.add_argument("--mkt", default="mkt"); p.add_argument("--n", type=int, required=True)
    p.add_argument("--slug", required=True); p.add_argument("--title", required=True); p.add_argument("--next-title")
    p.add_argument("--wk"); p.add_argument("--air"); p.add_argument("--season", type=int); p.add_argument("--e", type=int)
    p = sub.add_parser("scaffold"); p.add_argument("dir"); p.add_argument("--force-engine", action="store_true")
    p = sub.add_parser("check"); p.add_argument("dir"); p.add_argument("--script", action="store_true"); p.add_argument("--air")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("merge"); p.add_argument("--mkt", default="mkt"); p.add_argument("notes", nargs="+")
    p = sub.add_parser("cost"); p.add_argument("--mkt", default="mkt"); p.add_argument("action", choices=["month", "add", "check"])
    p.add_argument("--month"); p.add_argument("--notes"); p.add_argument("--kind"); p.add_argument("--n", type=int); p.add_argument("--what")
    p.add_argument("--img", type=int)
    p = sub.add_parser("status"); p.add_argument("--mkt", default="mkt"); p.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if not a.cmd:
        ap.print_help(); return 2
    try:
        return {"init": cmd_init, "new": cmd_new, "scaffold": cmd_scaffold, "check": cmd_check, "merge": cmd_merge,
                "cost": cmd_cost, "status": cmd_status}[a.cmd](a)
    except Fail as ex:
        print(f"series.py {a.cmd}: {ex}", file=sys.stderr)
        return ex.code


if __name__ == "__main__":
    sys.exit(main())
