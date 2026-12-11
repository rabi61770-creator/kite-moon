"""Paper cutout asset library: real-feeling paper, torn edges, fibre rims, shadows.

Everything is drawn at 2x the on-screen size when asked, so nothing is soft.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

rng = np.random.default_rng(7)


def _smooth(a, r):
    """Box blur via PIL on a float array."""
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    im = im.filter(ImageFilter.GaussianBlur(r))
    return np.asarray(im, dtype=np.float32)


def value_noise(h, w, cell, seed=0):
    r = np.random.default_rng(seed)
    gh, gw = max(2, h // cell + 2), max(2, w // cell + 2)
    g = r.random((gh, gw)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32) / 255.0


def fbm(h, w, seed=0, octaves=4, cell=256):
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for i in range(octaves):
        out += amp * value_noise(h, w, max(2, cell >> i), seed + i * 13)
        tot += amp
        amp *= 0.5
    return out / tot


def grain(h, w, amount=0.055, seed=1):
    r = np.random.default_rng(seed)
    return r.normal(0, amount, (h, w)).astype(np.float32)


def paper_rgb(h, w, rgb, seed=0, wobble=0.055, grain_amt=0.05, fibre=0.0):
    """A sheet of coloured paper: soft mottling, paper grain, optional fibres."""
    base = np.zeros((h, w, 3), np.float32)
    base[..., 0], base[..., 1], base[..., 2] = rgb
    m = (fbm(h, w, seed, 4, 300) - 0.5) * 2.0  # -1..1
    m2 = (fbm(h, w, seed + 91, 2, 40) - 0.5) * 2.0
    f = (m * 0.75 + m2 * 0.25)[..., None]
    out = base * (1.0 + f * wobble)
    out += grain(h, w, grain_amt, seed + 5)[..., None] * 255.0
    if fibre > 0:
        fi = np.zeros((h, w), np.float32)
        d = ImageDraw.Draw(Image.fromarray((fi * 255).astype(np.uint8)))
        tmp = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(tmp)
        r = np.random.default_rng(seed + 33)
        for _ in range(int(fibre * h * w / 9000) + 40):
            x, y = r.integers(0, w), r.integers(0, h)
            ln = r.integers(6, 42)
            ang = r.normal(0, 0.5)
            d.line([(x, y), (x + ln * np.cos(ang), y + ln * np.sin(ang))],
                   fill=int(r.integers(30, 90)), width=1)
        fi = np.asarray(tmp.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255.0
        out += (fi[..., None] * 40.0)
    return np.clip(out, 0, 255)


def grad_rgb(h, w, top, bot, seed=0, curve=1.0, grain_amt=0.045, wobble=0.04):
    t = (np.linspace(0, 1, h) ** curve)[:, None, None]
    top = np.array(top, np.float32)[None, None, :]
    bot = np.array(bot, np.float32)[None, None, :]
    base = np.repeat(top * (1 - t) + bot * t, w, axis=1)
    m = ((fbm(h, w, seed, 4, 320) - 0.5) * 2.0)[..., None]
    out = base * (1.0 + m * wobble) + grain(h, w, grain_amt, seed + 3)[..., None] * 255
    return np.clip(out, 0, 255)


def poly_mask(size, pts, rough=3.0, seed=0, per=7):
    """A hand-cut / torn polygon mask (size = (h, w))."""
    h, w = size
    r = np.random.default_rng(seed)
    pts = np.asarray(pts, np.float32)
    dense = []
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n = max(2, int(np.hypot(*(b - a)) / per))
        for k in range(n):
            t = k / n
            p = a * (1 - t) + b * t
            off = r.normal(0, rough)
            dense.append((p[0] + off, p[1] + off * 0.8))
    im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(im).polygon(dense, fill=255)
    if rough > 6:
        im = im.filter(ImageFilter.GaussianBlur(rough * 0.12))
        im = im.point(lambda v: 255 if v > 118 else 0)
    return np.asarray(im, np.float32) / 255.0


def torn_band(size, y_top, amp=14, rough=2.4, seed=0, freq=90):
    """Mask (h,w): everything below a torn horizontal edge."""
    h, w = size
    xs = np.arange(w, dtype=np.float32)
    n = fbm(1, w, seed, 4, 60)[0]
    n2 = fbm(1, w, seed + 7, 3, 9)[0]
    edge = (y_top + (n - 0.5) * amp * 2 + (n2 - 0.5) * amp * 0.9).ravel()[:w]
    yy = np.arange(h, dtype=np.float32)[:, None]
    m = (yy >= edge[None, :]).astype(np.float32)
    m = _smooth(m * 255, max(0.6, rough * 0.5)) / 255.0
    return m


def torn_band_top(size, y_bot, amp=14, rough=2.4, seed=0):
    h, w = size
    xs = np.arange(w, dtype=np.float32)
    n = fbm(1, w, seed, 4, 60)[0]
    n2 = fbm(1, w, seed + 7, 3, 9)[0]
    edge = (y_bot + (n - 0.5) * amp * 2 + (n2 - 0.5) * amp * 0.9).ravel()[:w]
    yy = np.arange(h, dtype=np.float32)[:, None]
    return _smooth(((yy <= edge[None, :]).astype(np.float32)) * 255, max(0.6, rough * 0.5)) / 255.0


def composite(size, mask, rgb, seed=0, wobble=0.06, rim=True, rim_col=(246, 241, 229),
              rim_w=1.6, shadow=None, dark_edge=0.10):
    """Turn a mask into a textured paper cutout RGBA image (size = (h, w))."""
    h, w = size
    tex = paper_rgb(h, w, rgb, seed, wobble=wobble, fibre=0.7)
    a = mask
    if rim:
        im = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))
        inner = np.asarray(im, np.float32) / 255.0
        ring = np.clip(a - inner, 0, 1)
        ring = _smooth(ring * 255, rim_w) / 255.0
        tex = tex * (1 - ring[..., None]) + np.array(rim_col, np.float32) * ring[..., None]
    if dark_edge > 0:
        im = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(7))
        inner2 = np.asarray(im, np.float32) / 255.0
        band = np.clip(_smooth(a * 255, 5) / 255.0 - inner2, 0, 1) * dark_edge
        tex = tex * (1 - band[..., None])
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = tex
    out[..., 3] = a * 255
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
    if shadow:
        dx, dy, blur, op = shadow
        alp = img.split()[3].point(lambda v: int(v * op))
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sh.paste(Image.new("RGBA", (w, h), (30, 20, 14, 255)), (0, 0), alp)
        sh = sh.filter(ImageFilter.GaussianBlur(blur))
        base = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        base.alpha_composite(sh, (dx, dy))
        base.alpha_composite(img)
        return base
    return img


def save(img, path):
    img.save(path, optimize=True)
    return path


def hstack_layers(items):
    """items: list of (mask, rgb, seed, kwargs)."""
    return items


def grad_stops(h, w, stops, seed=0, grain_amt=0.026, wobble=0.035):
    """stops: [(pos0..1, (r,g,b)), ...] sorted."""
    t = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, w, 3), np.float32)
    pos = [s[0] for s in stops]
    cols = [np.array(s[1], np.float32) for s in stops]
    for y in range(h):
        p = t[y, 0]
        i = min(len(pos) - 2, max(0, np.searchsorted(pos, p) - 1))
        span = max(1e-6, pos[i + 1] - pos[i])
        k = float(np.clip((p - pos[i]) / span, 0, 1))
        out[y, :, :] = cols[i] * (1 - k) + cols[i + 1] * k
    m = ((fbm(h, w, seed, 4, 320) - 0.5) * 2.0)[..., None]
    out = out * (1.0 + m * wobble) + grain(h, w, grain_amt, seed + 3)[..., None] * 255
    return np.clip(out, 0, 255)
