"""Hand props: scissors, glue, mirror, lit window, clothesline."""
import numpy as np, os, sys, math
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from spritekit import canvas, bz, finish, save

OUT = "/root/.buddy/work/chats/create-an-animation-on-the-given-d24797/kite/assets/props"
os.makedirs(OUT, exist_ok=True)

KRAFT = (201, 162, 122)
TERRA = (198, 93, 59)
FOIL = (216, 220, 227)
INK = (52, 38, 34)


def scissors(w=460, h=320, seed=401):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    # blades (pointing right), crossing at the pivot
    d.polygon([P((250, 158)), P((438, 76)), P((444, 58)), P((250, 132))], fill=FOIL + (255,))
    d.polygon([P((250, 160)), P((438, 250)), P((430, 268)), P((250, 186))], fill=(198, 202, 210, 255))
    d.line([P((256, 150)), P((430, 74))], fill=(248, 250, 252, 235), width=int(3 * s))
    d.line([P((256, 172)), P((430, 258))], fill=(248, 250, 252, 200), width=int(3 * s))
    # handles
    d.polygon([P((250, 152)), P((140, 96)), P((86, 70)), P((48, 96)), P((64, 148)), P((132, 158)), P((250, 166))],
              fill=TERRA + (255,))
    d.polygon([P((250, 168)), P((150, 214)), P((96, 250)), P((46, 240)), P((52, 190)), P((134, 172)), P((250, 160))],
              fill=(174, 74, 48, 255))
    # finger holes
    d.ellipse([P((54, 78)), P((120, 144))], fill=(0, 0, 0, 0))
    d.ellipse([P((46, 196)), P((112, 262))], fill=(0, 0, 0, 0))
    d.ellipse([P((54, 78)), P((120, 144))], outline=(150, 60, 40, 255), width=int(3 * s))
    d.ellipse([P((46, 196)), P((112, 262))], outline=(140, 56, 38, 255), width=int(3 * s))
    # pivot pin
    d.ellipse([P((238, 148)), P((266, 176))], fill=(204, 166, 92, 255), outline=(126, 92, 48, 255), width=int(3 * s))
    d.ellipse([P((248, 158)), P((256, 166))], fill=(112, 82, 46, 255))
    return finish(im, seed, rim=(248, 248, 248), rim_amt=0.65, rim_w=3, dark=0.13, mottle=0.06, grain_amt=0.04)


def glue_bottle(w=220, h=330, seed=410):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    d.rounded_rectangle([P((46, 96)), P((176, 316))], radius=int(22 * s), fill=(244, 238, 226, 255))
    d.rectangle([P((64, 60)), P((158, 100))], fill=(228, 220, 206, 255))
    d.rounded_rectangle([P((58, 22)), P((162, 66))], radius=int(10 * s), fill=(232, 132, 48, 255))
    d.rectangle([P((78, 18)), P((142, 34))], fill=(214, 112, 38, 255))
    # label
    d.rectangle([P((62, 140)), P((160, 236))], fill=(250, 246, 236, 255))
    for i in range(3):
        d.line([P((72, 160 + i * 18)), P((150 - i * 12, 162 + i * 18))], fill=(120, 110, 96, 220), width=int(3 * s))
    d.line([P((78, 216)), P((144, 216))], fill=(198, 93, 59, 255), width=int(4 * s))
    # glue drip
    d.ellipse([P((176, 262)), P((196, 284))], fill=(236, 230, 216, 235))
    return finish(im, seed, rim=(250, 246, 236), rim_amt=0.7, rim_w=3, dark=0.12, mottle=0.06, grain_amt=0.04)


def mirror(w=320, h=400, seed=420):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    d.rounded_rectangle([P((130, 300)), P((190, 392))], radius=int(16 * s), fill=KRAFT + (255,))
    d.ellipse([P((16, 8)), P((304, 300))], fill=(176, 138, 98, 255))
    d.ellipse([P((34, 26)), P((286, 282))], fill=FOIL + (255,))
    # foil ripple highlights
    for i in range(5):
        d.arc([P((54 + i * 6, 60 + i * 8)), P((264 - i * 4, 250 - i * 6))], 200 + i * 12, 330 + i * 8,
              fill=(250, 252, 254, 180), width=int(4 * s))
    # hanging hook
    d.arc([P((146, 0)), P((174, 26))], 180, 360, fill=(150, 120, 84, 255), width=int(4 * s))
    return finish(im, seed, rim=(236, 240, 246), rim_amt=0.75, rim_w=3, dark=0.14, mottle=0.09, grain_amt=0.04)


