"""silhouette.py - the head's half-width profile against a KNOWN flat backdrop.

Why half-width and why one side: the reference close-up puts the man's left side against a
flat blue wall and his right side against a near-black door panel, so only the wall side has a
clean, measurable silhouette.  Both inputs are therefore measured against a uniform backdrop,
from the crown down, as a fraction of head height, and then normalised by the head's own max
half-width.  That is scale-free, so a 98 px head and a 183 px head compare directly.

usage: python3 silhouette.py IMG --box x0,y0,x1,y1 --bg-bgr R,G,B --side left --label NAME
"""
import argparse

import numpy as np
from PIL import Image


def load(p, box):
    return np.asarray(Image.open(p).convert("RGB").crop(box)).astype(np.float32)


def bg_mask(a, bg, tol):
    d = np.abs(a - np.array(bg, np.float32)).max(axis=2)
    return d > tol


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--box", required=True)
    ap.add_argument("--bg", required=True)
    ap.add_argument("--tol", type=float, default=14.0)
    ap.add_argument("--side", default="left")
    ap.add_argument("--label", default="sil")
    ap.add_argument("--top", type=int, default=None, help="force the crown row (box-relative)")
    ap.add_argument("--chin", type=int, default=None, help="force the chin row")
    a = ap.parse_args()
    img = load(a.image, tuple(int(v) for v in a.box.split(",")))
    fg = bg_mask(img, tuple(float(v) for v in a.bg.split(",")), a.tol)
    # largest component that starts near the top
    ys = np.nonzero(fg.any(axis=1))[0]
    top = ys.min() if a.top is None else a.top
    bot = ys.max()
    # the head's vertical axis: the fg centroid x over the top 30 % of the run
    band = fg[top:top + max(4, int(0.30 * (bot - top)))]
    xs = np.nonzero(band.any(axis=0))[0]
    axis = int(0.5 * (xs.min() + xs.max()))
    rows = []
    for y in range(top, bot + 1):
        xx = np.nonzero(fg[y])[0]
        if not len(xx):
            rows.append(None)
            continue
        if a.side == "left":
            e = xx[xx < axis]
            rows.append(axis - e.min() if len(e) else 0)
        else:
            e = xx[xx > axis]
            rows.append(e.max() - axis if len(e) else 0)
    prof = np.array([r if r is not None else 0 for r in rows], float)
    if a.chin is not None:
        H = a.chin - top + 1
    else:
        # chin: the first row below 45 % of the head run where the profile drops below 0.30 of
        # its max and stays there for 3 rows (the jaw stops, the neck begins)
        m = prof.max()
        H = len(prof)
        for i in range(int(0.55 * len(prof)), len(prof) - 4):
            if prof[i] < 0.30 * m and prof[i + 1] < 0.30 * m and prof[i + 2] < 0.30 * m:
                H = i
                break
    p = prof[:H]
    p = p / max(1.0, p.max())
    fr = [0.04, 0.12, 0.20, 0.30, 0.38, 0.46, 0.55, 0.64, 0.72, 0.80, 0.88, 0.95]
    vals = [float(p[min(len(p) - 1, int(f * len(p)))]) for f in fr]
    print("%-8s H %3d px  max half-w %4.0f px  (w/h %.3f)  side %s"
          % (a.label, len(p), p.max() * prof.max(), 2 * prof.max() / max(1, len(p)), a.side))
    print("         y%%/H: " + " ".join("%5.0f" % (f * 100) for f in fr))
    print("         half: " + " ".join("%5.2f" % v for v in vals))
    # the slope of the jaw: half width at 80 % / at 64 %
    jaw = vals[9] / max(1e-6, vals[7])
    print("         temple@20 %.2f  cheek@46 %.2f  jaw@80 %.2f  chin@95 %.2f  jaw-slope %.2f"
          % (vals[2], vals[5], vals[9], vals[11], jaw))


if __name__ == "__main__":
    main()
