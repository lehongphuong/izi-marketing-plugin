#!/usr/bin/env python3
"""cutout.py — raw/<tên>.png (nền xanh thuần #00FF00) → cut/<tên>.png: PNG trong suốt, khử viền xanh, cắt sát hình + 8 px.

  $LIB/.venv/bin/python mkt/bin/series/library/cutout.py --lib mkt/series/library [tên…]
  (không ghi tên: mọi hình trong raw/ trừ bối cảnh bg_*)

Giữ nguyên xám (chưa tram) để tập phim tự in tram đúng cỡ hiển thị (tools/prep.py --key trên raw/). Vật màu điểm vẽ đỏ thuần giữ đỏ
ở đây; prep.py của tập đổi sang màu điểm của series. Cần numpy + Pillow (chạy bằng python của lemo-opuscar .venv).
"""
import argparse, glob, os, sys

import numpy as np
from PIL import Image, ImageFilter


def sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def main():
    ap = argparse.ArgumentParser(prog="cutout.py")
    ap.add_argument("--lib", default="mkt/series/library")
    ap.add_argument("names", nargs="*")
    a = ap.parse_args()
    lib = os.path.abspath(a.lib)
    raw = os.path.join(lib, "raw")
    names = a.names or [os.path.basename(f)[:-4] for f in sorted(glob.glob(os.path.join(raw, "*.png")))
                        if not os.path.basename(f).startswith("bg_")]
    os.makedirs(os.path.join(lib, "cut"), exist_ok=True)
    bad = 0
    for n in names:
        p = os.path.join(raw, n + ".png")
        if not os.path.exists(p):
            print(f"cutout.py: không thấy raw/{n}.png", file=sys.stderr); bad += 1; continue
        rgb = np.asarray(Image.open(p).convert("RGB")).astype(np.float32) / 255
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        a_ = 1 - sm(.10, .28, g - np.maximum(r, b))
        am = Image.fromarray((a_ * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7))
        a_ = np.asarray(am).astype(np.float32) / 255
        g2 = np.minimum(g, np.maximum(r, b) + .03)                      # khử viền xanh
        im = Image.fromarray((np.clip(np.dstack([r, g2, b, a_]), 0, 1) * 255).astype(np.uint8), "RGBA")
        bb = im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
        if bb: im = im.crop((max(0, bb[0] - 8), max(0, bb[1] - 8), min(im.width, bb[2] + 8), min(im.height, bb[3] + 8)))
        im.save(os.path.join(lib, "cut", n + ".png"))
        print(n, im.size)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
