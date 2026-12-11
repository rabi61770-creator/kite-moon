import numpy as np, os, sys, math
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from paperlib import *
from paperlib import _smooth

TX = "/root/.buddy/work/chats/create-an-animation-on-the-given-d24797/kite/assets/tx"
os.makedirs(TX, exist_ok=True)


def save(img, name):
    if isinstance(img, np.ndarray):
        img = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA")
    img.save(os.path.join(TX, name), optimize=True)
    print("wrote", name, img.size)


def blank(w, h):
    return np.zeros((h, w, 4), np.float32)


def put(canvas, img, x=0, y=0):
    ch, cw = canvas.shape[:2]
    a = np.asarray(img, np.float32)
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


# ------------------------------------------------------------------ grain tile
def grain_tile(n=512, seed=5):
    r = np.random.default_rng(seed)
    g = r.normal(0, 1, (n, n)).astype(np.float32)
    g = _smooth(g * 40 + 128, 0.6)
    g2 = r.normal(0, 1, (n, n)).astype(np.float32)
    out = np.dstack([g, g, g, np.full((n, n), 255, np.float32)])
    return out


save(grain_tile(), "grain.png")


# ------------------------------------------------------------------ kraft / newsprint / foil / tissue
def kraft(n=600, seed=6, rgb=(198, 160, 118)):
    a = paper_rgb(n, n, rgb, seed, wobble=0.09, fibre=1.6, grain_amt=0.05)
    return np.dstack([a, np.full((n, n), 255, np.float32)])


save(kraft(600), "kraft.png")


def newsprint(w=760, h=560, seed=8):
    a = paper_rgb(h, w, (232, 222, 200), seed, wobble=0.05, fibre=1.0)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(seed + 1)
    # masthead
    d.rectangle([24, 18, w - 24, 18], fill=(60, 55, 50, 255))
    d.rectangle([24, 26, w * 0.45, 40], fill=(55, 50, 46, 255))
    d.rectangle([24, 48, w - 40, 50], fill=(90, 84, 76, 255))
    # columns of type
    cols = 4
    cw = (w - 70) // cols
    y0 = 66
    for c in range(cols):
        x = 26 + c * cw
        y = y0
        while y < h - 30:
            ln = cw - r.integers(6, 26)
            hgt = int(r.integers(4, 7))
            d.rectangle([x, y, x + ln, y + hgt], fill=(72, 66, 60, 255))
            y += hgt + int(r.integers(5, 9))
            if r.random() < 0.045:
                d.rectangle([x, y, x + cw - 12, y + int(r.integers(40, 90))],
                            fill=(150, 140, 128, 255))
                d.rectangle([x, y, x + cw - 12, y + int(r.integers(40, 90))],
                            outline=(90, 82, 74, 255), width=2)
                y += 96
    arr = np.asarray(im, np.float32)
    arr[..., 3] = 255
    return arr


save(newsprint(), "newsprint.png")


def foil(w=760, h=760, seed=9):
    base = np.zeros((h, w, 3), np.float32)
    base[:] = (216, 220, 227)
    # crinkle: many folded ridges
    r = np.random.default_rng(seed)
    shade = np.zeros((h, w), np.float32)
    for i in range(26):
        ang = r.uniform(0, np.pi)
        fx, fy = np.cos(ang) * r.uniform(0.004, 0.03), np.sin(ang) * r.uniform(0.004, 0.03)
        ph = r.uniform(0, 6.28)
        yy, xx = np.mgrid[0:h, 0:w]
        shade += np.sin(xx * fx + yy * fy + ph) * r.uniform(0.2, 0.6)
    shade += (fbm(h, w, seed + 3, 5, 90) - 0.5) * 2.4
    shade = shade / (np.abs(shade).max() + 1e-6)
    lum = 1.0 + shade * 0.30
    out = base * lum[..., None]
    # specular
    spec = np.clip(shade - 0.55, 0, 1) ** 2 * 150
    out += spec[..., None]
    out = np.clip(out, 0, 255)
    return np.dstack([out, np.full((h, w), 255, np.float32)])


