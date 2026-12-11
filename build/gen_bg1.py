import numpy as np, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(__file__))
from paperlib import *
from paperlib import _smooth

OUT = "/root/.buddy/work/chats/create-an-animation-on-the-given-d24797/kite/assets/bg"
TX = "/root/.buddy/work/chats/create-an-animation-on-the-given-d24797/kite/assets/tx"
os.makedirs(OUT, exist_ok=True); os.makedirs(TX, exist_ok=True)
W, H = 1920, 1080


def blank(w, h):
    return np.zeros((h, w, 4), np.float32)


def put(canvas, img, x=0, y=0):
    """alpha-composite PIL RGBA onto numpy RGBA canvas at x,y (clipped)."""
    ch, cw = canvas.shape[:2]
    a = np.asarray(img, np.float32)
    ih, iw = a.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(cw, x + iw), min(ch, y + ih)
    if x1 <= x0 or y1 <= y0:
        return canvas
    src = a[y0 - y : y1 - y, x0 - x : x1 - x]
    dst = canvas[y0:y1, x0:x1]
    sa = src[..., 3:4] / 255.0
    da = dst[..., 3:4] / 255.0
    oa = sa + da * (1 - sa)
    with np.errstate(divide="ignore", invalid="ignore"):
        rgb = (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
    dst[..., :3] = np.where(oa > 0, rgb, 0)
    dst[..., 3:4] = oa * 255
    return canvas


def save_rgba(canvas, name, path=OUT):
    Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), "RGBA").save(
        os.path.join(path, name), optimize=True)
    print("wrote", name, canvas.shape[1], "x", canvas.shape[0])


def sheet(name, stops, h=H, w=W, seed=0):
    arr = grad_stops(h, w, stops, seed=seed)
    c = blank(w, h); c[..., :3] = arr; c[..., 3] = 255
    save_rgba(c, name)


# ---------------------------------------------------------------- skies
sheet("sky_day.png", [(0, (140, 194, 216)), (0.45, (178, 212, 220)), (0.72, (226, 214, 186)), (1, (240, 205, 156))], seed=11)
sheet("sky_dusk.png", [(0, (96, 104, 158)), (0.4, (150, 128, 172)), (0.72, (226, 150, 104)), (1, (240, 190, 132))], seed=12)
sheet("sky_night.png", [(0, (14, 18, 44)), (0.5, (30, 36, 80)), (0.85, (52, 62, 118)), (1, (64, 72, 126))], seed=13)
sheet("sky_storm.png", [(0, (58, 64, 76)), (0.45, (92, 99, 110)), (0.8, (120, 126, 134)), (1, (138, 143, 150))], seed=14)
sheet("sky_dawn.png", [(0, (110, 120, 146)), (0.5, (150, 156, 172)), (1, (212, 198, 184))], seed=15)


# ---------------------------------------------------------------- far clouds
def cloud(size, seed, rgb=(246, 243, 233)):
    w, h = size
    m = np.zeros((h, w), np.float32)
    r = np.random.default_rng(seed)
    cx, cy = w * 0.5, h * 0.62
    for i in range(9):
        bw = r.uniform(0.10, 0.26) * w
        bh = r.uniform(0.22, 0.46) * h
        ox = (i - 4) / 4.4 * w * 0.34 + r.normal(0, w * 0.02)
        oy = r.normal(0, h * 0.05) + abs(i - 4) * h * 0.02
        mm = np.zeros((h, w), np.float32)
        yy, xx = np.mgrid[0:h, 0:w]
        e = (((xx - (cx + ox)) / (bw / 2)) ** 2 + ((yy - (cy + oy)) / (bh / 2)) ** 2)
        mm = (e < 1).astype(np.float32)
        m = np.maximum(m, mm)
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    # torn bottom edge
    m *= torn_band_top((h, w), int(h * 0.90), amp=h * 0.06, seed=seed + 3)
    return composite((h, w), m, rgb, seed=seed, wobble=0.05, rim_w=1.6)


c = blank(W, 700)
for i, (x, y, s, sd) in enumerate([(-40, 120, 520, 21), (330, 60, 640, 22),
                                   (900, 150, 560, 23), (1320, 70, 680, 24)]):
    put(c, cloud((s, int(s * 0.6)), sd), x, y)
save_rgba(c, "clouds_far.png")

c = blank(W, 900)
for i, (x, y, s, sd) in enumerate([(120, 380, 760, 31), (760, 470, 900, 32),
                                   (1480, 340, 700, 33)]):
    put(c, cloud((s, int(s * 0.58)), sd, (232, 228, 216)), x, y)
save_rgba(c, "clouds_mid.png")


# ---------------------------------------------------------------- hills
def hill_layer(w, h, ridge, rgb, seed, rough=7.0, amp=26):
    xs = np.arange(w)
    n = fbm(1, w, seed, 5, 120)[0]
    n2 = fbm(1, w, seed + 5, 3, 11)[0]
    edge = ridge + (n - 0.5) * 2 * amp + (n2 - 0.5) * amp * 0.7
    yy = np.arange(h)[:, None]
    m = _smooth(((yy >= edge[None, :]).astype(np.float32)) * 255, 1.6) / 255
    return composite((h, w), m, rgb, seed=seed, wobble=0.07, rim_w=2.0)


c = blank(W, 620)
put(c, hill_layer(W, 620, 210, (126, 138, 92), 41, amp=22), 0, 0)
put(c, hill_layer(W, 620, 300, (104, 118, 76), 42, amp=20), 0, 0)


def tree_blob(w, h, rgb, seed, torn=6.0):
    r = np.random.default_rng(seed)
    cx, cy = w / 2, h * 0.55
    m = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    for i in range(5):
        bw = w * r.uniform(0.28, 0.5)
        bh = h * r.uniform(0.3, 0.5)
        ox, oy = r.normal(0, w * 0.12), r.normal(0, h * 0.1)
        e = ((xx - (cx + ox)) / (bw / 2)) ** 2 + ((yy - (cy + oy)) / (bh / 2)) ** 2
        m = np.maximum(m, (e < 1).astype(np.float32))
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(1.4)), np.float32) / 255
    return composite((w, h), m, rgb, seed=seed, rim_w=2.2)


for i, (x, s, sd, col) in enumerate([(70, 150, 51, (86, 100, 62)), (300, 120, 52, (78, 92, 58)),
                                     (1520, 165, 53, (86, 100, 62)), (1760, 130, 54, (74, 88, 56))]):
    put(c, tree_blob(s, int(s * 0.9), col, sd), x, 200 - s // 3)
save_rgba(c, "hills_far.png")
