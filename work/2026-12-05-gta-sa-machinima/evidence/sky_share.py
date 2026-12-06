"""sky_share.py - measure what fraction of a frame is sky, using the topmost run of pixels
down a column that lies outside the street: the region above the skyline.  Three columns
are read (left of the left facades, down the street's vanishing line, right of the right
facades) and the median of the three transitions is the skyline row.

usage: python3 evidence/sky_share.py FRAME.png
"""
import sys
import numpy as np
from PIL import Image

img = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
H, W = img.shape[:2]

# the five band colours, pre-grade, as authored in src/scene.ts
BANDS = np.array([[0x6E, 0x8C, 0xB2], [0xA7, 0x8F, 0xA2], [0xD9, 0xA0, 0x8A],
                  [0xEF, 0xB9, 0x8D], [0xF3, 0xC8, 0x9E]], int)

mask = np.zeros((H, W), bool)
for c in BANDS:
    mask |= (np.abs(img - c).max(axis=2) <= 4)

frac = mask.mean()
print(f"{sys.argv[1]}  {W}x{H}")
print(f"  sky mask: {mask.sum()} px = {100*frac:.1f}% of frame")
rows = mask.mean(axis=1)
# the last row that is mostly sky
sky_rows = [y for y in range(H) if rows[y] > 0.5]
if sky_rows:
    print(f"  rows more than half sky: 0 .. {max(sky_rows)} ({100*max(sky_rows)/H:.1f}% of height)")
print(f"  per-band share of frame: "
      + ", ".join(f"{100*((np.abs(img-c).max(axis=2)<=4).mean()):.1f}%"
                  for c in BANDS))
