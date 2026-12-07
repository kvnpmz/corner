"""figure_px.py - the figure's height in a delivered frame, crown to sole, and the head that
follows from it.

The head is 1/7 of the figure BY CONSTRUCTION (cast.py: head_h = H/7), so measuring the figure
is measuring the head, and it avoids the failure mode of a colour test for "skin" on a warm
painted set (measured: a whole-frame skin mask returns a 720x784 blob that is the wall).

Landmarks, all inside one narrow column band that the user supplies:
  crown  topmost row of the hair (dark, desaturated, wide run) in that band;
  sole   bottom-most row of the shoe (dark, desaturated, wide run) below the vest.

usage: python3 figure_px.py FRAME.png X0 X1 Y0 Y1
"""
import sys

import numpy as np
from PIL import Image


def main():
    p, x0, x1, y0, y1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
    H = a.shape[0]
    sub = a[y0:y1, x0:x1]
    lum = 0.299 * sub[..., 0] + 0.587 * sub[..., 1] + 0.114 * sub[..., 2]
    rng = sub.max(axis=2) - sub.min(axis=2)
    dark = (lum < 78) & (rng < 40)
    rows = [y for y in range(dark.shape[0]) if dark[y].sum() >= 10]
    if len(rows) < 4:
        print("no dark landmarks")
        return 1
    crown = rows[0] + y0
    sole = rows[-1] + y0
    fig = sole - crown
    head = fig / 7.0
    print("%-14s crown y %4d  sole y %4d  figure %3d px = %.1f %% of %d  ->  head %4.1f px "
          "(%.1f %% of frame)" % (p.split("/")[-1], crown, sole, fig, 100.0 * fig / H, H, head,
                                 100.0 * head / H))
    for mm, what in ((260, "head height"), (35, "nose projection"), (31, "eye width"),
                     (48, "mouth width"), (12, "iris"), (1.5, "a 1.5 mm lid line")):
        print("      %-18s %5.1f mm -> %4.2f px" % (what, mm, mm / 260.0 * head))
    return 0


if __name__ == "__main__":
    sys.exit(main())
