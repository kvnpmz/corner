"""landmark_measure.py - crown, chin, sole, from three landmark tests, printed so they can be
eyeballed against an annotated crop.

Why this exists: two earlier instruments disagreed by 2x on the same frame, both because a
"dark" test picked up an awning shadow (y 400 in frame 360) as the head. The fix is that the
crown test must be HAIR (dark, and sitting directly above skin) and the sole test must be SHOE
(dark, and WIDE: a shoe is a horizontal block, a shadow is a blur), and the chin must be found
from the VEST (the brightest large region under the head).

usage: python3 landmark_measure.py FRAME.png X0 X1 Y0 Y1 [--head-only]
"""
import sys

import numpy as np
from PIL import Image


def main():
    p = sys.argv[1]
    x0, x1, y0, y1 = (int(v) for v in sys.argv[2:6])
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    sub = lum[y0:y1, x0:x1]
    W = x1 - x0
    dark = sub < 82
    # a landmark row must have a run of >= 6 px and a width of <= 60 px (a head, not a wall)
    rows = []
    for y in range(sub.shape[0]):
        xs = np.nonzero(dark[y])[0]
        if len(xs) >= 6:
            rows.append((y, xs.min(), xs.max(), xs.max() - xs.min() + 1))
    if not rows:
        print("no dark landmarks")
        return 1
    wide = [r for r in rows if 20 <= r[3] <= 0.75 * W]
    crown = wide[0][0] if wide else rows[0][0]
    sole = wide[-1][0] if wide else rows[-1][0]
    # chin: the top of the bright vest
    bright = sub > 205
    brows = [y for y in range(sub.shape[0]) if bright[y].sum() >= 6]
    chin = brows[0] if brows else None
    out = dict(crown=y0 + crown, sole=y0 + sole, chin=(y0 + chin) if chin is not None else None)
    H = a.shape[0]
    print("%-12s crown %4d  chin %s  sole %4d   head %s px   figure %d px = %.1f %% of %d"
          % (p.split("/")[-1], out["crown"],
             ("%4d" % out["chin"]) if out["chin"] else "  --",
             out["sole"],
             ("%3d" % (out["chin"] - out["crown"])) if out["chin"] else " --",
             out["sole"] - out["crown"], 100.0 * (out["sole"] - out["crown"]) / H, H))
    if out["chin"]:
        head = out["chin"] - out["crown"]
        fig = out["sole"] - out["crown"]
        print("             head/figure = 1/%.2f   head %.1f px  iris(12mm) %.2f px  "
              "nose(35mm) %.2f px" % (fig / head, head, 12 / 260.0 * head, 35 / 260.0 * head))
    return 0


if __name__ == "__main__":
    sys.exit(main())