save(foil(), "foil.png")


def tissue(w=700, h=760, rgb=(214, 38, 61), seed=11):
    a = paper_rgb(h, w, rgb, seed, wobble=0.08, fibre=1.2)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(seed + 2)
    for _ in range(90):                       # crepe stretch lines
        x = r.integers(0, w); y0 = r.integers(0, h)
        ln = r.integers(60, 260)
        d.line([(x, y0), (x + r.integers(-8, 8), y0 + ln)],
               fill=(255, 255, 255, int(r.integers(8, 26))), width=1)
    arr = np.asarray(im, np.float32)
    arr[..., 3] = 255
    return arr


save(tissue(), "tissue_red.png")


def corrugated(n=512, seed=12):
    a = paper_rgb(n, n, (170, 132, 96), seed, wobble=0.07, fibre=0.8)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(im)
    for x in range(0, n, 16):
        d.rectangle([x, 0, x + 6, n], fill=(196, 160, 122, 255))
        d.line([(x + 8, 0), (x + 8, n)], fill=(112, 84, 60, 200), width=2)
        d.line([(x + 12, 0), (x + 12, n)], fill=(232, 204, 172, 120), width=1)
    arr = np.asarray(im, np.float32)
    arr[..., 3] = 255
    return arr


save(corrugated(), "corrugated.png")


# ------------------------------------------------------------------ moon
def moon(d=520, seed=13):
    w = h = d
    yy, xx = np.mgrid[0:h, 0:w]
    cx = cy = d / 2
    rad = d * 0.40
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    disc = np.clip((rad - dist) / 2.0 + 0.5, 0, 1)
    fl = foil(w, h, seed)
    out = fl.copy()
    # craters
    r = np.random.default_rng(seed + 5)
    craters = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dc = ImageDraw.Draw(craters)
    for _ in range(9):
        a0 = r.uniform(0, 6.28); rr = r.uniform(0, rad * 0.78)
        cx2, cy2 = cx + np.cos(a0) * rr, cy + np.sin(a0) * rr
        s = r.uniform(9, 34)
        dc.ellipse([cx2 - s, cy2 - s * 0.85, cx2 + s, cy2 + s * 0.85], fill=(150, 156, 168, 120))
        dc.ellipse([cx2 - s * 0.8, cy2 - s * 0.7, cx2 + s * 0.8, cy2 + s * 0.6], fill=(188, 194, 206, 110))
    base = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
    base = Image.alpha_composite(base, craters)
    arr = np.asarray(base, np.float32)
    # soft rim light + falloff
    rim = np.clip(1 - np.abs(dist - rad) / 3.0, 0, 1)
    arr[..., :3] = np.clip(arr[..., :3] + rim[..., None] * 60, 0, 255)
    arr[..., 3] = _smooth(disc * 255, 1.0)
    return arr


save(moon(), "moon.png")

# a wink crater, swapped in for 2 frames
wc = blank(120, 120)
yy, xx = np.mgrid[0:120, 0:120]
m = (((xx - 60) / 34) ** 2 + ((yy - 60) / 26) ** 2 < 1).astype(np.float32)
m = _smooth(m * 255, 2.0) / 255
a = paper_rgb(120, 120, (156, 162, 176), 14)
a = a * (0.75 + 0.5 * fbm(120, 120, 15, 3, 20)[..., None])
wc[..., :3] = np.clip(a, 0, 255)
wc[..., 3] = m * 235
save(wc, "moon_wink.png")

# ------------------------------------------------------------------ star / sparkle
def star(d=128, seed=16):
    a = blank(d, d)
    yy, xx = np.mgrid[0:d, 0:d]
    cx = cy = d / 2
    dx, dy = np.abs(xx - cx) / (d * 0.46), np.abs(yy - cy) / (d * 0.46)
    spike = np.exp(-(dx ** 1.4 + dy ** 4.2) * 9) + np.exp(-(dx ** 4.2 + dy ** 1.4) * 9)
    glow = np.exp(-((dx ** 2 + dy ** 2)) * 5.0) * 0.55
    m = np.clip(spike + glow, 0, 1)
    tex = paper_rgb(d, d, (252, 246, 226), seed)
    a[..., :3] = np.clip(tex * (0.75 + 0.6 * m[..., None]), 0, 255)
    a[..., 3] = np.clip(_smooth(m * 255, 1.2), 0, 255)
    return a


