"""Bake Laal (kite) + Meera (girl) paper rigs, storm pieces, ending box."""
import numpy as np, os, sys, math
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from paperlib import fbm, grain, paper_rgb, _smooth
from spritekit import canvas, bz, wavy_band, finish, save

OUT = "/root/.buddy/work/chats/create-an-animation-on-the-given-d24797/kite/assets/ch"
os.makedirs(OUT, exist_ok=True)

RED = (215, 38, 61)
RED_D = (168, 28, 48)
BAMBOO = (139, 94, 52)
BAMBOO_L = (176, 128, 78)
THREAD = (250, 248, 242)
KRAFT = (201, 162, 122)
KRAFT_D = (168, 130, 94)
SKIN = (214, 168, 126)
HAIR = (42, 34, 32)
YELLOW = (227, 167, 47)
YELLOW_D = (192, 138, 36)
GREEN = (94, 118, 68)
BLUE = (86, 118, 164)
TERRA = (198, 93, 59)
INK = (58, 40, 36)


def glow_field(w, h, cx, cy, rx, ry, amt):
    yy, xx = np.mgrid[0:h, 0:w]
    g = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))
    return g * amt


# ============================================================ LAAL the kite
def laal_body(w=470, h=590, seed=101):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    pts = (bz((232, 10), (372, 96), (452, 268), 22) + bz((452, 268), (372, 452), (232, 576), 22) +
           bz((232, 576), (100, 452), (18, 268), 22) + bz((18, 268), (100, 96), (232, 10), 22))
    d.polygon([P(p) for p in pts], fill=RED + (255,))
    # bamboo cross-spine
    d.polygon([P((226, 18)), P((238, 18)), P((238, 568)), P((226, 568))], fill=BAMBOO + (255,))
    d.polygon([P((228, 18)), P((232, 18)), P((232, 568)), P((228, 568))], fill=BAMBOO_L + (255,))
    d.polygon([P((22, 216)), P((450, 214)), P((450, 226)), P((22, 228))], fill=BAMBOO + (255,))
    d.polygon([P((22, 218)), P((450, 216)), P((450, 220)), P((22, 222))], fill=BAMBOO_L + (255,))
    # thread binding at the crossing
    for k in range(4):
        d.line([P((210 + k * 10, 196)), P((254, 244 - k * 10))], fill=THREAD + (255,), width=int(3 * s))
        d.line([P((254 - k * 10, 196)), P((210, 244 - k * 10))], fill=THREAD + (235,), width=int(2 * s))
    # corner pins
    for cx, cy in [(232, 16), (448, 268), (232, 570), (22, 268)]:
        r = 11
        d.ellipse([P((cx - r, cy - r)), P((cx + r, cy + r))], fill=(202, 164, 92, 255),
                  outline=(132, 98, 52, 255), width=int(3 * s))
        d.ellipse([P((cx - 3, cy - 3)), P((cx + 3, cy + 3))], fill=(110, 82, 46, 255))
    # threads to the corners, hint of a bridle
    d.line([P((232, 16)), P((232, 90))], fill=THREAD + (150,), width=int(2 * s))
    arr = finish(im, seed, rim=(252, 240, 236), rim_amt=0.55, rim_w=3, dark=0.16,
                 mottle=0.11, grain_amt=0.05, alpha=0.93,
                 glow=glow_field(w, h, 232, 250, 150, 170, 0.30))
    # tissue glow through the paper: brighter near the middle
    return arr


