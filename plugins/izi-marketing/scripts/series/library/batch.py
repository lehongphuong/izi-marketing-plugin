#!/usr/bin/env python3
"""batch.py — vẽ hình cho kho của sổ phim bằng Gemini image: Batch API (nửa giá) hoặc generateContent thường (--mode std, hình gấp).

  batch.py submit [tên…] --lib mkt/series/library [--jobs jobs-F-007.json] [--state batch-F-007.json] --notes <SERIES-NOTES.md>|none [--mode batch|std]
  batch.py poll          --lib … [--state …]          trạng thái lô cuối
  batch.py fetch         --lib … [--state …]          lưu raw/<tên>.png cho mọi request đã xong, in lỗi
  batch.py reject <tên> "<lý do>" --lib … --notes <file>|none     raw/<tên>.png → rejected/<tên>-<k>.png + dòng bảng Loại trong notes

- File job/lịch sử: cờ --jobs/--state hoặc env JOBS/BATCH_STATE (mặc định jobs.json/batch.json), đường dẫn tương đối tính từ --lib.
  Mỗi tập dùng <tag> riêng (jobs-F-007.json, batch-F-007.json; casting: cast-<id>) để chạy song song không đè nhau.
- submit: chỉ gửi job chưa có raw/<tên>.png. Kiểm ngân sách tháng (series.py cost check: vượt IMG_BUDGET_MONTH → exit 5) và số lần sinh
  (đọc mọi batch-*.json: tên đã gửi ≥ 1 + image.max_regen lần → exit 7). Gửi xong ghi dòng COST (img_batch | img_std) vào --notes.
  --notes bắt buộc; chỉ ghi "none" khi thử (không tính tiền vào sổ).
- Prompt = prompts/<tên>.txt + "\\n\\n" + prompts/_suffix.txt; ảnh tham chiếu refs/<r>.jpg nhúng inline.
- Khoá GEMINI_API_KEY lấy từ env hoặc .env gần nhất ở thư mục trên (--lib rồi thư mục hiện tại). Không bao giờ in khoá.
  Model: env IMG_MODEL hoặc SERIES.json image.model (mặc định gemini-3.1-flash-image). Env IZI_GEMINI_BASE trỏ sang API giả khi test.
Mã thoát: 0 ok · 1 lỗi API/mạng · 2 sai tham số · 3 thiếu khoá · 5 vượt trần ảnh tháng · 7 quá số lần sinh lại.
"""
import argparse, base64, datetime, glob, json, os, re, shutil, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import series as S  # noqa: E402

BASE = os.environ.get("IZI_GEMINI_BASE", "https://generativelanguage.googleapis.com").rstrip("/")
API = BASE + "/v1beta"


def fail(msg, code=2):
    print(f"batch.py: {msg}", file=sys.stderr); sys.exit(code)


def find_key(lib):
    k = os.environ.get("GEMINI_API_KEY")
    if k: return k
    seen = set()
    for start in (os.path.abspath(lib), os.getcwd()):
        d = start
        while d not in seen:
            seen.add(d)
            f = os.path.join(d, ".env")
            if os.path.isfile(f):
                for line in open(f, encoding="utf-8", errors="ignore"):
                    line = line.strip()
                    if line.startswith("export "): line = line[7:]
                    if line.startswith("GEMINI_API_KEY="): return line.split("=", 1)[1].strip().strip('"').strip("'")
            nd = os.path.dirname(d)
            if nd == d: break
            d = nd
    fail("thiếu GEMINI_API_KEY (env hoặc .env)", 3)


def clean(msg, key):
    msg = str(msg)
    if key and len(key) > 4: msg = msg.replace(key, "***")
    return re.sub(r"([?&]key=)[^&\s]+", r"\1***", msg)


