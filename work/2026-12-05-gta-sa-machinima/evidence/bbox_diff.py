"""bbox_diff.py - exact on-screen bounding box of the cast, by differencing two renders of
the same frame: one with the man and the car, one with neither.  Nothing else in the set
draws those pixels, so every differing pixel belongs to a character or a car.

usage: python3 evidence/bbox_diff.py WITH.png WITHOUT.png LABEL
"""
import sys
import numpy as np
from PIL import Image

a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
b = np.asarray(Image.open(sys.argv[2]).convert("RGB")).astype(int)
label = sys.argv[3] if len(sys.argv) > 3 else ""
H, W = a.shape[:2]
d = np.abs(a - b).max(axis=2)
mask = d > 6
ys, xs = np.where(mask)
print(f"{label}: {W}x{H}")
if not len(xs):
    print("  cast: NOT FOUND")
    raise SystemExit
print(f"  cast bbox x {xs.min()}..{xs.max()} (w {xs.max()-xs.min()+1} px,"
      f" {100*xs.min()/W:.1f}%..{100*xs.max()/W:.1f}%)")
print(f"           y {ys.min()}..{ys.max()} (h {ys.max()-ys.min()+1} px ="
      f" {100*(ys.max()-ys.min()+1)/H:.1f}% of frame height)")
print(f"           {len(xs)} differing px")
# split the two subjects by column: the man is left of the car in shot 1 and 2
cols = np.zeros(W, bool)
cols[xs] = True
runs, cur = [], None
for x in range(W):
    if cols[x] and cur is None:
        cur = x
    elif not cols[x] and cur is not None:
        runs.append((cur, x - 1))
        cur = None
if cur is not None:
    runs.append((cur, W - 1))
runs = [r for r in runs if r[1] - r[0] >= 3]
print("  column runs:", runs)
for i, (x0, x1) in enumerate(runs):
    m = mask[:, x0:x1 + 1]
    yy, _ = np.where(m)
    if len(yy):
        print(f"    run {i}: x {x0}..{x1} (w {x1-x0+1}), y {yy.min()}..{yy.max()}"
              f" (h {yy.max()-yy.min()+1} px = {100*(yy.max()-yy.min()+1)/H:.1f}%)")
