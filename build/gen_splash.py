"""Splash of torn blue tissue + white paper fibres for the puddle landing."""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from spritekit import canvas, finish, save
from paperlib import fbm

OUT = "/root/.buddy/work/chats/create-an-animation-on-the-given-d24797/kite/assets/props"
os.makedirs(OUT, exist_ok=True)


def splash(w=760, h=560, seed=501):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    r = np.random.default_rng(seed)
    cx, cy = w * 0.5, h * 0.82
    # crown of water: torn blue-grey paper tongues
    for i in range(26):
        a = -math.pi * (0.08 + 0.84 * (i / 25.0))
        rad = r.uniform(120, 330)
        tipx = cx + math.cos(a) * rad * 1.25
        tipy = cy + math.sin(a) * rad
        wdt = r.uniform(9, 26)
        nx, ny = -math.sin(a), math.cos(a)
        pts = [(cx + nx * wdt * 0.4, cy + ny * wdt * 0.4),
               (tipx + nx * wdt * 0.15, tipy + ny * wdt * 0.15),
               (cx - nx * wdt * 0.4, cy - ny * wdt * 0.4)]
        col = (86, 118, 164) if i % 3 else (150, 176, 204)
        d.polygon([P(p) for p in pts], fill=col + (int(r.uniform(190, 245)),))
    # droplets
    for i in range(34):
        a = -math.pi * (0.02 + 0.96 * r.random())
        rad = r.uniform(90, 430)
        x, y = cx + math.cos(a) * rad, cy + math.sin(a) * rad * 0.86
        rx, ry = r.uniform(4, 13), r.uniform(7, 22)
        d.ellipse([P((x - rx, y - ry)), P((x + rx, y + ry))],
                  fill=((150, 176, 204) if i % 2 else (244, 246, 248)) + (int(r.uniform(160, 240)),))
    # white paper fibre flecks along the crown
    for i in range(40):
        a = -math.pi * (0.03 + 0.94 * r.random())
        rad = r.uniform(60, 300)
        x, y = cx + math.cos(a) * rad, cy + math.sin(a) * rad
        d.line([P((x, y)), P((x + r.uniform(-18, 18), y - r.uniform(6, 24)))],
               fill=(250, 250, 246, int(r.uniform(120, 220))), width=int(r.uniform(1.5, 3) * s))
    return finish(im, seed, rim=(248, 250, 252), rim_amt=0.75, rim_w=3, dark=0.05,
                  mottle=0.05, grain_amt=0.03, alpha=0.96)


if __name__ == "__main__":
    save(splash(), "splash.png", OUT)
    print("done")