def tail_seg(w=190, h=220, bow=None, seed=110, knot=True):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    # thread arriving from above, sagging across
    th = bz((20, 16), (95, 74), (172, 22), 22)
    d.line([P(p) for p in th], fill=THREAD + (250,), width=int(4 * s), joint="curve")
    if bow:
        cx, cy = 95, 132
        # two loops of the bow
        d.polygon([P((cx - 4, cy - 4)), P((cx - 62, cy - 34)), P((cx - 66, cy + 26))], fill=bow + (255,))
        d.polygon([P((cx + 4, cy - 4)), P((cx + 62, cy - 34)), P((cx + 66, cy + 26))], fill=bow + (255,))
        d.polygon([P((cx - 6, cy + 2)), P((cx - 40, cy + 62)), P((cx - 20, cy + 70))], fill=bow + (240,))
        d.polygon([P((cx + 6, cy + 2)), P((cx + 40, cy + 62)), P((cx + 20, cy + 70))], fill=bow + (240,))
        d.ellipse([P((cx - 14, cy - 14)), P((cx + 14, cy + 14))], fill=tuple(int(v * 0.8) for v in bow) + (255,))
        # crepe folds in the bow
        for k in range(-2, 3):
            d.line([P((cx + k * 12, cy - 10)), P((cx + k * 16, cy + 50))], fill=tuple(min(255, int(v * 1.18)) for v in bow) + (150,), width=int(2 * s))
    else:
        # knot of thread plus a loose end
        d.line([P((95, 90)), P((95, 150)), P((112, 196))], fill=THREAD + (250,), width=int(4 * s), joint="curve")
        d.line([P((95, 150)), P((74, 194))], fill=THREAD + (235,), width=int(3 * s))
        d.ellipse([P((84, 130)), P((106, 152))], fill=(236, 232, 220, 255))
    # hook stub below, for the next segment pin
    d.line([P((95, 196)), P((95, 216))], fill=THREAD + (255,), width=int(5 * s))
    return finish(im, seed, rim=(252, 250, 244), rim_amt=0.5, rim_w=3, dark=0.10, mottle=0.08,
                  grain_amt=0.04, alpha=0.97)


def eye(kind, d=132, seed=120):
    im, dr, s = canvas(d, d)
    P = lambda p: (p[0] * s, p[1] * s)
    cx = cy = d / 2
    if kind in ("open", "wide", "half"):
        r = {"open": 44, "wide": 50, "half": 44}[kind]
        if kind == "half":
            dr.pieslice([P((cx - r, cy - r)), P((cx + r, cy + r))], 0, 180, fill=(252, 250, 244, 255))
        else:
            dr.ellipse([P((cx - r, cy - r)), P((cx + r, cy + r))], fill=(252, 250, 244, 255))
        pr = {"open": 15, "wide": 13, "half": 15}[kind]
        py = cy + (12 if kind == "half" else 0)
        dr.ellipse([P((cx - pr, py - pr)), P((cx + pr, py + pr))], fill=(26, 20, 20, 255))
        dr.ellipse([P((cx - pr + 4, py - pr + 3)), P((cx - pr + 12, py - pr + 11))],
                   fill=(255, 255, 255, 235))
        if kind == "half":
            dr.line([P((cx - r - 2, cy - 4)), P((cx + r + 2, cy + 2))], fill=(30, 22, 22, 255), width=int(4 * s))
        if kind == "wide":
            dr.arc([P((cx - r, cy - r)), P((cx + r, cy + r))], 200, 340, fill=(120, 96, 84, 140), width=int(3 * s))
    else:  # shut
        dr.arc([P((cx - 44, cy - 30)), P((cx + 44, cy + 34))], 200, 340, fill=(26, 20, 20, 255), width=int(7 * s))
        dr.line([P((cx - 30, cy + 26)), P((cx - 22, cy + 34))], fill=(26, 20, 20, 255), width=int(4 * s))
    return finish(im, seed, rim=(255, 252, 246), rim_amt=0.5, rim_w=3, dark=0.05, mottle=0.04,
                  grain_amt=0.03)


def wet_spots(w=380, h=460, seed=140):
    im, d, s = canvas(w, h)
    r = np.random.default_rng(seed)
    for i in range(5):
        cx, cy = r.uniform(90, w - 90), r.uniform(90, h - 90)
        rx, ry = r.uniform(40, 95), r.uniform(34, 80)
        d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s],
                  fill=(96, 26, 34, int(r.uniform(90, 140))))
    return finish(im, seed, rim=(0, 0, 0), rim_amt=0.0, dark=0.0, mottle=0.05, grain_amt=0.03)


