import numpy as np, os, sys, json
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from paperlib import *
from paperlib import _smooth

OUT = "/root/.buddy/work/chats/create-an-animation-on-the-given-d24797/kite/assets/bg"
W, H = 1920, 1080
os.makedirs(OUT, exist_ok=True)


def blank(w, h):
    return np.zeros((h, w, 4), np.float32)


def put(canvas, img, x=0, y=0):
    ch, cw = canvas.shape[:2]
    a = np.asarray(img, np.float32) if not isinstance(img, np.ndarray) else img.astype(np.float32)
    ih, iw = a.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(cw, x + iw), min(ch, y + ih)
    if x1 <= x0 or y1 <= y0:
        return canvas
    src = a[y0 - y:y1 - y, x0 - x:x1 - x]
    dst = canvas[y0:y1, x0:x1]
    sa = src[..., 3:4] / 255.0
    da = dst[..., 3:4] / 255.0
    oa = sa + da * (1 - sa)
    with np.errstate(divide="ignore", invalid="ignore"):
        rgb = (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
    dst[..., :3] = np.where(oa > 0, rgb, 0)
    dst[..., 3:4] = oa * 255
    return canvas


def save_rgba(canvas, name):
    Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), "RGBA").save(
        os.path.join(OUT, name), optimize=True)
    print("wrote", name, canvas.shape[1], "x", canvas.shape[0])


def piece(w, h, pts, rgb, seed, rough=1.6, pad=10, rim_w=1.2, dark=0.10, wobble=0.05):
    """One cut-out shape on a small canvas: returns (img, dx, dy) for placing at x,y."""
    w, h = int(round(w)), int(round(h))
    size = (h + 2 * pad, w + 2 * pad)
    m = poly_mask(size, [(px + pad, py + pad) for px, py in pts], rough=rough, seed=seed)
    return composite(size, m, rgb, seed=seed, wobble=wobble, rim_w=rim_w, dark_edge=dark), 0, 0


def box(canvas, x, y, w, h, rgb, seed, rough=1.6, pad=8, dark=0.1, rim_w=1.2):
    w, h = int(round(w)), int(round(h))
    if w < 2 or h < 2:
        return canvas
    size = (h + 2 * pad, w + 2 * pad)
    m = poly_mask(size, [(pad, pad), (pad + w, pad), (pad + w, pad + h), (pad, pad + h)], rough, seed)
    img = composite(size, m, rgb, seed=seed, wobble=0.05, rim_w=rim_w, dark_edge=dark)
    return put(canvas, img, int(x) - pad, int(y) - pad)


def poly(canvas, x, y, w, h, pts, rgb, seed, rough=1.8, pad=10):
    w, h = int(round(w)), int(round(h))
    size = (h + 2 * pad, w + 2 * pad)
    m = poly_mask(size, [(px + pad, py + pad) for px, py in pts], rough, seed)
    img = composite(size, m, rgb, seed=seed, wobble=0.05, rim_w=1.4, dark_edge=0.09)
    return put(canvas, img, int(x) - pad, int(y) - pad)


def tree(canvas, x, y, size, rgb, seed, w=None, h=None):
    w = w or size
    h = h or int(size * 0.85)
    m = np.zeros((h, w), np.float32)
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = w / 2, h * 0.55
    for i in range(5):
        bw = w * r.uniform(0.3, 0.52); bh = h * r.uniform(0.3, 0.52)
        ox, oy = r.normal(0, w * 0.12), r.normal(0, h * 0.1)
        e = ((xx - (cx + ox)) / (bw / 2)) ** 2 + ((yy - (cy + oy)) / (bh / 2)) ** 2
        m = np.maximum(m, (e < 1).astype(np.float32))
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(1.4)), np.float32) / 255
    img = composite((h, w), m, rgb, seed=seed, rim_w=2.2)
    return put(canvas, img, int(x), int(y))


def overlay(canvas, fn):
    """Draw translucent marks without punching holes in the alpha channel."""
    ch, cw = canvas.shape[:2]
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im))
    base = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), "RGBA")
    return np.asarray(Image.alpha_composite(base, im), np.float32)


rng = np.random.default_rng(21)
TERRA = (198, 93, 59); TERRA_D = (150, 66, 44)
KRAFT = (201, 162, 122); BLUE = (44, 74, 122)
WHITE = (238, 233, 222)


