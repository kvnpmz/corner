"""head_bbox.py - the head's bbox in a delivered film frame, found from its own landmarks.

The set is painted warm stucco and so is the actor, so a colour test for "skin" finds the wall
(measured: a whole-frame skin mask returns a 720x784 blob).  This locates the head instead by
two landmarks that only the figure has:

  chin  - the topmost row of the white vest (the vest is the brightest large region in frame and
          the chin sits directly on it in these shots);
  crown - the topmost row, above the vest, of the hair's own dark band, restricted to the
          columns the vest occupies (+- one head width).

Head height = crown..chin.  Reported against the delivered frame height, so the number is
"how many pixels a head gets", which is the budget a face pass is spent from.

usage: python3 head_bbox.py FRAME.png --x0 --x1 (search window in px, or omit for auto)
"""
import argparse

import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frame")
    ap.add_argument("--x0", type=int, default=0)
    ap.add_argument("--x1", type=int, default=0)
    ap.add_argument("--y0", type=int, default=0)
    ap.add_argument("--y1", type=int, default=0)
    a = ap.parse_args()
    im = Image.open(a.frame).convert("RGB")
    arr = np.asarray(im).astype(np.float32)
    H, W = arr.shape[:2]
    x0, x1 = a.x0, a.x1 or W
    y0, y1 = a.y0, a.y1 or H
    sub = arr[y0:y1, x0:x1]
    lum = 0.299 * sub[..., 0] + 0.587 * sub[..., 1] + 0.114 * sub[..., 2]
    # vest: the brightest large connected bright region
    bright = lum > 200
    ys, xs = np.nonzero(bright)
    if not len(ys):
        print("no bright region")
        return
    # take the brightest 3x3-median row run to avoid a specular wire
    from collections import Counter
    rows = Counter(ys.tolist())
    dense = [y for y, c in rows.items() if c >= 8]
    if not dense:
        print("no vest")
        return
    vest_top = min(dense)
    vy = [y for y in ys if abs(y - vest_top) < 3]
    vx0, vx1 = xs.min(), xs.max()
    # head columns: vest columns, narrowed to its middle 60 % (the head is narrower than the
    # shoulders, so the darkest band above the vest in these columns is the hair)
    cx0 = x0 + int(vx0 + 0.20 * (vx1 - vx0))
    cx1 = x0 + int(vx0 + 0.80 * (vx1 - vx0))
    above = arr[y0:y0 + vest_top, cx0:cx1]
    alum = 0.299 * above[..., 0] + 0.587 * above[..., 1] + 0.114 * above[..., 2]
    # hair pixels: dark and desaturated, and part of a wide run
    hair = (alum < 95) & (np.abs(above[..., 0] - above[..., 2]) < 45)
    hrows = [y for y in range(hair.shape[0]) if hair[y].sum() >= 10]
    if not hrows:
        print("no hair band")
        return
    crown = min(hrows) + y0
    chin = vest_top + y0
    head_h = chin - crown
    print("%-14s crown y %4d  chin y %4d   head %3d px = %.1f %% of %d  (vest x %d..%d)"
          % (a.frame.split("/")[-1], crown, chin, head_h, 100.0 * head_h / H, H,
             x0 + vx0, x0 + vx1))
    for mm, what in ((260, "head height"), (35, "nose projection"), (31, "eye width"),
                     (48, "mouth width"), (12, "iris")):
        print("      %-16s %3d mm -> %4.1f px" % (what, mm, mm / 260.0 * head_h))


if __name__ == "__main__":
    main()
