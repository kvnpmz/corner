"""Find the flattest 9x9 patch nearest a target colour inside a box (to place a sample honestly)."""
import sys
import numpy as np
from PIL import Image

img = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
x0, y0, x1, y1 = [int(v) for v in sys.argv[2:6]]
tgt = np.array([int(sys.argv[6][i:i + 2], 16) for i in (0, 2, 4)], dtype=float)
best = None
for y in range(y0 + 5, y1 - 5, 2):
    for x in range(x0 + 5, x1 - 5, 2):
        p = img[y - 4:y + 5, x - 4:x + 5].reshape(-1, 3)
        m = p.mean(axis=0)
        s = p.std(axis=0).mean()
        if s > 1.2:
            continue
        d = np.linalg.norm(m - tgt)
        if best is None or d < best[0]:
            best = (d, s, x, y, m)
if best:
    d, s, x, y, m = best
    print("best flat patch at (%d,%d)  #%02X%02X%02X  sd %.2f  rgb-dist %.1f" % (x, y, *m.astype(int), s, d))
else:
    print("no patch under sd 1.2")
