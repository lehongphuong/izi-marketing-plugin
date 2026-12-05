#!/usr/bin/env python3
"""broll.py — tải cảnh nền (b-roll) miễn phí có giấy phép từ Pexels / Pixabay, ghi nguồn vào SOURCES.md.

Dùng:
  python3 mkt/bin/video/broll.py search --q "barista coffee shop morning" [--provider pexels|pixabay|auto] [--n 5] \
      [--orientation portrait|landscape|square|any] [--min-dur 4] --out mkt/assets/broll/ [--sources mkt/assets/SOURCES.md]
  python3 mkt/bin/video/broll.py list mkt/assets/broll/
→ search in một dòng JSON: {"provider":"pexels","downloaded":[{"file":"pexels-123.mp4","w":1080,"h":1920,"dur":8,"page":"…","author":"…"}],"skipped_existing":1}

- Chọn file mp4 có độ phân giải gần 1080×1920 nhất mà cạnh ngắn ≤1080 (không tải 4K). Tên file: <provider>-<id>.mp4.
- Mỗi file tải xong thêm một dòng vào SOURCES.md (mặc định: thư mục cha của --out, vd mkt/assets/SOURCES.md):
  | <file> | <provider> | <url trang> | <tác giả> | Pexels License / Pixabay Content License | <ngày> |
- Không tải trùng: bỏ id đã có file hoặc đã có dòng trong SOURCES.md.
- auto: Pexels trước (lọc dọc được), thiếu thì bù từ Pixabay (Pixabay không có lọc hướng — lọc theo w/h).
- Khoá: PEXELS_API_KEY / PIXABAY_API_KEY từ env hoặc .env (thư mục hiện tại/cha gần nhất). Thiếu khoá → exit 3 kèm tên biến.
  Không in giá trị khoá. Exit: 0 ok (kể cả 0 kết quả) · 1 lỗi API/mạng · 2 sai tham số · 3 thiếu khoá.
- Giấy phép: Pexels License (không cần ghi công nhưng nên ghi tác giả) · Pixabay Content License. Không bán lại nguyên clip.
"""
import argparse, datetime, json, os, re, subprocess, sys, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UA = "izi-mkt-broll/1.0"
BASE = {"pexels": os.environ.get("IZI_PEXELS_BASE", "https://api.pexels.com"),
        "pixabay": os.environ.get("IZI_PIXABAY_BASE", "https://pixabay.com")}
KEYS = {"pexels": "PEXELS_API_KEY", "pixabay": "PIXABAY_API_KEY"}
LICENSE = {"pexels": "Pexels License", "pixabay": "Pixabay Content License"}


def get_key(name):
    sys.dont_write_bytecode = True; sys.path.insert(0, HERE)
    try:
        import tts  # dùng chung cách đọc env/.env
        return tts.get_key(name)
    except Exception:
        return os.environ.get(name) or None

def scrub(msg):
    msg = str(msg)
    for k in KEYS.values():
        v = os.environ.get(k) or ""
        if len(v) > 4: msg = msg.replace(v, "***")
    return re.sub(r"([?&]key=)[^&\s]+", r"\1***", msg)

class ApiError(Exception):
    pass

def get_json(url, headers=None):
    req = urllib.request.Request(url, headers=dict({"User-Agent": UA}, **(headers or {})))
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = (e.read() or b"")[:200].decode("utf-8", "ignore")
        raise ApiError(scrub(f"HTTP {e.code}: {body}"))
    except Exception as e:
        raise ApiError(scrub(f"lỗi mạng: {type(e).__name__}: {getattr(e, 'reason', e)}"))

def download(url, path):
    tmp = path + ".part"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
            while True:
                b = r.read(1 << 16)
                if not b: break
                f.write(b)
        os.replace(tmp, path)
    except Exception as e:
        try: os.remove(tmp)
        except OSError: pass
        raise ApiError(scrub(f"tải file lỗi: {type(e).__name__}: {getattr(e, 'reason', e)}"))

def orient_ok(w, h, want):
    if want in (None, "", "any"): return True
    if want == "portrait": return h > w
    if want == "landscape": return w > h
    if want == "square": return abs(w - h) <= 0.1 * max(w, h)
    return True

