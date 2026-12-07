import sys

import numpy as np
from PIL import Image

p = sys.argv[1]
x0, x1 = int(sys.argv[2]), int(sys.argv[3])
y0, y1 = int(sys.argv[4]), int(sys.argv[5])
a = np.asarray(Image.open(p).convert("RGB")).astype(float)
lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
for y in range(y0, y1, 2):
    segrgb = a[y, x0:x1]
    mx = segrgb.max(axis=1)
    mn = segrgb.min(axis=1)
    sat = (mx - mn) / np.maximum(mx, 1)
    seg = lum[y, x0:x1]
    figure = (seg < 195) & (sat < 0.60)
    xs = np.nonzero(figure)[0]
    print(y, (x0 + xs.min()) if len(xs) else "-", (x0 + xs.max()) if len(xs) else "-",
          int(figure.sum()), "%.0f" % seg.min())
