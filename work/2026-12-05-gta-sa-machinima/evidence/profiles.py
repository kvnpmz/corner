"""profiles.py - vertical and horizontal colour profiles of a frame, to find what is
actually on screen when no vision model is available.

usage: python3 evidence/profiles.py IN.png
"""
import sys
import numpy as np
from PIL import Image

img = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
H, W = img.shape[:2]


def hx(c):
    return "#" + "".join("%02X" % int(round(v)) for v in c)


print("frame", W, "x", H)
print("vertical profile at x = W/2:")
for y in range(0, H, 24):
    c = img[y, W // 2 - 10:W // 2 + 11].mean(0)
    print("  y=%4d (%5.1f%%)  %s" % (y, 100 * y / H, hx(c)))
print()
print("horizontal profile at y = 0.83H  (near foreground):")
yy = int(0.83 * H)
for x in range(0, W, 30):
    c = img[yy - 10:yy + 11, max(0, x - 5):x + 6].mean(0)
    print("  x=%4d (%5.1f%%)  %s" % (x, 100 * x / W, hx(c)))
print()
print("horizontal profile at y = 0.55H  (mid frame):")
yy = int(0.55 * H)
for x in range(0, W, 30):
    c = img[yy - 10:yy + 11, max(0, x - 5):x + 6].mean(0)
    print("  x=%4d (%5.1f%%)  %s" % (x, 100 * x / W, hx(c)))
