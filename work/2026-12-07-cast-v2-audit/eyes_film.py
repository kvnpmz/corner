"""eyes_film.py - the painted eye as it lands in the DELIVERED frame.

The preview (kit/preview.py) is flat-shaded and cannot speak for the film. This measures the
eye in decoded master frames: the eye row band, its brightest pixel against the skin around it,
and how many pixels the sclera occupies.

Box is a tight band round the eyes only, in master pixel coordinates, printed so it can be
checked against a crop.
"""
import sys

import numpy as np
from PIL import Image


def run(p, box, label):
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
    x0, y0, x1, y1 = box
    s = a[y0:y1, x0:x1]
    lum = 0.299 * s[..., 0] + 0.587 * s[..., 1] + 0.114 * s[..., 2]
    # skin reference: the cheek, 20 px below the eye band, same columns
    cheek = a[y1 + 6:y1 + 22, x0:x1]
    cl = 0.299 * cheek[..., 0] + 0.587 * cheek[..., 1] + 0.114 * cheek[..., 2]
    sk = np.median(cl)
    v = lum.ravel()
    print("  %-12s eye band %dx%d  skin L %5.1f  eye max %5.1f  ratio %.2f  "
          "px > 1.5x skin: %d (%.1f%% of band)"
          % (label, x1 - x0, y1 - y0, sk, v.max(), v.max() / max(1.0, sk),
             int((v > 1.5 * sk).sum()), 100.0 * (v > 1.5 * sk).mean()))


print("the drawn eye in decoded master frames (box = x0,y0,x1,y1 round both eyes):")
run("/workspace/work/2026-12-07-cast-v2-audit/mf/m360.png", (352, 512, 400, 528), "film360")
run("/workspace/work/2026-12-07-cast-v2-audit/mf/m539.png", (498, 518, 546, 534), "film539")
run("/workspace/work/2026-12-07-cast-v2-audit/ref_shot01.png", (250, 290, 450, 330), "refstyle01")
