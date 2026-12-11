"""Coarse 'colour map' of a frame: prints a grid where each cell is the dominant
palette class, so blocking can be judged without looking at the picture.

classes: R red/kite, O orange/turmeric, N skin, G green, B blue/indigo,
         K dark, W light/white, Y yellow, . background grey/other
usage: python3 colormap.py frame.png [cols]
"""
import sys
import numpy as np
from PIL import Image

PAL = {
    "R": (215, 38, 61),
    "O": (227, 167, 47),
    "N": (222, 170, 130),
    "G": (74, 110, 84),
    "B": (46, 58, 120),
    "Y": (242, 158, 76),
    "P": (238, 216, 214),
    "W": (245, 243, 236),
    "K": (28, 30, 40),
}


def classify(a):
    px = a.reshape(-1, 3).astype(np.float32)
    best = np.full(px.shape[0], 9, dtype=np.int8)
    bestd = np.full(px.shape[0], 1e9, dtype=np.float32)
    for i, (k, c) in enumerate(PAL.items()):
        d = ((px - np.array(c, np.float32)) ** 2).sum(1)
        m = d < bestd
        best[m] = i
        bestd[m] = d[m]
    keys = list(PAL)
    return best.reshape(a.shape[:2]), keys, bestd.reshape(a.shape[:2])


def main(path, cols=90):
    a = np.asarray(Image.open(path).convert("RGB"))
    h, w, _ = a.shape
    rows = max(1, int(cols * h / w / 2))
    small = np.asarray(Image.fromarray(a).resize((cols, rows), Image.BOX))
    idx, keys, dist = classify(small)
    print("==", path)
    for y in range(rows):
        line = ""
        for x in range(cols):
            i = idx[y, x]
            line += keys[i] if i < len(keys) else "."
        print(line)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 90)
