"""flatness.py - is the face's flatness in the PAINT or in the LIGHT?

A flat-shaded low-poly face lit by one sun still shows a lit side and a shadow side if the sun
is off-axis; the split is a property of the light, and no atlas change produces it. So:

  across   = mean luminance of the left half vs the right half of the head box (a vertical split)
  down     = mean luminance of the top third vs the bottom third (a horizontal split)
  range    = p95 - p05 over the head box

If a reference face has across ~ +25 and ours has across ~ 0, the sun is not reaching ours and
the fix is lighting/pose, not paint. If both are ~ the same, the difference is in the paint.

Boxes exclude hair: the top 22 % of the box is dropped, and the outermost 12 % of columns, so a
hair cap and a background edge cannot manufacture a gradient.
"""
import sys

import numpy as np
from PIL import Image


def run(p, box, label):
    a = np.asarray(Image.open(p).convert("RGB").crop(box)).astype(np.float32)
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    h, w = lum.shape
    core = lum[int(0.24 * h):, int(0.12 * w):int(0.88 * w)]
    ch, cw = core.shape
    left = core[:, : cw // 2].mean()
    right = core[:, cw // 2:].mean()
    top = core[: ch // 3].mean()
    bot = core[2 * ch // 3:].mean()
    v = core.ravel()
    print("  %-12s across(L-R) %+6.1f   down(top-bot) %+6.1f   p05 %5.1f p95 %5.1f  range %5.1f"
          % (label, left - right, top - bot, np.percentile(v, 5), np.percentile(v, 95),
             np.percentile(v, 95) - np.percentile(v, 5)))


print("head-box value structure, hair and edges excluded:")
run("/workspace/work/2026-12-07-cast-v2-audit/ref_shot01.png", (188, 140, 508, 480), "refstyle01")
run("/workspace/work/2026-12-06-gta-sa-corner/stills/q_face.png", (166, 138, 334, 302), "ours q_face")
run("/workspace/work/2026-12-07-cast-v2-audit/mf/m360.png", (336, 497, 428, 585), "ours film360")
run("/workspace/work/2026-12-07-cast-v2-audit/mf/m539.png", (492, 505, 570, 583), "ours film539")