def best_file(files):
    """files: [(w,h,url)] → file có cạnh ngắn ≤1080 và gần 1080 nhất (ưu tiên lớn hơn)."""
    ok = [f for f in files if f[0] and f[1] and min(f[0], f[1]) <= 1080]
    if not ok: ok = sorted([f for f in files if f[0] and f[1]], key=lambda f: min(f[0], f[1]))[:1]
    return max(ok, key=lambda f: min(f[0], f[1])) if ok else None

def search_pexels(q, n, orientation, min_dur, key):
    params = {"query": q, "per_page": min(80, max(15, n * 4))}
    if orientation in ("portrait", "landscape", "square"): params["orientation"] = orientation
    j = get_json(f"{BASE['pexels']}/videos/search?" + urllib.parse.urlencode(params), {"Authorization": key})
    out = []
    for v in j.get("videos", []):
        if float(v.get("duration") or 0) < min_dur: continue
        files = [(int(f.get("width") or 0), int(f.get("height") or 0), f.get("link")) for f in v.get("video_files", [])
                 if (f.get("file_type") or "video/mp4") == "video/mp4" and f.get("link")]
        bf = best_file(files)
        if not bf or not orient_ok(bf[0], bf[1], orientation): continue
        out.append({"provider": "pexels", "id": str(v["id"]), "w": bf[0], "h": bf[1], "url": bf[2], "dur": v.get("duration"),
                    "page": v.get("url", ""), "author": (v.get("user") or {}).get("name", "")})
    return out

def search_pixabay(q, n, orientation, min_dur, key):
    params = {"key": key, "q": q[:100], "per_page": min(200, max(20, n * 6)), "safesearch": "true", "video_type": "film"}
    j = get_json(f"{BASE['pixabay']}/api/videos/?" + urllib.parse.urlencode(params))
    out = []
    for v in j.get("hits", []):
        if float(v.get("duration") or 0) < min_dur: continue
        vids = v.get("videos") or {}
        files = [(int(x.get("width") or 0), int(x.get("height") or 0), x.get("url")) for x in vids.values() if x.get("url")]
        bf = best_file(files)
        if not bf or not orient_ok(bf[0], bf[1], orientation): continue
        out.append({"provider": "pixabay", "id": str(v["id"]), "w": bf[0], "h": bf[1], "url": bf[2], "dur": v.get("duration"),
                    "page": v.get("pageURL", ""), "author": v.get("user", "")})
    return out

def sources_path(out_dir, given):
    if given: return given
    return os.path.join(os.path.dirname(os.path.abspath(out_dir.rstrip("/"))), "SOURCES.md")

def known_ids(out_dir, src_md):
    ids = set()
    if os.path.isdir(out_dir):
        for fn in os.listdir(out_dir):
            m = re.match(r"(pexels|pixabay)-(\d+)\.mp4$", fn)
            if m: ids.add(f"{m.group(1)}-{m.group(2)}")
    if os.path.exists(src_md):
        for line in open(src_md, encoding="utf-8", errors="ignore"):
            for m in re.finditer(r"(pexels|pixabay)-(\d+)\.mp4", line): ids.add(f"{m.group(1)}-{m.group(2)}")
    return ids

def add_source(src_md, row):
    new = not os.path.exists(src_md)
    os.makedirs(os.path.dirname(os.path.abspath(src_md)), exist_ok=True)
    with open(src_md, "a", encoding="utf-8") as f:
        if new:
            f.write("# Nguồn hình / video / nhạc\n\n| file | nguồn | link | tác giả | giấy phép | ngày |\n|---|---|---|---|---|---|\n")
        f.write(row + "\n")

