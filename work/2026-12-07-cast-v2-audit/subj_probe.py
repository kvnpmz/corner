"""subj_probe.py - how close G-FRAME is to its floor, and what moves it.

G-FRAME's subject height is measured by kit/composition.py as (denim block height) / LEGS_FRAC
with LEGS_FRAC = 0.473 declared from the mesh.  That makes the gate a function of the CAST, not
only of the camera: change the shirt hem, the trouser colour, or the shading on the legs and the
number moves without a single frame changing composition.

This prints, for a frame: the denim block the detector finds, the figure height that implies, and
the head that implies - plus the same figure measured from its own crown and sole landmarks, so
the gap between "what the gate sees" and "what is in the frame" is a number.

usage: python3 subj_probe.py FRAME.png [X0 X1] [Y0 Y1]
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, "/workspace/work/2026-12-06-gta-sa-corner/kit")


def denim_mask(rgb):
    a = rgb
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    mx = a.max(axis=2)
    mn = a.min(axis=2)
    sat = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    return (b >= r - 4) & (b > g - 2) & (lum > 55) & (lum < 152) & (sat > 0.04) & (sat < 0.32)


def main():
    p = sys.argv[1]
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
    H, W = a.shape[:2]
    m = denim_mask(a)
    ys = np.nonzero(m.any(axis=1))[0]
    # rows with a meaningful denim run (>= 8 px), so a stray pixel cannot set the extent
    rows = [y for y in ys if m[y].sum() >= 8]
    if not rows:
        print("%s: no denim" % os.path.basename(p))
        return 1
    block = rows[-1] - rows[0] + 1
    frac = block / H
    fig = frac / 0.473
    head = fig / 7.0
    print("%-14s %dx%d  denim block y %d..%d = %d px (%.3f of frame)  share %.4f"
          % (os.path.basename(p), W, H, rows[0], rows[-1], block, frac, m.mean()))
    print("               G-FRAME subject = %.3f   (floor 0.22, ceiling 0.45, margin %+.3f)"
          % (fig, fig - 0.22))
    print("               implied figure %.0f px, head %.1f px (%.1f %% of frame)"
          % (fig * H, head * H, 100 * head))
    # the same figure from its own landmarks, if the user gave a search window
    if len(sys.argv) >= 5:
        x0, x1 = int(sys.argv[2]), int(sys.argv[3])
        y0, y1 = int(sys.argv[4]), int(sys.argv[5])
        sub = a[y0:y1, x0:x1]
        lum = 0.299 * sub[..., 0] + 0.587 * sub[..., 1] + 0.114 * sub[..., 2]
        rng = sub.max(axis=2) - sub.min(axis=2)
        dark = (lum < 78) & (rng < 40)
        rr = [y for y in range(dark.shape[0]) if dark[y].sum() >= 10]
        if len(rr) > 3:
            crown, sole = rr[0] + y0, rr[-1] + y0
            print("               landmarks: crown %d sole %d = %d px -> subject %.3f, head %.1f px"
                  % (crown, sole, sole - crown, (sole - crown) / H, (sole - crown) / 7.0))
            print("               the gate under-reads the figure by %.0f px (%.0f %%)"
                  % ((sole - crown) - fig * H, 100 * ((sole - crown) / (fig * H) - 1)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