# ============================================================ MEERA
def meera_head(w=214, h=246, seed=201):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    # hair mass behind
    d.ellipse([P((10, 14)), P((204, 204))], fill=HAIR + (255,))
    # ears
    d.ellipse([P((22, 128)), P((54, 164))], fill=SKIN + (255,))
    d.ellipse([P((162, 128)), P((194, 164))], fill=SKIN + (255,))
    # face
    d.ellipse([P((28, 48)), P((186, 228))], fill=SKIN + (255,))
    d.ellipse([P((28, 150)), P((186, 230))], fill=SKIN + (255,))
    # fringe with a middle part
    d.pieslice([P((20, 20)), P((194, 168))], 180, 360, fill=HAIR + (255,))
    for sgn in (-1, 1):
        pts = bz((107 + sgn * 2, 34), (107 + sgn * 70, 56), (107 + sgn * 86, 128), 16)
        pts += [(107 + sgn * 76, 96), (107 + sgn * 54, 54), (107 + sgn * 8, 40)]
        d.polygon([P(p) for p in pts], fill=HAIR + (255,))
    # eyebrows
    for x0, x1 in ((58, 92), (122, 156)):
        d.line([P((x0, 118)), P(((x0 + x1) / 2, 111)), P((x1, 116))],
               fill=(56, 40, 36, 255), width=int(5 * s), joint="curve")
    # eyes
    for ex in (72, 142):
        d.ellipse([P((ex - 17, 136)), P((ex + 17, 168))], fill=(252, 250, 244, 255))
        d.ellipse([P((ex - 10, 143)), P((ex + 10, 163))], fill=(30, 24, 22, 255))
        d.ellipse([P((ex - 7, 145)), P((ex - 1, 151))], fill=(255, 255, 255, 240))
        d.arc([P((ex - 18, 132)), P((ex + 18, 170))], 185, 355, fill=(60, 44, 40, 255), width=int(3 * s))
    # bindi
    d.ellipse([P((98, 100)), P((114, 116))], fill=(196, 42, 48, 255))
    # nose
    d.line([P((107, 158)), P((112, 176)), P((104, 180))], fill=(172, 128, 92, 255), width=int(3 * s), joint="curve")
    return finish(im, seed, rim=(250, 240, 226), rim_amt=0.5, rim_w=3, dark=0.10, mottle=0.08,
                  grain_amt=0.04)


def meera_mouth(kind, w=104, h=78, seed=210):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    if kind == "smile":
        pts = bz((20, 30), (52, 62), (84, 30), 18)
        d.line([P(p) for p in pts], fill=(126, 58, 52, 255), width=int(6 * s), joint="curve")
        d.line([P((26, 30)), P((78, 30))], fill=(200, 142, 112, 90), width=int(2 * s))
    elif kind == "open":
        d.ellipse([P((26, 14)), P((78, 64))], fill=(104, 42, 44, 255))
        d.ellipse([P((36, 40)), P((68, 62))], fill=(198, 116, 112, 255))
        d.rectangle([P((32, 16)), P((72, 24))], fill=(250, 246, 236, 255))
    else:  # frown
        pts = bz((22, 50), (52, 18), (82, 50), 18)
        d.line([P(p) for p in pts], fill=(126, 58, 52, 255), width=int(6 * s), joint="curve")
    return finish(im, seed, rim=(250, 244, 232), rim_amt=0.35, dark=0.06, mottle=0.05, grain_amt=0.03)


def meera_braid(w=104, h=380, seed=220, flip=False):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    r = np.random.default_rng(seed)
    n = 9
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((w / 2 + math.sin(t * 3.4 + 0.4) * 11 * (1 if not flip else -1), 18 + t * 300))
    for i, (x, y) in enumerate(pts):
        rad = 24 - i * 1.2
        d.ellipse([P((x - rad, y - rad * 0.85)), P((x + rad, y + rad * 0.85))], fill=HAIR + (255,))
        # crepe twist lines
        d.arc([P((x - rad, y - rad)), P((x + rad, y + rad))], 120, 300,
              fill=(64, 52, 48, 255), width=int(2 * s))
        d.arc([P((x - rad * 0.7, y - rad * 0.7)), P((x + rad * 0.7, y + rad * 0.7))], 300, 120,
              fill=(24, 18, 18, 220), width=int(2 * s))
    x, y = pts[-1]
    # red ribbon
    d.polygon([P((x - 4, y)), P((x - 40, y - 22)), P((x - 30, y + 18))], fill=(206, 62, 58, 255))
    d.polygon([P((x + 4, y)), P((x + 40, y - 22)), P((x + 30, y + 18))], fill=(206, 62, 58, 255))
    d.polygon([P((x - 6, y + 4)), P((x - 26, y + 62)), P((x - 10, y + 66))], fill=(188, 50, 48, 255))
    d.polygon([P((x + 6, y + 4)), P((x + 26, y + 62)), P((x + 10, y + 66))], fill=(188, 50, 48, 255))
    d.ellipse([P((x - 12, y - 12)), P((x + 12, y + 14))], fill=(176, 44, 42, 255))
    # tapered tip of hair below the ribbon
    d.polygon([P((x - 16, y + 10)), P((x + 16, y + 10)), P((x + 6, y + 44)), P((x - 6, y + 44))],
              fill=HAIR + (255,))
    return finish(im, seed, rim=(60, 48, 44), rim_amt=0.35, rim_w=3, dark=0.14, mottle=0.07,
                  grain_amt=0.045)