# ------------------------------------------------------------------ village band
def village(seed0=0):
    w, h = W, 560
    c = blank(w, h)
    ground = h - 6
    wall = [(201, 162, 122), (191, 152, 114), (208, 172, 132), (184, 146, 110)]

    x = -30; i = 0
    while x < w:                                    # back row, dimmer
        bw = int(rng.integers(120, 200)); bh = int(rng.integers(110, 190))
        col = tuple(int(v * 0.8) for v in wall[i % 4])
        c = box(c, x, ground - bh - 40, bw, bh + 40, col, seed0 + i * 3, 1.4)
        c = box(c, x - 6, ground - bh - 52, bw + 12, 20, (168, 84, 58), seed0 + i * 3 + 1, 1.2)
        x += bw - int(rng.integers(0, 26)); i += 1

    x = -20; i = 0
    while x < w:                                    # front row
        bw = int(rng.integers(150, 230)); bh = int(rng.integers(150, 250))
        c = box(c, x, ground - bh, bw, bh + 6, wall[(i + 1) % 4], seed0 + 500 + i * 3, 1.8)
        c = box(c, x - 10, ground - bh - 18, bw + 20, 22, TERRA_D, seed0 + 501 + i * 3, 1.2)
        c = box(c, x - 10, ground - bh - 30, bw + 20, 14, TERRA, seed0 + 502 + i * 3, 1.2)
        dw, dh = int(bw * 0.28), int(min(bh * 0.55, 106))
        c = box(c, x + bw * 0.5 - dw / 2, ground - dh, dw, dh, BLUE, seed0 + 503 + i * 3, 1.2)
        if rng.random() < 0.85:
            ww, wh = int(bw * 0.16), int(bh * 0.14)
            wx = x + (bw * 0.18 if rng.random() < 0.5 else bw * 0.68)
            c = box(c, wx, ground - bh * 0.78, ww, wh, BLUE, seed0 + 504 + i * 3, 1.0)
        x += bw - int(rng.integers(4, 20)); i += 1

    tx, tw, th = 1215, 176, 250                   # temple
    c = box(c, tx, ground - th, tw, th, WHITE, seed0 + 900, 1.4)
    c = box(c, tx - 12, ground - th - 16, tw + 24, 20, (226, 220, 208), seed0 + 901, 1.2)
    c = box(c, tx + tw * 0.32, ground - th - 74, tw * 0.36, 60, (232, 226, 214), seed0 + 902, 2.0)
    for k in range(4):
        c = box(c, tx + tw * 0.42 - 6 + k * 2, ground - th - 118 - k * 12, tw * 0.16 - k * 4, 14,
                (236, 230, 218), seed0 + 903 + k, 1.0)
    c = box(c, tx + tw * 0.36, ground - 78, tw * 0.28, 78, (120, 84, 60), seed0 + 908, 1.0)
    c = box(c, tx + tw * 0.5 - 2, ground - th - 210, 5, 96, (120, 100, 84), seed0 + 910, 0.8, dark=0.04)
    c = poly(c, tx + tw * 0.5, ground - th - 212, 56, 46,
             [(0, 4), (54, 18), (0, 44)], (234, 110, 50), seed0 + 911, 1.6)

    nx = 1636                                      # neem tree
    c = box(c, nx + 40, ground - 250, 16, 250, (110, 82, 58), seed0 + 950, 2.0)
    for k, (ox, oy, s) in enumerate([(-10, -300, 250), (110, -340, 210), (30, -410, 220), (150, -280, 160)]):
        c = tree(c, nx + ox, ground + oy, s, (96, 112, 70), seed0 + 960 + k)
    return c


v = village(0)
save_rgba(v, "village_day.png")
a = v.astype(np.float32)
a[..., :3] = a[..., :3] * np.array([0.30, 0.34, 0.46], np.float32)
save_rgba(a, "village_night_base.png")