def cmd_search(a):
    want = [a.provider] if a.provider != "auto" else ["pexels", "pixabay"]
    keys = {p: get_key(KEYS[p]) for p in want}
    if not any(keys.values()):
        names = " hoặc ".join(KEYS[p] for p in want)
        print(json.dumps({"error": f"thiếu khoá {names}", "missing": [KEYS[p] for p in want]}, ensure_ascii=False))
        sys.stderr.write(f"broll: thiếu {names} (đặt trong env hoặc .env; lấy miễn phí ở pexels.com/api, pixabay.com/api/docs)\n")
        return 3
    os.makedirs(a.out, exist_ok=True)
    src_md = sources_path(a.out, a.sources); have = known_ids(a.out, src_md)
    got, skipped, errors, used = [], 0, {}, []
    for p in want:
        if len(got) >= a.n or not keys.get(p): continue
        used.append(p)
        try:
            items = (search_pexels if p == "pexels" else search_pixabay)(a.q, a.n, a.orientation, a.min_dur, keys[p])
        except ApiError as e:
            errors[p] = str(e); sys.stderr.write(f"broll: {p} lỗi — {e}\n"); continue
        for it in items:
            if len(got) >= a.n: break
            name = f"{it['provider']}-{it['id']}.mp4"
            if f"{it['provider']}-{it['id']}" in have: skipped += 1; continue
            path = os.path.join(a.out, name)
            try:
                download(it["url"], path)
            except ApiError as e:
                errors[name] = str(e); continue
            have.add(f"{it['provider']}-{it['id']}")
            author = (it["author"] or "").replace("|", "/")
            add_source(src_md, f"| {name} | {it['provider']} | {it['page']} | {author} | {LICENSE[it['provider']]} | {datetime.date.today().isoformat()} |")
            got.append({"file": name, "w": it["w"], "h": it["h"], "dur": it["dur"], "page": it["page"], "author": it["author"]})
            sys.stderr.write(f"broll: tải {name} {it['w']}×{it['h']} {it['dur']}s\n")
    res = {"provider": "+".join(used), "query": a.q, "downloaded": got, "skipped_existing": skipped, "sources": src_md}
    if errors: res["errors"] = errors
    print(json.dumps(res, ensure_ascii=False))
    return 1 if (errors and not got and skipped == 0) else 0

def cmd_list(a):
    d = a.dir
    if not os.path.isdir(d):
        print(f"(chưa có thư mục {d})"); return 0
    src_md = sources_path(d, a.sources); src = {}
    if os.path.exists(src_md):
        for line in open(src_md, encoding="utf-8", errors="ignore"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 6 and cells[0].endswith(".mp4"): src[cells[0]] = cells
    rows = []
    for fn in sorted(os.listdir(d)):
        if not fn.lower().endswith((".mp4", ".mov", ".webm")): continue
        p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                            "-of", "json", os.path.join(d, fn)], capture_output=True, text=True)
        try:
            j = json.loads(p.stdout); s = j["streams"][0]; dur = float(j["format"]["duration"]); wh = f"{s['width']}×{s['height']}"
        except Exception:
            dur, wh = 0.0, "?"
        c = src.get(fn)
        rows.append({"file": fn, "size": wh, "dur": round(dur, 1), "provider": c[1] if c else "", "page": c[2] if c else "",
                     "author": c[3] if c else "", "license": c[4] if c else "CHƯA GHI NGUỒN"})
    if a.json:
        print(json.dumps(rows, ensure_ascii=False)); return 0
    print("| file | kích thước | giây | nguồn | tác giả | giấy phép |\n|---|---|---|---|---|---|")
    for r in rows: print(f"| {r['file']} | {r['size']} | {r['dur']} | {r['page'] or r['provider']} | {r['author']} | {r['license']} |")
    print(f"({len(rows)} file)")
    return 0

def main():
    ap = argparse.ArgumentParser(description="B-roll miễn phí có giấy phép (Pexels/Pixabay).")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("search"); s.add_argument("--q", required=True)
    s.add_argument("--provider", default="auto", choices=["auto", "pexels", "pixabay"]); s.add_argument("--n", type=int, default=5)
    s.add_argument("--orientation", default="portrait", choices=["portrait", "landscape", "square", "any"])
    s.add_argument("--min-dur", type=float, default=4.0); s.add_argument("--out", required=True); s.add_argument("--sources")
    l = sub.add_parser("list"); l.add_argument("dir"); l.add_argument("--sources"); l.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.cmd == "search": return cmd_search(a)
    if a.cmd == "list": return cmd_list(a)
    ap.print_help(); return 2

if __name__ == "__main__":
    sys.exit(main())