def meera_body(w=336, h=392, seed=230):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    # green salwar, baggy, two legs
    for sgn in (-1, 1):
        cx = 168 + sgn * 48
        d.polygon([P((cx - 46, 200)), P((cx + 46, 200)), P((cx + 40, 320)), P((cx + 14, 344)),
                   P((cx - 22, 342)), P((cx - 44, 316))], fill=GREEN + (255,))
        d.line([P((cx - 20, 214)), P((cx - 24, 322))], fill=(74, 96, 54, 200), width=int(2 * s))
    # bare feet
    for sgn in (-1, 1):
        cx = 168 + sgn * 50
        d.ellipse([P((cx - 34, 330)), P((cx + 34, 364))], fill=SKIN + (255,))
        d.arc([P((cx - 26, 336)), P((cx + 24, 360))], 200, 340, fill=(176, 132, 96, 255), width=int(2 * s))
    # kurta: trapezoid, wavy hem, block print
    hem = [(34, 214)] + [(46 + i * 22, 222 + (6 if i % 2 else -4)) for i in range(12)] + [(306, 214)]
    d.polygon([P((62, 10)), P((274, 10)), P((306, 214))] + [P(p) for p in hem[::-1]], fill=YELLOW + (255,))
    # neck opening + collar
    d.polygon([P((150, 8)), P((186, 8)), P((178, 44)), P((160, 44))], fill=SKIN + (255,))
    d.polygon([P((146, 10)), P((190, 10)), P((184, 30)), P((170, 52)), P((156, 30))],
              fill=YELLOW_D + (255,))
    # block print dots, clipped to the trapezoid by hand
    for row, y in enumerate(range(44, 210, 26)):
        for x in range(60, 300, 26):
            half = 106 + (y - 10) * 0.18
            if abs(x - 168) > half - 10:
                continue
            if (row + x // 26) % 3 == 0:
                continue
            r = 4 if (row + x // 26) % 2 else 5
            d.ellipse([P((x - r, y - r)), P((x + r, y + r))], fill=TERRA + (255,))
    # stitch lines at the hem
    d.line([P(p) for p in hem], fill=(170, 120, 32, 160), width=int(2 * s), joint="curve")
    return finish(im, seed, rim=(238, 214, 166), rim_amt=0.55, rim_w=3, dark=0.13, mottle=0.10,
                  grain_amt=0.05)


def meera_arm(w=112, h=300, seed=240, sleeve=True):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    if sleeve:
        d.polygon([P((22, 6)), P((90, 6)), P((86, 118)), P((28, 118))], fill=YELLOW + (255,))
        d.line([P((28, 116)), P((86, 116))], fill=(172, 122, 30, 220), width=int(3 * s))
        # block print on the sleeve
        for i in range(3):
            d.ellipse([P((36 + i * 18, 44)), P((44 + i * 18, 52))], fill=TERRA + (255,))
            d.ellipse([P((42 + i * 18, 76)), P((50 + i * 18, 84))], fill=TERRA + (255,))
    d.polygon([P((34, 112)), P((82, 112)), P((72, 262)), P((44, 262))], fill=SKIN + (255,))
    d.line([P((46, 250)), P((70, 250))], fill=(176, 132, 96, 200), width=int(2 * s))
    # brass pin at the shoulder
    d.ellipse([P((44, 2)), P((70, 28))], fill=(202, 164, 92, 255), outline=(126, 92, 48, 255), width=int(3 * s))
    d.ellipse([P((54, 12)), P((60, 18))], fill=(112, 82, 46, 255))
    return finish(im, seed, rim=(246, 236, 216), rim_amt=0.45, dark=0.11, mottle=0.08, grain_amt=0.045)


def meera_hand(kind, d=112, seed=250):
    im, dr, s = canvas(d, d)
    P = lambda p: (p[0] * s, p[1] * s)
    if kind == "open":
        dr.ellipse([P((30, 44)), P((82, 98))], fill=SKIN + (255,))
        for i, x in enumerate((34, 48, 62, 76)):
            dr.rounded_rectangle([P((x - 6, 18 + (i % 2) * 6)), P((x + 6, 54))], radius=int(6 * s),
                                 fill=SKIN + (255,))
        dr.rounded_rectangle([P((16, 50)), P((34, 76))], radius=int(8 * s), fill=SKIN + (255,))
        dr.arc([P((36, 60)), P((80, 92))], 20, 160, fill=(176, 132, 96, 200), width=int(2 * s))
    elif kind == "hold":
        dr.ellipse([P((30, 40)), P((82, 94))], fill=SKIN + (255,))
        for y in (52, 64, 76):
            dr.arc([P((34, y - 12)), P((78, y + 12))], 200, 340, fill=(176, 132, 96, 210), width=int(3 * s))
        dr.ellipse([P((46, 24)), P((66, 44))], fill=SKIN + (255,))
        dr.line([P((56, 8)), P((56, 28))], fill=THREAD + (255,), width=int(3 * s))
    else:  # point
        dr.ellipse([P((30, 44)), P((82, 98))], fill=SKIN + (255,))
        dr.rounded_rectangle([P((52, 4)), P((66, 56))], radius=int(7 * s), fill=SKIN + (255,))
        dr.rounded_rectangle([P((34, 54)), P((58, 66))], radius=int(6 * s), fill=SKIN + (255,))
        dr.line([P((62, 16)), P((62, 44))], fill=(176, 132, 96, 180), width=int(2 * s))
    return finish(im, seed, rim=(248, 240, 224), rim_amt=0.45, dark=0.08, mottle=0.06, grain_amt=0.04)


def meera_dupatta(w=460, h=330, seed=260):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    band = wavy_band(w, h, 40, 26, 420, 296, 92, 16, seed=seed)
    d.polygon([P(p) for p in band], fill=BLUE + (255,))
    # crepe folds
    for i in range(7):
        t = i / 6
        pts = bz((60 + t * 340, 30 + t * 250), (90 + t * 330, 90 + t * 250), (110 + t * 330, 150 + t * 250), 12)
        d.line([P(p) for p in pts], fill=(116, 148, 190, 120), width=int(3 * s))
    # small block print along the border
    for i in range(14):
        t = i / 13
        d.ellipse([P((46 + t * 372 - 4, 44 + t * 252 - 4)), P((46 + t * 372 + 4, 44 + t * 252 + 4))],
                  fill=(232, 226, 210, 190))
    return finish(im, seed, rim=(240, 242, 246), rim_amt=0.7, rim_w=3, dark=0.12, mottle=0.09,
                  grain_amt=0.05)


def meera_sit(w=580, h=470, seed=270):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    # crossed legs / salwar
    d.polygon([P((120, 330)), P((430, 322)), P((470, 400)), P((360, 442)), P((170, 440)), P((100, 392))],
              fill=GREEN + (255,))
    # bare feet
    d.ellipse([P((300, 396)), P((392, 440))], fill=SKIN + (255,))
    d.ellipse([P((368, 372)), P((438, 408))], fill=SKIN + (255,))
    # torso
    d.polygon([P((196, 130)), P((342, 140)), P((372, 330)), P((160, 336))], fill=YELLOW + (255,))
    for y in range(168, 320, 26):
        for x in range(180, 360, 26):
            if x > 176 and x < 350:
                d.ellipse([P((x - 4, y - 4)), P((x + 4, y + 4))], fill=TERRA + (255,))
    # neck + head, profile facing right
    d.polygon([P((276, 108)), P((318, 112)), P((312, 146)), P((280, 146))], fill=SKIN + (255,))
    d.ellipse([P((250, 34)), P((382, 168))], fill=SKIN + (255,))
    d.pieslice([P((244, 26)), P((386, 164))], 160, 380, fill=HAIR + (255,))
    d.ellipse([P((366, 92)), P((392, 112))], fill=SKIN + (255,))          # nose
    d.ellipse([P((352, 84)), P((366, 100))], fill=(30, 24, 22, 255))       # eye
    d.ellipse([P((288, 96)), P((300, 108))], fill=(30, 24, 22, 255))       # far eye hint
    d.line([P((352, 120)), P((372, 124)), P((356, 132))], fill=(126, 58, 52, 255), width=int(4 * s), joint="curve")
    # braid down the back
    pts = [(258, 96), (232, 150), (222, 210), (230, 262)]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]; x1, y1 = pts[i + 1]
        for t in np.linspace(0, 1, 4):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            r = 20 - i * 2
            d.ellipse([P((x - r, y - r * 0.8)), P((x + r, y + r * 0.8))], fill=HAIR + (255,))
    d.polygon([P((224, 256)), P((188, 236)), P((196, 276))], fill=(206, 62, 58, 255))
    d.polygon([P((230, 260)), P((266, 244)), P((258, 282))], fill=(206, 62, 58, 255))
    # arm resting on the lap
    d.polygon([P((330, 150)), P((386, 172)), P((404, 268)), P((356, 274)), P((340, 210))], fill=YELLOW + (255,))
    d.polygon([P((360, 250)), P((420, 256)), P((452, 306)), P((404, 322)), P((364, 292))], fill=SKIN + (255,))
    d.ellipse([P((424, 296)), P((472, 336))], fill=SKIN + (255,))
    # dupatta over the shoulder
    band = wavy_band(w, h, 300, 120, 190, 330, 62, 8, seed=seed + 1)
    d.polygon([P(p) for p in band], fill=BLUE + (255,))
    return finish(im, seed, rim=(248, 240, 224), rim_amt=0.5, dark=0.12, mottle=0.09, grain_amt=0.045)


# ============================================================ storm + sky props
def storm_cloud(w=760, h=440, seed=300):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    r = np.random.default_rng(seed)
    for i in range(7):
        cx = w * (0.16 + 0.115 * i) + r.normal(0, w * 0.02)
        cy = h * (0.55 + 0.09 * math.sin(i * 1.3)) + r.normal(0, h * 0.03)
        rx = w * r.uniform(0.14, 0.22)
        ry = h * r.uniform(0.24, 0.34)
        d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=(92, 100, 112, 255))
    # crumple creases
    for i in range(16):
        x0, y0 = r.uniform(0, w), r.uniform(h * 0.25, h * 0.95)
        pts = [(x0, y0)]
        for k in range(r.integers(3, 7)):
            x0 += r.uniform(-70, 70); y0 += r.uniform(-40, 40)
            pts.append((x0, y0))
        d.line([P(p) for p in pts], fill=(62, 68, 78, 190), width=int(r.integers(2, 4) * s))
        d.line([P((p[0] + 3, p[1] - 2)) for p in pts], fill=(134, 142, 152, 120), width=int(2 * s))
    return finish(im, seed, rim=(214, 218, 224), rim_amt=0.85, rim_w=3, dark=0.18, mottle=0.13,
                  grain_amt=0.06, alpha=0.97)