def window_lit(w=360, h=400, seed=430):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    # cardboard wall behind
    d.rectangle([0, 0, w * s, h * s], fill=(150, 118, 88, 255))
    # glow
    d.ellipse([P((40, 40)), P((320, 340))], fill=(242, 158, 76, 90))
    # frame
    d.rounded_rectangle([P((56, 46)), P((304, 322))], radius=int(10 * s), fill=(64, 62, 96, 255))
    d.rectangle([P((74, 64)), P((286, 304))], fill=(250, 186, 104, 255))
    for i in range(3):
        d.rectangle([P((80, 74 + i * 76)), P((280, 132 + i * 76))], fill=(254, 200, 118, 255))
    # mullions
    d.rectangle([P((172, 64)), P((188, 304))], fill=(64, 62, 96, 255))
    for y in (138, 214):
        d.rectangle([P((74, y)), P((286, y + 12))], fill=(64, 62, 96, 255))
    # sill + ledge
    d.rectangle([P((40, 322)), P((320, 344))], fill=(120, 92, 68, 255))
    d.rectangle([P((28, 344)), P((332, 372))], fill=(102, 78, 58, 255))
    return finish(im, seed, rim=(250, 236, 210), rim_amt=0.5, rim_w=3, dark=0.15, mottle=0.10, grain_amt=0.05)


def clothesline(w=1600, h=460, seed=440):
    im, d, s = canvas(w, h)
    P = lambda p: (p[0] * s, p[1] * s)
    rope = bz((10, 40), (800, 150), (1590, 30), 60)
    # cloths hanging from the rope
    def cloth(x0, x1, col, kind):
        y0 = 44 + 108 * (1 - ((x0 - 800) / 790) ** 2)
        yy = 44 + 108 * (1 - ((x1 - 800) / 790) ** 2)
        ytop = (y0 + yy) / 2
        hh = 250 if kind == "kurta" else 200
        pts = [(x0, ytop), (x1, ytop), (x1 + 6, ytop + hh), (x0 + 14, ytop + hh + 12), (x0 - 8, ytop + hh - 6)]
        d.polygon([P(p) for p in pts], fill=col + (255,))
        # crepe folds
        for k in range(1, 6):
            xx = x0 + (x1 - x0) * k / 6
            d.line([P((xx, ytop + 6)), P((xx + 4, ytop + hh - 6))], fill=tuple(max(0, c - 22) for c in col) + (110,),
                   width=int(3 * s))
        if kind == "kurta":
            for yy2 in range(int(ytop) + 30, int(ytop) + hh - 20, 30):
                for xx in range(int(x0) + 20, int(x1) - 10, 30):
                    d.ellipse([P((xx, yy2)), P((xx + 7, yy2 + 7))], fill=TERRA + (255,))
        # peg
        d.rectangle([P((x0 + 24, ytop - 12)), P((x0 + 34, ytop + 16))], fill=(202, 164, 92, 255))
        d.rectangle([P((x1 - 30, ytop - 12)), P((x1 - 20, ytop + 16))], fill=(202, 164, 92, 255))
    cloth(300, 470, (226, 158, 66), "kurta")
    cloth(620, 800, (64, 96, 140), "dupatta")
    cloth(980, 1100, (198, 93, 59), "dupatta")
    cloth(1240, 1380, (104, 124, 84), "dupatta")
    d.line([P(p) for p in rope], fill=(238, 230, 210, 245), width=int(4 * s), joint="curve")
    for x in range(0, 1590, 26):
        p0 = rope[min(len(rope) - 1, int(x / 1590 * (len(rope) - 1)))]
        d.line([P((p0[0], p0[1] - 3)), P((p0[0] + 12, p0[1] + 4))], fill=(196, 186, 166, 180), width=int(2 * s))
    return finish(im, seed, rim=(244, 238, 224), rim_amt=0.6, rim_w=3, dark=0.13, mottle=0.10, grain_amt=0.05)


if __name__ == "__main__":
    save(scissors(), "scissors.png", OUT)
    save(glue_bottle(), "glue.png", OUT)
    save(mirror(), "mirror.png", OUT)
    save(window_lit(), "window_lit.png", OUT)
    save(clothesline(), "clothesline.png", OUT)
    print("done")
