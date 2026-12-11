"""Patched + torn variants of Laal, composited from baked paper assets."""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
from spritekit import canvas, finish, save
from gen_actors import laal_body, OUT, wet_spots

TX = "/root/.buddy/work/chats/create-an-animation-on-the-given-d24797/kite/assets/tx"


def rot(img, ang, scale=1.0):
    if scale != 1.0:
        img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    return img.rotate(ang, expand=True, resample=Image.BICUBIC)


def patched():
    body = Image.fromarray(np.clip(laal_body(),0,255).astype(np.uint8)).convert("RGBA")
    w, h = body.size
    layers = [
        (os.path.join(TX, "patch_news.png"), 120, 200, 0.55, -13),
        (os.path.join(TX, "patch_drawing.png"), 300, 150, 0.52, 9),
        (os.path.join(TX, "patch_blue.png"), 150, 400, 0.5, 5),
        (os.path.join(TX, "patch_kurta.png"), 300, 390, 0.46, -7),
        (os.path.join(TX, "patch_news.png"), 250, 470, 0.4, 16),
    ]
    for path, cx, cy, sc, ang in layers:
        p = rot(Image.open(path).convert("RGBA"), ang, sc)
        body.alpha_composite(p, (int(cx - p.width / 2), int(cy - p.height / 2)))
    # tape crosses over the seams
    tape = Image.open(os.path.join(TX, "tape_cross.png")).convert("RGBA")
    for cx, cy, sc, ang in [(130, 245, 0.75, 24), (285, 210, 0.62, -18), (300, 430, 0.7, 40), (196, 470, 0.6, -8)]:
        t = rot(tape, ang, sc)
        body.alpha_composite(t, (int(cx - t.width / 2), int(cy - t.height / 2)))
    # the yellow kurta scrap is brighter paper: lift it a touch
    arr = np.asarray(body, np.float32)
    # moonlight glow through the patches
    yy, xx = np.mgrid[0:h, 0:w]
    g = np.exp(-(((xx - 235) / 165) ** 2 + ((yy - 280) / 210) ** 2)) * 0.16
    arr[..., :3] *= (1 + g[..., None])
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return finish(out, 160, rim=(252, 242, 236), rim_amt=0.45, rim_w=3, dark=0.13,
                  mottle=0.08, grain_amt=0.05, ss=1)


def torn():
    body = Image.fromarray(np.clip(laal_body(),0,255).astype(np.uint8)).convert("RGBA")
    w, h = body.size
    # bite a corner out of the top-right and a tear along the left edge
    mask = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(mask)
    r = np.random.default_rng(170)
    pts = [(470, 40), (382, 58)]
    x, y = 382, 58
    for i in range(7):
        x += r.uniform(6, 26); y += r.uniform(4, 22)
        pts.append((x, y))
    pts += [(470, 210)]
    d.polygon(pts, fill=0)
    d.polygon([(0, 330), (46, 352), (30, 392), (0, 402)], fill=0)
    a = np.array(body)
    m = np.asarray(mask, np.float32)[..., None] / 255.0
    a[..., 3] = (a[..., 3].astype(np.float32) * m[..., 0]).astype(np.uint8)
    out = Image.fromarray(a)
    wet = Image.fromarray(np.clip(wet_spots(470, 590, seed=171),0,255).astype(np.uint8)).convert("RGBA")
    out.alpha_composite(wet)
    # heavy creases from being crushed
    d2 = ImageDraw.Draw(out)
    for i in range(7):
        x0, y0 = r.uniform(80, 400), r.uniform(90, 500)
        d2.line([(x0, y0), (x0 + r.uniform(-90, 90), y0 + r.uniform(40, 130))],
                fill=(120, 26, 34, 120), width=int(r.uniform(2, 4)))
    return finish(out, 172, rim=(250, 236, 232), rim_amt=0.5, rim_w=3, dark=0.18,
                  mottle=0.10, grain_amt=0.05, ss=1)


if __name__ == "__main__":
    save(patched(), "laal_patched.png", OUT)
    save(torn(), "laal_torn.png", OUT)
    print("done")