def rain_tile(w=1000, h=1500, seed=310):
    im, d, s = canvas(w, h)
    r = np.random.default_rng(seed)
    for i in range(190):
        x, y = r.uniform(-100, w + 100), r.uniform(-80, h)
        ln = r.uniform(50, 210)
        wd = r.uniform(1.6, 4.0)
        a = int(r.uniform(70, 165))
        ang = math.radians(11)
        dx, dy = math.sin(ang) * ln, math.cos(ang) * ln
        d.line([(x * s, y * s), ((x + dx) * s, (y + dy) * s)],
               fill=(244, 246, 248, a), width=int(wd * s))
    return finish(im, seed, rim=(244, 246, 248), rim_amt=0.0, dark=0.0, mottle=0.02, grain_amt=0.02)


def lightning(w=380, h=920, seed=320):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    pts = [(196, 4), (150, 210), (232, 200), (120, 470), (208, 452), (128, 690), (168, 700),
           (96, 916), (236, 640), (150, 652), (250, 392), (170, 404), (252, 128)]
    d.polygon([P(p) for p in pts], fill=(255, 226, 122, 255))
    d.line([P(p) for p in pts[:7]], fill=(255, 250, 226, 235), width=int(4 * s), joint="curve")
    return finish(im, seed, rim=(255, 246, 206), rim_amt=0.9, rim_w=3, dark=0.0, mottle=0.03,
                  grain_amt=0.03, glow=None)


