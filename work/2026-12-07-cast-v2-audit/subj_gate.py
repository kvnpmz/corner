"""subj_gate.py - the film's OWN G-FRAME subject measure, run on a still, plus the truth.

It imports kit/composition.py from the film tree (read only; no writes there) so the number is
the same code the gate uses, not my re-implementation of it. Then it reports the figure measured
from its own crown/sole landmarks, so the detector's error is visible.

usage: python3 subj_gate.py FRAME.png [X0 X1 Y0 Y1]
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, "/workspace/work/2026-12-06-gta-sa-corner/kit")
import composition as COMP  # noqa: E402


def landmarks(a, x0, x1, y0, y1):
    sub = a[y0:y1, x0:x1]
    lum = 0.299 * sub[..., 0] + 0.587 * sub[..., 1] + 0.114 * sub[..., 2]
    rng = sub.max(axis=2) - sub.min(axis=2)
    dark = (lum < 78) & (rng < 40)
    rr = [y for y in range(dark.shape[0]) if dark[y].sum() >= 10]
    if len(rr) < 4:
        return None
    return rr[0] + y0, rr[-1] + y0


def main():
    p = sys.argv[1]
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
    H, W = a.shape[:2]
    sh, sx, sw = COMP.subject(a)
    print("%-14s LEGS_FRAC %.3f   G-FRAME subj_h %.3f  (x %.3f, w %.3f)  -> %s"
          % (os.path.basename(p), COMP.LEGS_FRAC, sh, sx, sw,
             "PASS" if 0.22 <= sh <= 0.45 else ("FAIL" if sh > 0.01 else "no subject")))
    if len(sys.argv) >= 6:
        x0, x1, y0, y1 = (int(v) for v in sys.argv[2:6])
        lm = landmarks(a, x0, x1, y0, y1)
        if lm:
            crown, sole = lm
            fig = (sole - crown) / H
            print("               landmarks crown %d sole %d: figure %.3f of frame, head %.1f px"
                  % (crown, sole, fig, (sole - crown) / 7.0))
            print("               detector figure %.3f -> error %+.3f (%+.0f %%)"
                  % (sh, sh - fig, 100 * (sh / fig - 1)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
