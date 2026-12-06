"""Find where a hue lives in the frame: box sweeps of pixels matching a channel rule."""
import sys
import numpy as np
from PIL import Image

img = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
rule = sys.argv[2]  # e.g. "green" | "warm"
if rule == "green":
    m = (img[..., 1] - img[..., 0] > 12) & (img[..., 1] - img[..., 2] > 20)
elif rule == "warm":
    m = (img[..., 0] - img[..., 2] > 55) & (img[..., 0] > 130)
ys, xs = np.nonzero(m)
print("count", len(xs))
if len(xs):
    print("bbox x %d..%d  y %d..%d" % (xs.min(), xs.max(), ys.min(), ys.max()))
    # coarse clusters by 100 px cells
    from collections import Counter
    c = Counter((x // 100 * 100, y // 100 * 100) for x, y in zip(xs, ys))
    for (cx, cy), n in c.most_common(8):
        print("  cell %4d,%4d  %5d px" % (cx, cy, n))
