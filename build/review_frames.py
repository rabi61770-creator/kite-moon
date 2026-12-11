"""Numeric frame review: run over snapshot PNGs, report brightness, red-kite
bbox/centroid, and where the moon is, so blocking can be checked without eyes.

usage: python3 review_frames.py <dir-or-file> [...]
"""
import sys, os, glob
import numpy as np
from PIL import Image


def stats(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    out = {"file": os.path.basename(path), "w": w, "h": h}
    lum = a.mean(2)
    out["mean"] = round(float(lum.mean()), 1)
    out["p1"] = round(float(np.percentile(lum, 1)), 1)
    out["p99"] = round(float(np.percentile(lum, 99)), 1)
    # thirds
    out["top"] = round(float(lum[:h // 3].mean()), 1)
    out["mid"] = round(float(lum[h // 3:2 * h // 3].mean()), 1)
    out["bot"] = round(float(lum[2 * h // 3:].mean()), 1)
    # red kite mask
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (r > 120) & (r - g > 45) & (r - b > 45)
    if m.sum() > 400:
        ys, xs = np.where(m)
        out["red%"] = round(100 * float(m.mean()), 2)
        out["redbox"] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        out["redc"] = [int(xs.mean()), int(ys.mean())]
    # bright disc (moon / lightning)
    bright = (lum > 205) & (abs(r - b) < 40)
    if bright.sum() > 2000:
        ys, xs = np.where(bright)
        out["brightc"] = [int(xs.mean()), int(ys.mean())]
        out["bright%"] = round(100 * float(bright.mean()), 2)
    return out


def main(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            files += sorted(glob.glob(os.path.join(p, "*.png")))
        else:
            files.append(p)
    for f in files:
        print(stats(f))


if __name__ == "__main__":
    main(sys.argv[1:])
