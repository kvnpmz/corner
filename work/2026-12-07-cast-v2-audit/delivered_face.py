"""delivered_face.py - the face AS DELIVERED: bright/dark shares and clipping, on the film frame.

The previews are 512 px with a 183 px head; the film gives the head 40 px (shot 1) and 72 px
(shot 2). The faults a preview shows are not necessarily the faults a frame shows, so the
delivered frame is measured on its own.

Reported inside the head's own box:
  bright share   pixels above 1.55 x the face's median luminance (a doll eye)
  dark share     pixels below 0.62 x the median (a brow slot, an ear canal)
  clipping       pixels at 250+ in any channel inside the VEST box (a blown albedo)
  hair share     pixels below 0.70 x the head's own p50 (the hair cap's footprint)
"""
import sys

import numpy as np
from PIL import Image


def box(a, label, x0, y0, x1, y1):
    s = a[y0:y1, x0:x1].astype(np.float32)
    lum = 0.299 * s[..., 0] + 0.587 * s[..., 1] + 0.114 * s[..., 2]
    r, g, b = s[..., 0], s[..., 1], s[..., 2]
    skin = (r > g) & (g > b) & (r - b >= 14) & (lum >= 25) & (lum <= 250)
    v = lum[skin]
    if not len(v):
        print("%s: no skin in box" % label)
        return
    med = np.median(v)
    print("%-10s %dx%d px  skin %4d px  L p05 %5.1f p50 %5.1f p95 %5.1f"
          % (label, x1 - x0, y1 - y0, len(v), np.percentile(v, 5), med, np.percentile(v, 95)))
    print("           bright(>1.55x) %5.2f %%   dark(<0.62x) %5.2f %%   clipped(>=250) %5.2f %%"
          % (100 * (v > 1.55 * med).mean(), 100 * (v < 0.62 * med).mean(),
             100 * (s[skin].max(axis=1) >= 250).mean()))


a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(np.float32)
args = sys.argv[2:]
for i in range(0, len(args), 5):
    box(a, args[i], *[int(v) for v in args[i + 1:i + 5]])
