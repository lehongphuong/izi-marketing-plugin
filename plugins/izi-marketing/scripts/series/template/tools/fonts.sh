#!/bin/sh
# tools/fonts.sh — font subsets for the five roles (balloon, heavy, sfx, label, hand) from Google Fonts (SIL OFL 1.1), downloaded if missing:
#   fonts/<role>.woff2 (the page) + fonts/<role>.ttf (meta.py checks glyph coverage with fontTools).
# Families: episode.json series.fonts. Characters: everything in beats.json, film.js, SCRIPT.md + ASCII (+ the full Vietnamese alphabet when lang=vi).
# Delete fonts/* and rerun after adding text in a new script. FONTS_OFFLINE=1 skips the download. Never fails the build (exit 0):
# a missing face falls back to a system font, and meta.py reports what it could not check.
HERE=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$HERE/fonts"
[ "${FONTS_OFFLINE:-0}" = 1 ] && { echo "fonts: offline, skipped"; exit 0; }
python3 - "$HERE" <<'PY' || echo "fonts: download failed (system fallback faces will be used)"
import json, os, re, sys, unicodedata, urllib.parse, urllib.request
here = sys.argv[1]
ep = json.load(open(os.path.join(here, "episode.json"), encoding="utf-8"))
ser = ep.get("series", {})
s = set(chr(c) for c in range(32, 127))
for f in ("beats.json", "film.js", "SCRIPT.md"):
    p = os.path.join(here, f)
    if os.path.exists(p): s |= set(unicodedata.normalize("NFC", open(p, encoding="utf-8").read()))
if ser.get("lang", "vi") == "vi":
    for b in "aăâeêioôơuưyAĂÂEÊIOÔƠUƯY":
        for t in ["", "́", "̀", "̉", "̃", "̣"]: s.add(unicodedata.normalize("NFC", b + t))
    s |= set("đĐ")
s |= set("…·–—“”‘’×#!?")
text = "".join(sorted(c for c in s if c.isprintable() and not c.isspace() or c == " "))
MODERN = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
def get(url, ua=None):
    req = urllib.request.Request(url, headers={"User-Agent": ua} if ua else {"User-Agent": "curl/8"})
    with urllib.request.urlopen(req, timeout=60) as r: return r.read()
ok = 0
for role, fam in (ser.get("fonts") or {}).items():
    q = "family=" + urllib.parse.quote(fam.replace(" ", "+"), safe="+:,@;.") + "&text=" + urllib.parse.quote(text)
    for ext, ua in (("woff2", MODERN), ("ttf", None)):
        out = os.path.join(here, "fonts", f"{role}.{ext}")
        if os.path.exists(out) and os.path.getsize(out) > 0: continue
        try:
            css = get("https://fonts.googleapis.com/css2?" + q, ua).decode("utf-8", "ignore")
            urls = re.findall(r"url\((https://[^)]+)\)", css)
            if not urls: raise RuntimeError("no font url in the CSS")
            data = get(urls[0])
            open(out, "wb").write(data); ok += 1; print(f"font {role}.{ext} ({fam})")
        except Exception as e:
            print(f"fonts: {role}.{ext} ({fam}) failed: {e}", file=sys.stderr)
print("fonts:", ok, "downloaded")
PY
exit 0
