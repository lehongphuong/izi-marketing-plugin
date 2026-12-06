#!/usr/bin/env python3
"""jobs.py — soạn prompt + danh sách việc vẽ cho kho hình của sổ phim (chỉ thư viện chuẩn).

  jobs.py add  --lib mkt/series/library --jobs jobs-<tag>.json --name <tên> --kind char|duo|bg|prop --chars a[,b]
               --aspect 3:4|4:3|9:16|1:1|16:9 --pose "<mô tả tiếng Anh>" [--refs r1,r2]
  jobs.py list --jobs jobs-<tag>.json [--lib …]

add ghi prompts/<tên>.txt = khối "Prompt khoá" của từng nhân vật (characters/<id>.md) + pose + khối KEY (char/duo: nền xanh thuần
#00FF00) hoặc khối BG (bg/prop: không người, không chữ, kín khung), rồi thêm/thay job {"name","aspect","refs","kind","chars"} vào file jobs.
Đuôi phong cách (_suffix.txt) do batch.py nối khi gửi.

Luật tham chiếu (bài học casting): char chỉ nhận refs ở dòng "Refs:" của chính nhân vật đó; duo chỉ nhận refs của hai nhân vật;
bg/prop không nhận ref nhân vật. Không ghi --refs → lấy đúng refs của nhân vật (bg/prop: không ref). Vi phạm → exit 2.
Prompt có cụm thuộc "## Cấm vẽ" của nhân vật trong hình → exit 2.
<tag> = F-007 (tập) hoặc cast-<id> (casting). Mã thoát: 0 ok · 2 sai tham số / vi phạm luật.
"""
import argparse, json, os, re, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import series as S  # noqa: E402

KEY = ("Exactly one person: one head, two arms, two hands with five fingers each. "
       "Background: flat solid pure green (#00FF00) chroma key, completely empty: no floor, no props, no cast shadow on the background.")
KEY2 = ("Exactly two people, each with one head, two arms and two hands with five fingers. "
        "Background: flat solid pure green (#00FF00) chroma key, completely empty: no floor, no props, no cast shadow on the background.")
BG = "No people, no animals, nobody at all. No text, no letters, no numbers, no signs with writing anywhere. Fills the frame edge to edge."
PROP = "Object insert panel. No faces. No text, no letters, no numbers, no signs with writing anywhere. Fills the frame edge to edge."
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_]{0,63}$")
ASPECTS = ("1:1", "3:4", "4:3", "9:16", "16:9", "2:3", "3:2")


def fail(msg):
    print(f"jobs.py: {msg}", file=sys.stderr); sys.exit(2)


def jobs_path(lib, jobs):
    return jobs if os.path.isabs(jobs) or os.path.dirname(jobs) else os.path.join(lib, jobs)