def bubble(w=660, h=560, seed=330):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    d.ellipse([P((30, 26)), P((630, 470))], fill=(250, 246, 236, 255))
    d.ellipse([P((52, 48)), P((608, 448))], fill=(0, 0, 0, 0))
    # tail
    d.polygon([P((180, 420)), P((120, 540)), P((250, 456))], fill=(250, 246, 236, 255))
    d.polygon([P((192, 428)), P((146, 512)), P((238, 452))], fill=(0, 0, 0, 0))
    # night inside
    d.ellipse([P((56, 52)), P((604, 444))], fill=(30, 36, 82, 250))
    # tiny foil moon + tiny kite inside
    d.ellipse([P((404, 110)), P((540, 246))], fill=(216, 220, 227, 255))
    d.ellipse([P((424, 128)), P((452, 156))], fill=(178, 186, 200, 255))
    d.ellipse([P((486, 182)), P((508, 202))], fill=(178, 186, 200, 255))
    # tiny kite reaching the moon
    kx, ky = 268, 250
    d.polygon([P((kx, ky - 60)), P((kx + 46, ky)), P((kx, ky + 62)), P((kx - 46, ky))], fill=RED + (255,))
    d.line([P((kx, ky - 60)), P((kx, ky + 62))], fill=BAMBOO + (255,), width=int(3 * s))
    d.line([P((kx - 46, ky)), P((kx + 46, ky))], fill=BAMBOO + (255,), width=int(3 * s))
    d.line([P((kx + 20, ky + 20)), P((kx + 70, ky + 44)), P((kx + 96, ky + 30))],
           fill=THREAD + (255,), width=int(3 * s), joint="curve")
    d.line([P((kx, ky + 62)), P((kx + 10, ky + 120)), P((kx - 6, ky + 160))],
           fill=THREAD + (255,), width=int(3 * s), joint="curve")
    for bx, by, col in ((kx + 10, ky + 120, (227, 167, 47)), (kx - 6, ky + 160, (86, 118, 164))):
        d.polygon([P((bx - 3, by - 3)), P((bx - 24, by - 16)), P((bx - 26, by + 10))], fill=col + (255,))
        d.polygon([P((bx + 3, by - 3)), P((bx + 24, by - 16)), P((bx + 26, by + 10))], fill=col + (255,))
    return finish(im, seed, rim=(252, 250, 244), rim_amt=0.8, rim_w=3, dark=0.10, mottle=0.05,
                  grain_amt=0.03)