save(star(), "star.png")
save(star(256, 17), "star_big.png")


# ------------------------------------------------------------------ marigold garland
def garland(w=1300, h=260, seed=18, n=26):
    a = blank(w, h)
    r = np.random.default_rng(seed)
    sag = h * 0.30
    pts = []
    for i in range(n + 1):
        t = i / n
        x = 40 + t * (w - 80)
        y = 40 + math.sin(t * math.pi) * sag
        pts.append((x, y))
    # thread
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    d.line(pts, fill=(238, 230, 210, 235), width=3)
    # flowers
    for i in range(n):
        x, y = pts[i]
        s = r.uniform(20, 27)
        petals = Image.new("RGBA", (int(s * 3), int(s * 3)), (0, 0, 0, 0))
        dp = ImageDraw.Draw(petals)
        for k in range(7):
            ang = k / 7 * 6.283 + r.normal(0, 0.2)
            px = s * 1.5 + np.cos(ang) * s * 0.52
            py = s * 1.5 + np.sin(ang) * s * 0.52
            col = [(240, 140, 40), (246, 168, 52), (226, 108, 34), (252, 196, 74)][k % 4]
            dp.ellipse([px - s * 0.42, py - s * 0.38, px + s * 0.42, py + s * 0.38], fill=col + (255,))
        dp.ellipse([s * 1.5 - s * 0.3, s * 1.5 - s * 0.3, s * 1.5 + s * 0.3, s * 1.5 + s * 0.3],
                   fill=(196, 74, 28, 255))
        petals = petals.filter(ImageFilter.GaussianBlur(0.5))
        im.alpha_composite(petals, (int(x - s * 1.5), int(y - s * 1.5)))
    return np.asarray(im, np.float32)


save(garland(), "garland.png")
save(garland(1000, 220, 19, 18), "garland_short.png")


# ------------------------------------------------------------------ the child's crayon drawing
def crayon(w=560, h=440, seed=20):
    a = paper_rgb(h, w, (246, 240, 226), seed, wobble=0.04)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(seed + 1)

    def stroke(pts, col, wd=6, jit=2.0):
        col = tuple(col[:3])
        pp = []
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 9))
            for k in range(n):
                t = k / n
                pp.append((x0 + (x1 - x0) * t + r.normal(0, jit),
                           y0 + (y1 - y0) * t + r.normal(0, jit)))
        for i in range(len(pp) - 1):
            d.line([pp[i], pp[i + 1]], fill=col + (255,), width=int(wd * r.uniform(0.7, 1.2)))
    # sun, top right
    cx, cy, rr = w * 0.80, h * 0.20, 40
    for k in range(40):
        a0 = k / 40 * 6.283
        d.line([(cx + np.cos(a0) * rr, cy + np.sin(a0) * rr),
                (cx + np.cos(a0) * (rr + 34), cy + np.sin(a0) * (rr + 34))],
               fill=(236, 176, 30, 255), width=6)
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(236, 176, 30, 255), width=7)
    # house
    stroke([(120, 300), (300, 300)], (60, 90, 160, 255), 7)
    stroke([(120, 170), (120, 300)], (60, 90, 160, 255), 7)
    stroke([(300, 170), (300, 300)], (60, 90, 160), 7)
    stroke([(112, 176), (210, 110), (308, 176)], (190, 60, 50), 7)
    stroke([(178, 300), (178, 232), (242, 232), (242, 300)], (170, 70, 44), 5)
    # two stick figures
    for (fx, fy, col) in [(390, 300, (40, 120, 80)), (470, 300, (150, 70, 150))]:
        d.ellipse([fx - 16, fy - 96, fx + 16, fy - 64], outline=col + (255,), width=5)
        stroke([(fx, fy - 64), (fx, fy - 12)], col, 5)
        stroke([(fx - 26, fy - 44), (fx + 26, fy - 44)], col, 5)
        stroke([(fx, fy - 12), (fx - 20, fy + 26)], col, 5)
        stroke([(fx, fy - 12), (fx + 20, fy + 26)], col, 5)
    # a wobbly green ground line
    stroke([(40, 320), (520, 316)], (70, 130, 70), 5, 3.0)
    arr = np.asarray(im, np.float32)
    arr[..., 3] = 255
    return arr