# ------------------------------------------------------------------ rooftops
def rooftop(seed=3, h=560):
    w = W
    c = blank(w, h)
    m = torn_band((h, w), 30, amp=3.0, seed=seed + 4)          # roof surface, torn top edge
    surf = composite((h, w), m, (196, 178, 152), seed=seed + 5, wobble=0.07, rim_w=1.6, dark_edge=0.06)
    c = put(c, surf, 0, 0)
    # corrugated cardboard lip along the top edge
    ch = 40
    tex = paper_rgb(ch, w, (154, 120, 90), seed + 1, fibre=0.7)[..., :3]
    arr = np.dstack([tex, np.full((ch, w), 255, np.float32)])
    lip = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(lip)
    for x in range(0, w, 9):
        d.line([(x, 5), (x, ch - 1)], fill=(92, 70, 52, 130), width=2)
        d.line([(x + 3, 5), (x + 3, ch - 1)], fill=(198, 170, 138, 95), width=1)
    ar = np.asarray(lip, np.float32)
    ar[..., 3] *= torn_band_top((ch, w), ch - 3, amp=1.6, seed=seed + 2)
    ar[..., 3] *= torn_band((ch, w), 2, amp=1.2, seed=seed + 8)
    c = put(c, Image.fromarray(ar.astype(np.uint8), "RGBA"), 0, 0)

    r = np.random.default_rng(seed + 9)
    marks = []
    for _ in range(26):
        x0, y0 = r.integers(0, w), r.integers(50, h)
        marks.append(("e", [x0, y0, x0 + r.integers(60, 260), y0 + r.integers(30, 120)],
                      (170, 154, 130, int(r.integers(16, 44)))))
    for _ in range(14):
        x0, y0 = r.integers(0, w), r.integers(50, h - 60)
        pts = [(x0, y0)]
        for k in range(r.integers(3, 7)):
            x0 += r.integers(-40, 40); y0 += r.integers(10, 40)
            pts.append((x0, y0))
        marks.append(("l", pts, (118, 104, 90, 60)))

    def _d(d):
        for kind, geo, col in marks:
            if kind == "e":
                d.ellipse(geo, fill=col)
            else:
                d.line(geo, fill=col, width=1)
    c = overlay(c, _d)
    for _ in range(3):                              # newsprint sheets laid on the roof
        px, py = r.integers(0, w - 260), r.integers(90, h - 180)
        c = box(c, px, py, r.integers(120, 240), r.integers(70, 140), (236, 228, 210), seed + 30 + _)
    return c


save_rgba(rooftop(), "roof.png")


# ------------------------------------------------------------------ the lane below
def lane(seed=77):
    w, h = W, H
    c = blank(w, h)
    sky = grad_stops(h, w, [(0, (84, 90, 102)), (1, (122, 126, 132))], seed=seed)
    tmp = blank(w, h); tmp[..., :3] = sky; tmp[..., 3] = 255
    c = put(c, Image.fromarray(tmp.astype(np.uint8), "RGBA"), 0, 0)
    y0 = int(h * 0.30)
    x = -40; i = 0
    while x < w:
        bw = int(rng.integers(180, 300)); bh = int(rng.integers(180, 380))
        col = (146, 132, 116) if i % 2 else (132, 120, 108)
        c = box(c, x, y0 + 90 - bh, bw, bh + 200, col, seed + i * 3, 1.8)
        c = box(c, x - 8, y0 + 74 - bh, bw + 16, 18, (110, 98, 88), seed + i * 3 + 1, 1.2)
        dw, dh = int(bw * 0.22), int(bh * 0.5)
        c = box(c, x + bw * 0.5 - dw / 2, y0 + 90 - dh, dw, dh, (62, 78, 96), seed + i * 3 + 2, 1.2)
        x += bw - int(rng.integers(10, 50)); i += 1
    m = torn_band((h, w), y0 + 92, amp=12, seed=seed + 40)
    mud = composite((h, w), m, (118, 104, 88), seed=seed + 41, wobble=0.09, rim_w=1.8, dark_edge=0.07)
    c = put(c, mud, 0, 0)
    r = np.random.default_rng(seed + 44)
    sheen = [("e", [x0, yb, x0 + r.integers(120, 460), yb + r.integers(10, 40)],
              (152, 146, 140, int(r.integers(10, 28))))
             for x0, yb in zip(r.integers(0, w, 46), r.integers(int(h * 0.5), h, 46))]
    px, py = int(w * 0.5), int(h * 0.80)
    pud = [("e", [px - sx, py - sy, px + sx, py + sy], col + (255,)) for sx, sy, col in
           [(440, 118, (88, 96, 108)), (410, 100, (108, 120, 134)),
            (340, 78, (128, 142, 156)), (250, 52, (146, 160, 172))]]

    def _d(d):
        for kind, geo, col in sheen + pud:
            d.ellipse(geo, fill=col)
    c = overlay(c, _d)
    return np.asarray(Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGBA")
                      .filter(ImageFilter.GaussianBlur(0.4)), np.float32)


save_rgba(lane(), "lane.png")