# ============================================================ cardboard diorama
def box_frame(w=1920, h=1080, seed=340, inset=(300, 150)):
    im, d, s = canvas(w, h, ss=2)
    P = lambda p: (p[0] * s, p[1] * s)
    ox, oy = inset
    iw, ih = w - 2 * ox, h - 2 * oy
    # cardboard field with a hole
    d.rectangle([0, 0, w * s, h * s], fill=(178, 142, 104, 255))
    # inner walls (perspective) drawn as darker trapezoids
    d.polygon([P((0, 0)), P((w, 0)), P((w - ox, oy)), P((ox, oy))], fill=(126, 96, 68, 255))
    d.polygon([P((0, 0)), P((ox, oy)), P((ox, h - oy)), P((0, h))], fill=(146, 112, 80, 255))
    d.polygon([P((w, 0)), P((w, h)), P((w - ox, h - oy)), P((w - ox, oy))], fill=(112, 84, 60, 255))
    d.polygon([P((0, h)), P((ox, h - oy)), P((w - ox, h - oy)), P((w, h))], fill=(96, 72, 52, 255))
    # hole
    d.rectangle([P((ox, oy)), P((w - ox, h - oy))], fill=(0, 0, 0, 0))
    # corrugation lines on the outer field
    for y in range(0, h, 9):
        d.line([(0, y * s), (w * s, y * s)], fill=(150, 118, 86, 130), width=1)
        d.line([(0, (y + 4) * s), (w * s, (y + 4) * s)], fill=(198, 164, 128, 90), width=1)
    # torn edge around the opening
    r = np.random.default_rng(seed)
    for i, (x0, y0, x1, y1) in enumerate([(ox, oy, w - ox, oy), (w - ox, oy, w - ox, h - oy),
                                          (w - ox, h - oy, ox, h - oy), (ox, h - oy, ox, oy)]):
        n = 40
        pts = []
        for k in range(n):
            t = k / n
            pts.append(((x0 + (x1 - x0) * t + r.normal(0, 5)) * s, (y0 + (y1 - y0) * t + r.normal(0, 5)) * s))
        d.line(pts, fill=(228, 206, 180, 220), width=int(4 * s))
    # packing tape strips on corners
    for (cx, cy, ang) in [(ox * 0.5, oy * 0.4, 0), (w - ox * 0.5, h - oy * 0.5, 0)]:
        pass
    arr = finish(im, seed, rim=(226, 208, 184), rim_amt=0.0, dark=0.16, mottle=0.12, grain_amt=0.06, ss=2)
    return arr


