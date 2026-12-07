"""body_props.py - head vs shoulder width, and the head's width/height, measured off pictures.

G-CAST checks head 1/7 of height.  It does not check the head's WIDTH, and that is where the
read comes from: a PS2 actor is stocky, with shoulders about two and a bit head-widths apart,
while a modern actor model is 2.7-3.  If our shoulders are narrow for the head, the figure reads
as a mannequin with a big head from any distance, and no face detail fixes it.

Method: skin/vest masks are unreliable on a painted set, so this descends from the head bbox to
the shoulder line by geometry the user supplies: MAXW_ROW (a fraction of head height) and the
shoulder row, both read off the picture.  Reported: head w/h, head width, shoulder width in head
widths.

usage: python3 body_props.py IMG --head x0,y0,x1,y1 --shoulder-row Y --shoulder-bg R,G,B
The shoulder width is the longest run on that row that differs from the backdrop by > tol.
"""
import argparse

import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--head", required=True)
    ap.add_argument("--shoulder-row", type=int, required=True)
    ap.add_argument("--bg", default=None, help="backdrop RGB at the far left of that row")
    ap.add_argument("--tol", type=float, default=18.0)
    ap.add_argument("--label", default="fig")
    a = ap.parse_args()
    im = np.asarray(Image.open(a.image).convert("RGB")).astype(np.float32)
    hx0, hy0, hx1, hy1 = (int(v) for v in a.head.split(","))
    hw = hx1 - hx0
    hh = hy1 - hy0
    y = a.shoulder_row
    row = im[y]
    bg = np.array([float(v) for v in a.bg.split(",")], np.float32) if a.bg else row[2].copy()
    fg = np.abs(row - bg).max(axis=1) > a.tol
    # longest run of fg, ignoring runs that start at the frame edge
    best = 0
    x = 0
    W = len(fg)
    while x < W:
        if fg[x]:
            x2 = x
            while x2 < W and fg[x2]:
                x2 += 1
            if x2 - x > best:
                best = x2 - x
            x = x2
        else:
            x += 1
    print("%-8s head %dx%d px  w/h %.3f   shoulder row %d: widest run %d px = %.2f head widths"
          % (a.label, hw, hh, hw / max(1, hh), y, best, best / max(1, hw)))


if __name__ == "__main__":
    main()