# ------------------------------------------------------------------ indoor floor
def floor(seed=5):
    w, h = W, H
    c = blank(w, h)
    m = np.ones((h, w), np.float32)
    c = put(c, composite((h, w), m, (124, 88, 58), seed=seed, wobble=0.10, rim=False, dark_edge=0.0), 0, 0)
    r = np.random.default_rng(seed + 2)
    seams = []
    x = 0
    while x < w:
        seams.append([(x, 0), (x, h)]); seams.append([(x + 5, 0), (x + 5, h)])
        x += int(r.integers(150, 240))
    ends = [[(0, y + int(r.integers(0, 180))), (w, y + int(r.integers(0, 180)))]
            for y in range(0, h, 240)]
    grains = [[(x0, y0), (x0 + r.integers(20, 110), y0 + r.integers(-4, 4))]
              for x0, y0 in zip(r.integers(0, w, 320), r.integers(0, h, 320))]

    def _d(d):
        for i, ln in enumerate(seams):
            d.line(ln, fill=((74, 50, 34, 120) if i % 2 == 0 else (158, 116, 80, 55)), width=2 if i % 2 else 3)
        for ln in ends:
            d.line(ln, fill=(74, 50, 34, 22), width=2)
        for ln in grains:
            d.line(ln, fill=(96, 68, 46, 40), width=1)
    c = overlay(c, _d)
    return c


save_rgba(floor(), "floor.png")


# ------------------------------------------------------------------ aerial village (night)
def aerial(seed=9):
    w, h = W, H
    c = blank(w, h)
    sky = grad_stops(h, w, [(0, (14, 18, 44)), (1, (38, 46, 90))], seed=seed)
    tmp = blank(w, h); tmp[..., :3] = sky; tmp[..., 3] = 255
    c = put(c, Image.fromarray(tmp.astype(np.uint8), "RGBA"), 0, 0)
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    for px, py, qx, qy, wd in [(0, 770, 1920, 1000, 74), (-40, 480, 1980, 630, 56),
                               (300, 0, 110, 1080, 48), (1500, 0, 1720, 1080, 54)]:
        d.line([(px, py), (qx, qy)], fill=(24, 24, 36, 230), width=wd)
    r = np.random.default_rng(seed + 3)
    glows = []
    for row in range(4):
        yb = 300 + row * 190
        x = -60 + int(r.integers(0, 120))
        while x < w:
            rw = int(r.integers(170, 320)); rh = int(r.integers(120, 200))
            skew = int(r.integers(-16, 16))
            col = [(126, 78, 62), (140, 88, 68), (112, 70, 56), (150, 96, 74)][int(r.integers(0, 4))]
            d.polygon([(x, yb), (x + rw, yb + skew), (x + rw - 8, yb + rh + skew), (x - 8, yb + rh)],
                      fill=col + (255,))
            d.polygon([(x, yb), (x + rw, yb + skew), (x + rw - 4, yb + 14 + skew), (x + 4, yb + 14)],
                      fill=(min(255, col[0] + 34), min(255, col[1] + 30), min(255, col[2] + 26), 255))
            d.line([(x, yb), (x + rw, yb + skew)], fill=(86, 54, 42, 255), width=5)
            if r.random() < 0.45:
                lx, ly = x + rw * 0.5, yb + rh * 0.55
                glows.append([lx, ly])
                d.ellipse([lx - 12, ly - 9, lx + 12, ly + 9], fill=(250, 190, 110, 255))
            x += rw + int(r.integers(10, 60))
    puddles = []
    for _ in range(16):
        px, py = int(r.integers(120, w - 120)), int(r.integers(int(h * 0.55), h - 60))
        pw = int(r.integers(70, 190)); ph = int(pw * r.uniform(0.22, 0.4))
        d.ellipse([px - pw, py - ph, px + pw, py + ph], fill=(34, 40, 68, 255))
        d.ellipse([px - pw + 8, py - ph + 4, px + pw - 8, py + ph - 4], fill=(66, 80, 118, 255))
        puddles.append([px, py, pw, ph])
    out = np.asarray(im, np.float32)

    def _d(d):
        for lx, ly in glows:
            d.ellipse([lx - 34, ly - 22, lx + 34, ly + 22], fill=(242, 158, 76, 46))
    out = overlay(out, _d)
    out[..., :3] *= np.array([0.74, 0.78, 0.94], np.float32)
    return out, puddles


a, pud = aerial()
save_rgba(a, "village_aerial.png")
json.dump(pud, open(os.path.join(OUT, "puddles.json"), "w"))
print("puddles", len(pud))