def box_flap(w=1920, h=1080, seed=350):
    im, d, s = canvas(w, h, ss=2)
    P = lambda p: (p[0] * s, p[1] * s)
    d.rectangle([0, 0, w * s, h * s], fill=(182, 146, 108, 255))
    for y in range(0, h, 10):
        d.line([(0, y * s), (w * s, y * s)], fill=(154, 120, 88, 120), width=1)
        d.line([(0, (y + 5) * s), (w * s, (y + 5) * s)], fill=(202, 168, 132, 90), width=1)
    # hinge crease near the top
    d.line([(0, 46 * s), (w * s, 46 * s)], fill=(120, 92, 66, 220), width=int(5 * s))
    d.line([(0, 52 * s), (w * s, 52 * s)], fill=(212, 180, 144, 160), width=int(2 * s))
    # a pasted label
    d.rectangle([P((1180, 720)), P((1720, 960))], fill=(238, 230, 214, 255))
    for i in range(7):
        d.line([P((1210, 760 + i * 26)), P((1210 + 360 - (i % 3) * 60, 762 + i * 26))],
               fill=(120, 110, 100, 190), width=int(3 * s))
    return finish(im, seed, rim=(226, 208, 184), rim_amt=0.0, dark=0.15, mottle=0.12, grain_amt=0.06, ss=2)


if __name__ == "__main__":
    save(laal_body(), "laal_body.png", OUT)
    save(tail_seg(bow=(227, 167, 47), seed=111), "tail_yellow.png", OUT)
    save(tail_seg(seed=112), "tail_plain1.png", OUT)
    save(tail_seg(bow=(86, 118, 164), seed=113), "tail_blue.png", OUT)
    save(tail_seg(seed=114), "tail_plain2.png", OUT)
    save(tail_seg(bow=(110, 142, 86), seed=115), "tail_green.png", OUT)
    save(tail_seg(seed=116), "tail_tip.png", OUT)
    save(tail_seg(bow=(226, 120, 168), seed=117), "tail_pink.png", OUT)
    for k in ("open", "wide", "half", "shut"):
        save(eye(k, seed=120 + len(k)), f"eye_{k}.png", OUT)
    save(wet_spots(), "laal_wet.png", OUT)

    save(meera_head(), "meera_head.png", OUT)
    save(meera_mouth("smile"), "mouth_smile.png", OUT)
    save(meera_mouth("open"), "mouth_open.png", OUT)
    save(meera_mouth("frown"), "mouth_frown.png", OUT)
    save(meera_braid(), "meera_braid.png", OUT)
    save(meera_braid(flip=True, seed=221), "meera_braid_r.png", OUT)
    save(meera_body(), "meera_body.png", OUT)
    save(meera_arm(), "meera_arm.png", OUT)
    save(meera_arm(seed=241), "meera_arm_r.png", OUT)
    for k in ("open", "hold", "point"):
        save(meera_hand(k, seed=250 + len(k)), f"hand_{k}.png", OUT)
    save(meera_dupatta(), "meera_dupatta.png", OUT)
    save(meera_sit(), "meera_sit.png", OUT)

    for i in range(5):
        save(storm_cloud(seed=300 + i), f"storm_cloud{i+1}.png", OUT)
    save(rain_tile(), "rain.png", OUT)
    save(lightning(), "lightning.png", OUT)
    save(bubble(), "bubble.png", OUT)
    save(box_frame(), "box_frame.png", OUT)
    save(box_flap(), "box_flap.png", OUT)
    print("done")
