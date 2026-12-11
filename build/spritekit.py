"""Sprite kit: draw with PIL at 3x, then give the result real paper surface."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paperlib import fbm, grain


def canvas(w, h, ss=3):
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    return im, d, ss


def bz(p0, p1, p2, n=26):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append((round((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], 2),
                    round((1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1], 2)))
    return out


def wavy_band(w, h, x0, y0, x1, y1, width, amp, seed=0, n=14):
    """A cloth strip from (x0,y0) to (x1,y1) with a wavy centre line."""
    r = np.random.default_rng(seed)
    dx, dy = x1 - x0, y1 - y0
    L = max(1e-3, (dx * dx + dy * dy) ** 0.5)
    nx, ny = -dy / L, dx / L
    top, bot = [], []
    for i in range(n + 1):
        t = i / n
        cx, cy = x0 + dx * t, y0 + dy * t
        k = np.sin(t * np.pi * 2.1 + 0.6) * amp + np.sin(t * np.pi * 5.0) * amp * 0.28
        wd = width * (1 + 0.25 * np.sin(t * np.pi * 3.0 + 1.1)) * 0.5
        top.append((cx + nx * (k + wd), cy + ny * (k + wd)))
        bot.append((cx + nx * (k - wd), cy + ny * (k - wd)))
    return top + bot[::-1]


def finish(im, seed, rim=(250, 245, 232), rim_amt=0.8, rim_w=3, dark=0.13, mottle=0.10,
           grain_amt=0.05, alpha=1.0, glow=None, bevel=9, ss=3):
    """Turn drawn RGBA art into paper: mottle, grain, white edge fibres, inner bevel."""
    if ss != 1:
        im = im.resize((round(im.size[0] / ss), round(im.size[1] / ss)), Image.LANCZOS)
    arr = np.asarray(im, np.float32)
    h, w = arr.shape[:2]
    a = arr[..., 3].copy()
    t = fbm(h, w, seed, 4, 150)
    arr[..., :3] *= (1 + (t - 0.5) * 2 * mottle)[..., None]
    arr[..., :3] += grain(h, w, grain_amt, seed + 2)[..., None] * 255
    ai = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    inner = np.asarray(ai.filter(ImageFilter.MinFilter(rim_w)), np.float32)
    ring = np.clip(a - inner, 0, 255) / 255.0 * rim_amt
    arr[..., :3] = arr[..., :3] * (1 - ring[..., None]) + np.array(rim, np.float32) * ring[..., None]
    inner2 = np.asarray(ai.filter(ImageFilter.MinFilter(bevel)), np.float32) / 255.0
    band = np.clip(a / 255.0 - inner2, 0, 1) * dark
    arr[..., :3] *= (1 - band[..., None])
    arr[..., 3] = np.clip(a * alpha, 0, 255)
    if glow is not None:
        arr[..., :3] *= (1 + glow[..., None])
    return np.clip(arr, 0, 255)


def save(arr, path, outdir):
    import os
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA").save(
        os.path.join(outdir, path), optimize=True)
    print("wrote", path, arr.shape[1], "x", arr.shape[0])
