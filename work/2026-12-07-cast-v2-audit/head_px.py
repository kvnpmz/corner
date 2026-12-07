"""head_px.py - how many pixels of the delivered master a head actually gets.

This is the number that decides what a v2 pass can even show.  A feature 4 mm wide on a 260 mm
head is 1.5 % of the head height; if the head is 65 px tall in the master, that feature is one
pixel, and no amount of geometry or atlas resolution will make it read.  So the budget for a
face pass is not "how many tris", it is "how many pixels of silhouette and value".

Method, stated so it can be argued with:
  * the frame is loaded at delivery size;
  * a seed point inside the head is required on the command line (the set is painted stucco,
    which is also warm, so a whole-frame skin mask finds the wall - see the note at the end);
  * the head is grown from the seed by a 4-connected flood over a LOCAL skin test: a pixel joins
    if its own chroma is within a tolerance of the seed's and it is warmer than it is blue;
  * the head's bbox is the flood's bbox clipped at the first row where the flood widens by more
    than 40 % (the neck->shoulder break), which is what makes the number mean "head", not
    "head and shoulders".

usage: python3 head_px.py FRAME.png SEED_X,SEED_Y [FRAME.png SEED_X,SEED_Y ...]
"""
import sys

import numpy as np
from PIL import Image


def flood(a, seed, tol=26.0, warm=14.0):
    h, w = a.shape[:2]
    sx, sy = seed
    ref = a[sy, sx].astype(np.float32)
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    warmpix = (a[..., 0] - a[..., 2]) >= warm
    d = np.abs(a - ref).sum(axis=2)
    ok = (d <= tol * 3.0) & warmpix
    seen = np.zeros((h, w), bool)
    if not ok[sy, sx]:
        # widen once: the seed may be a hair pixel; find the nearest good pixel in a 9 px box
        best = None
        for dy in range(-9, 10):
            for dx in range(-9, 10):
                y, x = sy + dy, sx + dx
                if 0 <= y < h and 0 <= x < w and ok[y, x]:
                    if best is None or abs(dy) + abs(dx) < abs(best[1]) + abs(best[0]):
                        best = (y, x)
        if best is None:
            return None
        sy, sx = best
    st = [(sy, sx)]
    seen[sy, sx] = True
    rows = {}
    while st:
        y, x = st.pop()
        rows.setdefault(y, []).append(x)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and ok[yy, xx] and not seen[yy, xx]:
                seen[yy, xx] = True
                st.append((yy, xx))
    ys = sorted(rows)
    # walk down from the seed: stop at the neck-shoulder break
    widths = [(y, max(rows[y]) - min(rows[y]) + 1) for y in ys]
    base = [wd for (y, wd) in widths if abs(y - sy) < 8]
    basew = max(base) if base else max(wd for _, wd in widths)
    stop = ys[-1]
    for y, wd in widths:
        if y > sy and wd > 1.35 * basew:
            stop = y
            break
    keep = [(y, wd) for (y, wd) in widths if y <= stop]
    y0, y1 = keep[0][0], keep[-1][0]
    xs_all = [x for y, wd in keep for x in rows[y]]
    x0, x1 = min(xs_all), max(xs_all)
    return dict(y0=y0, y1=y1, x0=x0, x1=x1, h=y1 - y0 + 1, w=x1 - x0 + 1, widest=basew)


def main():
    args = sys.argv[1:]
    if len(args) % 2:
        print(__doc__)
        return 2
    for i in range(0, len(args), 2):
        p = args[i]
        seed = tuple(int(v) for v in args[i + 1].split(","))
        a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
        r = flood(a, seed)
        if r is None:
            print("%-26s no head at %s" % (p.split("/")[-1], seed))
            continue
        print("%-26s head %3d x %3d px  (%.1f %% of a %d px frame)  bbox y %4d..%4d x %4d..%4d"
              % (p.split("/")[-1], r["w"], r["h"], 100.0 * r["h"] / a.shape[0], a.shape[0],
                 r["y0"], r["y1"], r["x0"], r["x1"]))
        # what a feature of a given size on the head becomes
        for mm, what in ((260, "head height"), (35, "nose projection"), (31, "eye width"),
                         (48, "mouth width"), (12, "iris")):
            print("      %-16s %3d mm -> %4.1f px" % (what, mm, mm / 260.0 * r["h"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