save(crayon(), "crayon.png")


# ------------------------------------------------------------------ props
def spool(w=170, h=230, seed=22):
    a = blank(w, h)
    # body
    m = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    m = (((xx - w / 2) / (w * 0.30)) ** 2 + ((yy - h / 2) / (h * 0.34)) ** 2 < 1).astype(np.float32)
    body = paper_rgb(h, w, (226, 214, 190), seed)
    band = (np.sin((yy - h / 2) / 6.0) > 0).astype(np.float32)
    body = body * (1 - band[..., None] * 0.0)
    # wound thread stripes
    stripe = (np.sin((yy) * 0.9) > 0.2).astype(np.float32)
    col = np.array([210, 40, 60], np.float32)
    body = body * (1 - stripe[..., None] * 0.55) + col * (stripe[..., None] * 0.55)
    a[..., :3] = body
    a[..., 3] = _smooth(m * 255, 1.2)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    # wooden flanges
    for cy in (h * 0.14, h * 0.86):
        d.ellipse([w * 0.06, cy - h * 0.10, w * 0.94, cy + h * 0.10], fill=(196, 158, 112, 255),
                  outline=(150, 112, 78, 255), width=4)
        d.ellipse([w * 0.30, cy - h * 0.05, w * 0.70, cy + h * 0.05], fill=(226, 196, 156, 255))
    return np.asarray(im, np.float32)


save(spool(), "spool.png")