def call(method, url, key, body=None, timeout=600):
    """→ (status, json|None, raw). Không ném lỗi HTTP."""
    req = urllib.request.Request(url, json.dumps(body).encode() if body is not None else None,
                                 {"Content-Type": "application/json", "x-goog-api-key": key, "User-Agent": "izi-mkt-series/1.0"},
                                 method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read(); st = r.status
    except urllib.error.HTTPError as e:
        raw = e.read() or b""; st = e.code
    except Exception as e:
        fail(clean(f"lỗi mạng: {type(e).__name__}: {getattr(e, 'reason', e)}", key), 1)
    try: j = json.loads(raw.decode("utf-8")) if raw else None
    except ValueError: j = None
    return st, j, raw


def rel(lib, p):
    return p if os.path.isabs(p) or os.path.dirname(p) else os.path.join(lib, p)


def request_for(lib, job):
    suffix = open(os.path.join(lib, "prompts", "_suffix.txt"), encoding="utf-8").read().strip() \
        if os.path.exists(os.path.join(lib, "prompts", "_suffix.txt")) else ""
    prompt = open(os.path.join(lib, "prompts", job["name"] + ".txt"), encoding="utf-8").read().strip()
    if suffix: prompt += "\n\n" + suffix
    parts = []
    for r in job.get("refs") or []:
        with open(os.path.join(lib, "refs", r + ".jpg"), "rb") as f:
            parts.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(f.read()).decode()}})
    parts.append({"text": prompt})
    return {"contents": [{"role": "user", "parts": parts}],
            "generation_config": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": job["aspect"]}}}


def image_of(resp):
    for c in (resp or {}).get("candidates", []) or []:
        for p in (c.get("content") or {}).get("parts", []) or []:
            d = p.get("inlineData") or p.get("inline_data")
            if d and d.get("data"): return d["data"]
    return None


def history(lib):
    """Mọi lần đã gửi: {tên: số lần}, đọc mọi batch-*.json (và batch.json cũ)."""
    cnt = {}
    for f in sorted(set(glob.glob(os.path.join(lib, "batch-*.json")) + glob.glob(os.path.join(lib, "batch.json")))):
        try: hist = json.load(open(f, encoding="utf-8"))
        except (OSError, ValueError): continue
        for h in hist if isinstance(hist, list) else []:
            for n in h.get("jobs") or []: cnt[n] = cnt.get(n, 0) + 1
    return cnt


def notes_src(notes):
    return S.notes_source(S.read(notes, ""), notes)


def cmd_submit(a, lib, m, sj):
    if not a.notes: fail("submit cần --notes <SERIES-NOTES.md> (chỉ ghi 'none' khi thử)")
    jp, stp = rel(lib, a.jobs), rel(lib, a.state)
    if not os.path.exists(jp): fail(f"không thấy {jp}")
    jobs = json.load(open(jp, encoding="utf-8"))
    want = set(a.names)
    unknown = want - {j["name"] for j in jobs}
    if unknown: fail(f"không có trong {os.path.basename(jp)}: {', '.join(sorted(unknown))}")
    jobs = [j for j in jobs if (not want or j["name"] in want) and not os.path.exists(os.path.join(lib, "raw", j["name"] + ".png"))]
    if not jobs:
        print(json.dumps({"requests": 0, "note": "mọi hình đã có raw/<tên>.png"}, ensure_ascii=False)); return 0
    max_regen = int((sj.get("image") or {}).get("max_regen", 2))
    cnt = history(lib)
    over = [j["name"] for j in jobs if cnt.get(j["name"], 0) >= 1 + max_regen]
    if over:
        print(f"batch.py: {', '.join(over)} đã sinh {1 + max_regen} lần — ghép bằng code/kho hoặc đổi khung (ghi TREATMENT.md)", file=sys.stderr)
        return 7
    kind = "img_std" if a.mode == "std" else "img_batch"
    if m is not None and os.path.exists(m.p("SERIES.json")):
        ok, info = S.cost_check(m, len(jobs), kind)
        if not ok:
            print(json.dumps(info, ensure_ascii=False))
            print(f"BUDGET_OVER: tháng {info['month']} ₫{S.vnd(info['img'] + info['pending_img'] + info['need'])} > ₫{S.vnd(info['budget'])}",
                  file=sys.stderr)
            return 5
    key = find_key(lib)
    model = os.environ.get("IMG_MODEL") or (sj.get("image") or {}).get("model") or "gemini-3.1-flash-image"
    hist = json.load(open(stp, encoding="utf-8")) if os.path.exists(stp) else []
    at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    names = [j["name"] for j in jobs]
    if a.mode == "batch":
        body = {"batch": {"display_name": f"izi-series-{os.path.splitext(os.path.basename(stp))[0]}", "input_config": {"requests": {"requests": [
            {"request": request_for(lib, j), "metadata": {"key": j["name"]}} for j in jobs]}}}}
        st, r, raw = call("POST", f"{API}/models/{model}:batchGenerateContent", key, body)
        if st != 200 or not r or not r.get("name"): fail(clean(f"HTTP {st}: {raw[:400]!r}", key), 1)
        hist.append({"name": r["name"], "n": len(jobs), "jobs": names, "mode": "batch", "model": model, "at": at})
        charged, label = len(jobs), f"batch {r['name'].split('/')[-1][:8]}…"
        res = {"batch": r["name"], "requests": len(jobs)}
    else:
        saved, charged, failed = [], 0, []
        for j in jobs:
            st, r, raw = call("POST", f"{API}/models/{model}:generateContent", key, request_for(lib, j))
            if st == 429:
                failed.append(j["name"]); print(f"batch.py: {j['name']}: 429 (không tính phí)", file=sys.stderr); continue
            if st != 200:
                failed.append(j["name"]); print(clean(f"batch.py: {j['name']}: HTTP {st} {raw[:200]!r}", key), file=sys.stderr); continue
            charged += 1
            img = image_of(r)
            if not img:
                failed.append(j["name"]); print(f"batch.py: {j['name']}: không có ảnh trong phản hồi (vẫn tính phí)", file=sys.stderr); continue
            os.makedirs(os.path.join(lib, "raw"), exist_ok=True)
            with open(os.path.join(lib, "raw", j["name"] + ".png"), "wb") as f: f.write(base64.b64decode(img))
            saved.append(j["name"])
        hist.append({"name": f"std-{at}", "n": len(jobs), "jobs": names, "mode": "std", "model": model, "at": at, "saved": saved})
        label = "thường"
        res = {"mode": "std", "saved": saved, "failed": failed}
    with open(stp, "w", encoding="utf-8") as f: json.dump(hist, f, ensure_ascii=False, indent=1); f.write("\n")
    if a.notes != "none" and charged:
        unit = S.unit_price(sj, kind) if sj else (2000 if kind == "img_std" else 1000)
        S.notes_add_cost(a.notes, notes_src(a.notes), kind, charged, unit, f"{charged} hình mới {', '.join(names)} ({label})", at=at)
    res["cost_row"] = a.notes != "none" and bool(charged)
    print(json.dumps(res, ensure_ascii=False))
    return 0 if a.mode == "batch" or not res.get("failed") else 1


def cmd_poll_fetch(a, lib):
    stp = rel(lib, a.state)
    if not os.path.exists(stp): fail(f"không thấy {stp} (chưa submit)")
    hist = json.load(open(stp, encoding="utf-8"))
    b = next((h for h in reversed(hist) if h.get("mode", "batch") == "batch"), None)
    if not b: fail("chưa có lô batch nào trong " + os.path.basename(stp))
    key = find_key(lib)
    st, r, raw = call("GET", f"{API}/{b['name']}", key)
    if st != 200 or r is None: fail(clean(f"HTTP {st}: {raw[:300]!r}", key), 1)
    state = (r.get("metadata") or {}).get("state") or r.get("state")
    print(f"state: {state} | done: {r.get('done')}")
    if a.cmd != "fetch": return 0
    resp = r.get("response") or {}
    inl = (resp.get("inlinedResponses") or {})
    inl = inl.get("inlinedResponses", inl) if isinstance(inl, dict) else inl
    inl = inl or ((r.get("dest") or {}).get("inlinedResponses") or [])
    if isinstance(inl, dict): inl = inl.get("inlinedResponses", [])
    ok = bad = 0
    for i, it in enumerate(inl or []):
        k = (it.get("metadata") or {}).get("key") or (b["jobs"][i] if i < len(b["jobs"]) else f"item{i}")
        img = image_of(it.get("response"))
        if img:
            os.makedirs(os.path.join(lib, "raw"), exist_ok=True)
            with open(os.path.join(lib, "raw", k + ".png"), "wb") as f: f.write(base64.b64decode(img))
            ok += 1
        else:
            bad += 1; print("FAIL", k, json.dumps(it, ensure_ascii=False)[:300])
    print(f"saved {ok} failed {bad}")
    return 0


def cmd_reject(a, lib):
    if len(a.names) != 2: fail('reject cần <tên> "<lý do>"')
    if not a.notes: fail("reject cần --notes <SERIES-NOTES.md> (hoặc none)")
    name, why = a.names
    src = os.path.join(lib, "raw", name + ".png")
    if not os.path.exists(src): fail(f"không thấy raw/{name}.png")
    os.makedirs(os.path.join(lib, "rejected"), exist_ok=True)
    k = 1 + len(glob.glob(os.path.join(lib, "rejected", f"{name}-*.png")))
    dst = os.path.join(lib, "rejected", f"{name}-{k}.png")
    shutil.move(src, dst)
    if a.notes != "none":
        S.notes_add_index(a.notes, notes_src(a.notes), "Loại", f"| {name}-{k}.png | {k} | {why} |")
    print(json.dumps({"rejected": f"rejected/{name}-{k}.png", "k": k}, ensure_ascii=False))
    return 0


def main():
    ap = argparse.ArgumentParser(prog="batch.py")
    ap.add_argument("cmd", choices=["submit", "poll", "fetch", "reject"])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--lib", default="mkt/series/library")
    ap.add_argument("--jobs", default=os.environ.get("JOBS", "jobs.json"))
    ap.add_argument("--state", default=os.environ.get("BATCH_STATE", "batch.json"))
    ap.add_argument("--notes")
    ap.add_argument("--mode", choices=["batch", "std"], default="batch")
    a = ap.parse_args()
    lib = os.path.abspath(a.lib)
    if not os.path.isdir(lib): fail(f"không thấy thư viện {lib}")
    m = S.Mkt(os.path.dirname(os.path.dirname(lib)))
    sj = m.sj(required=False)
    if a.cmd == "submit": return cmd_submit(a, lib, m, sj)
    if a.cmd in ("poll", "fetch"): return cmd_poll_fetch(a, lib)
    return cmd_reject(a, lib)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except S.Fail as ex:
        print(f"batch.py: {ex}", file=sys.stderr); sys.exit(ex.code)