def cmd_add(a):
    lib = os.path.abspath(a.lib)
    chars_dir = os.path.join(os.path.dirname(lib), "characters")
    if not NAME_RE.match(a.name or ""): fail("--name chỉ gồm chữ thường, số, '_'")
    if a.aspect not in ASPECTS: fail(f"--aspect phải là {' | '.join(ASPECTS)}")
    ids = [c.strip() for c in (a.chars or "").split(",") if c.strip()]
    need = {"char": (1, 1), "duo": (2, 2), "bg": (0, 0), "prop": (0, 2)}[a.kind]
    if not need[0] <= len(ids) <= need[1]:
        fail(f"--kind {a.kind} cần {need[0]}" + (f"–{need[1]}" if need[1] != need[0] else "") + f" nhân vật (--chars), đang có {len(ids)}")
    all_chars = {os.path.basename(f)[:-3]: S.parse_character(os.path.join(chars_dir, f))
                 for f in (os.listdir(chars_dir) if os.path.isdir(chars_dir) else []) if f.endswith(".md")}
    chars = []
    for cid in ids:
        if cid not in all_chars: fail(f"nhân vật {cid} chưa có hồ sơ characters/{cid}.md (NEED_CASTING: {cid})")
        c = all_chars[cid]
        if not c["lock"]: fail(f"characters/{cid}.md thiếu khối ```text dưới '## Prompt khoá'")
        chars.append(c)
    own = [r for c in chars for r in c["refs"]] if a.kind in ("char", "duo") else []
    every_char_ref = {r for c in all_chars.values() for r in c["refs"]}
    refs = [r.strip() for r in a.refs.split(",") if r.strip()] if a.refs else list(own)
    for r in refs:
        if a.kind in ("char", "duo") and r not in own:
            fail(f"ref {r} không thuộc dòng Refs: của {', '.join(ids)} — {a.kind} chỉ nhận ref của chính nhân vật (không ref bối cảnh)")
        if a.kind in ("bg", "prop") and r in every_char_ref:
            fail(f"ref {r} là ref nhân vật — {a.kind} không nhận ref nhân vật")
        if not os.path.exists(os.path.join(lib, "refs", r + ".jpg")): fail(f"không thấy refs/{r}.jpg")
    pose = unicodedata.normalize("NFC", a.pose or "").strip()
    if not pose: fail("thiếu --pose")
    if a.kind == "char": prompt = f"{chars[0]['lock']} {pose} {KEY}"
    elif a.kind == "duo": prompt = f"Two people in one drawing. {chars[0]['lock']} AND {chars[1]['lock']} {pose} {KEY2}"
    elif a.kind == "bg": prompt = f"Background plate for a manga panel. {pose} {BG}"
    else: prompt = f"{PROP} " + " ".join(c["lock"] for c in chars) + f" {pose}"
    low = unicodedata.normalize("NFC", prompt).casefold()
    for c in chars:
        for ph in c["forbidden"]:
            if unicodedata.normalize("NFC", ph).casefold() in low: fail(f"prompt có cụm Cấm vẽ của {c['id']}: «{ph}»")
    os.makedirs(os.path.join(lib, "prompts"), exist_ok=True)
    with open(os.path.join(lib, "prompts", a.name + ".txt"), "w", encoding="utf-8") as f:
        f.write(prompt.strip() + "\n")
    jp = jobs_path(lib, a.jobs)
    jobs = json.load(open(jp, encoding="utf-8")) if os.path.exists(jp) else []
    job = {"name": a.name, "aspect": a.aspect, "refs": refs, "kind": a.kind, "chars": ids}
    jobs = [j for j in jobs if j.get("name") != a.name] + [job]
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(jobs, f, ensure_ascii=False, indent=1); f.write("\n")
    print(json.dumps({"jobs": jp, "job": job, "prompt": f"prompts/{a.name}.txt", "n_jobs": len(jobs)}, ensure_ascii=False))
    return 0


def cmd_list(a):
    jp = jobs_path(os.path.abspath(a.lib), a.jobs)
    if not os.path.exists(jp): fail(f"không thấy {jp}")
    for j in json.load(open(jp, encoding="utf-8")):
        print(f"{j['name']:24s} {j.get('kind', '?'):5s} {j['aspect']:5s} chars={','.join(j.get('chars') or []) or '-'} refs={','.join(j.get('refs') or []) or '-'}")
    return 0


def main():
    ap = argparse.ArgumentParser(prog="jobs.py")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("add"); p.add_argument("--lib", default="mkt/series/library"); p.add_argument("--jobs", required=True)
    p.add_argument("--name", required=True); p.add_argument("--kind", required=True, choices=["char", "duo", "bg", "prop"])
    p.add_argument("--chars", default=""); p.add_argument("--aspect", required=True); p.add_argument("--pose", required=True); p.add_argument("--refs")
    p = sub.add_parser("list"); p.add_argument("--lib", default="mkt/series/library"); p.add_argument("--jobs", required=True)
    a = ap.parse_args()
    if a.cmd == "add": return cmd_add(a)
    if a.cmd == "list": return cmd_list(a)
    ap.print_help(); return 2


if __name__ == "__main__":
    sys.exit(main())
