"""Locate the hero's head in one frame: print a coarse ASCII map of skin pixels, so a crop box
can be chosen from numbers instead of guessed.
"""
import sys

import numpy as np
from PIL import Image

p = sys.argv[1]
a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
h, w = a.shape[:2]
r, g, b = a[..., 0], a[..., 1], a[..., 2]
lum = 0.299 * r + 0.587 * g + 0.114 * b
skin = (r > g) & (g > b) & (r - b > 25) & (lum > 50) & (lum < 235)
step = 16
print("frame %dx%d, skin share %.4f" % (w, h, skin.mean()))
for y in range(0, h, step):
    row = []
    for x in range(0, w, step):
        blk = skin[y:y + step, x:x + step]
        s = blk.mean()
        row.append("#" if s > 0.45 else ("+" if s > 0.15 else "."))
    print("%4d %s" % (y, "".join(row)))
