import numpy as np
from PIL import Image
import sys

img = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(np.float64)
row0, row1 = int(sys.argv[2]), int(sys.argv[3])
sky = np.array(eval(sys.argv[4])) if len(sys.argv) > 4 else np.array([92.0, 143.0, 196.0])

band = img[row0:row1]
mask = (np.abs(band - sky).sum(axis=2) > 24)
cols = mask.any(axis=0)

runs = []
start = None
for x, on in enumerate(cols):
    if on and start is None:
        start = x
    if not on and start is not None:
        if x - start > 8:
            runs.append((start, x))
        start = None
if start is not None:
    runs.append((start, len(cols)))

for a, b in runs:
    sel = band[:, a:b][mask[:, a:b]]
    if len(sel) < 50:
        continue
    c = sel.mean(axis=0)
    lin = np.where(c / 255 <= 0.04045, c / 255 / 12.92, ((c / 255 + 0.055) / 1.055) ** 2.4)
    print("x %3d-%3d  n=%6d  sRGB %3d %3d %3d  lin %.4f" % (a, b, len(sel), c[0], c[1], c[2], lin.mean()))