def pot(w=300, h=300, seed=23):
    a = blank(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    # matka silhouette
    body = (((xx - w * 0.5) / (w * 0.40)) ** 2 + ((yy - h * 0.58) / (h * 0.34)) ** 2 < 1)
    neck = ((np.abs(xx - w * 0.5) < w * 0.16) & (yy > h * 0.16) & (yy < h * 0.40))
    lip = (((xx - w * 0.5) / (w * 0.21)) ** 2 + ((yy - h * 0.18) / (h * 0.055)) ** 2 < 1)
    m = (body | neck | lip).astype(np.float32)
    m = _smooth(m * 255, 1.4) / 255
    tex = paper_rgb(h, w, (176, 96, 62), seed, wobble=0.10, fibre=1.2)
    shade = 1.0 + 0.22 * np.clip((xx - w * 0.5) / (w * 0.5), -1, 1)
    a[..., :3] = np.clip(tex * shade[..., None], 0, 255)
    a[..., 3] = m * 255
    # painted band
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    d.arc([w * 0.12, h * 0.34, w * 0.88, h * 0.92], 20, 160, fill=(240, 214, 170, 230), width=9)
    return np.asarray(im, np.float32)


save(pot(), "pot.png")


def lantern(w=240, h=300, seed=24):
    a = blank(w, h)
    a[..., :3] = paper_rgb(h, w, (250, 196, 118), seed, wobble=0.08)
    m = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    m = (((np.abs(xx - w / 2) < w * 0.36) & (yy > h * 0.10) & (yy < h * 0.88))).astype(np.float32)
    # belly curve
    m *= (((xx - w / 2) / (w * 0.36)) ** 2 * 0.35 + 1 > 0.9).astype(np.float32)
    m = _smooth(m * 255, 2.0) / 255
    a[..., 3] = m * 255
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    for y in (h * 0.10, h * 0.88):
        d.rectangle([w * 0.12, y - 10, w * 0.88, y + 10], fill=(120, 84, 52, 255))
    d.line([(w * 0.5, 0), (w * 0.5, h * 0.10)], fill=(110, 90, 70, 255), width=4)
    for i in range(1, 6):
        d.line([(w * 0.14, h * 0.10 + i * h * 0.13), (w * 0.86, h * 0.10 + i * h * 0.13)],
               fill=(214, 158, 92, 160), width=2)
    return np.asarray(im, np.float32)


save(lantern(), "lantern.png")


# ------------------------------------------------------------------ patches
def patch(src, w, h, seed, torn=9.0):
    """Cut a torn piece out of a texture image."""
    im = Image.fromarray(np.clip(src, 0, 255).astype(np.uint8), "RGBA").resize((w, h), Image.LANCZOS)
    arr = np.asarray(im, np.float32)
    m = poly_mask((h, w), [(0, 0), (w, 0), (w, h), (0, h)], rough=torn, seed=seed, per=9)
    arr[..., 3] = m * 255
    return arr


news = newsprint()
save(patch(news, 300, 210, 31), "patch_news.png")
save(patch(crayon(), 320, 250, 32), "patch_drawing.png")

# blue cloth patch
cl = np.dstack([paper_rgb(240, 300, (58, 86, 132), 33, wobble=0.09), np.full((240, 300), 255, np.float32)])
save(patch(cl, 300, 240, 34), "patch_blue.png")

# yellow kurta patch (with block print dots)
k = np.dstack([paper_rgb(240, 300, (227, 167, 47), 35, wobble=0.07), np.full((240, 300), 255, np.float32)])
im = Image.fromarray(np.clip(k, 0, 255).astype(np.uint8), "RGBA")
d = ImageDraw.Draw(im)
for yy in range(30, 240, 46):
    for xx in range(30, 300, 46):
        d.ellipse([xx, yy, xx + 9, yy + 9], fill=(198, 93, 59, 255))
k = np.asarray(im, np.float32)
save(patch(k, 300, 240, 36), "patch_kurta.png")


# tape cross
def tape_cross(w=220, h=220, seed=37):
    a = blank(w, h)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    col = (176, 138, 92, 232)
    d.line([(24, 26), (w - 26, h - 22)], fill=col, width=34)
    d.line([(w - 26, 26), (24, h - 22)], fill=col, width=34)
    im = im.filter(ImageFilter.GaussianBlur(0.4))
    arr = np.asarray(im, np.float32)
    # tape sheen
    arr[..., :3] = np.clip(arr[..., :3] + (fbm(h, w, seed, 3, 40)[..., None] - 0.4) * 40, 0, 255)
    return arr


save(tape_cross(), "tape_cross.png")


# small puddle moon reflection
def puddle_moon(w=420, h=150, seed=40):
    a = blank(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    m = (((xx - w / 2) / (w * 0.46)) ** 2 + ((yy - h / 2) / (h * 0.34)) ** 2 < 1).astype(np.float32)
    m = _smooth(m * 255, 3.0) / 255
    fl = foil(w, h, seed)
    # bright moon core inside the puddle
    core = np.exp(-(((xx - w / 2) / (w * 0.16)) ** 2 + ((yy - h / 2) / (h * 0.30)) ** 2)) * 0.9
    a[..., :3] = np.clip(fl[..., :3] * (0.55 + core[..., None] * 1.2), 0, 255)
    a[..., 3] = m * 255
    return a


save(puddle_moon(), "puddle_moon.png")

# marigold single flower + loose petals for the foreground whip
def marigold_single(d=90, seed=41):
    im = Image.new("RGBA", (d, d), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    r = np.random.default_rng(seed)
    for k in range(9):
        ang = k / 9 * 6.283
        px, py = d / 2 + np.cos(ang) * d * 0.22, d / 2 + np.sin(ang) * d * 0.22
        col = [(240, 140, 40), (246, 168, 52), (226, 108, 34)][k % 3]
        dr.ellipse([px - d * 0.17, py - d * 0.16, px + d * 0.17, py + d * 0.16], fill=col + (255,))
    dr.ellipse([d * 0.36, d * 0.36, d * 0.64, d * 0.64], fill=(198, 76, 28, 255))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(0.4)), np.float32)


save(marigold_single(), "marigold.png")
