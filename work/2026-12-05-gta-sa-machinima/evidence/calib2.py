"""calib2.py - read calib2.tsx's 18 grey tiles back out of the render and report the roadway
response (linear Y per unit albedo) against distance.  A flat plane lit by a parallel light
must read the same value everywhere; anything else is a shading fault to name.

usage: python3 evidence/calib2.py [evidence/calib2.png]
"""
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, "evidence")
from solve_grade import srgb_to_lin  # noqa: E402
from project_sample import SHOTS, project  # noqa: E402

img = np.asarray(Image.open(sys.argv[1] if len(sys.argv) > 1 else "evidence/calib2.png").convert("RGB")).astype(float)
shot = SHOTS[0]
A = 0.5  # linear albedo of the tiles

print("tile         world (x, z)      depth    sRGB       linY    resp(Y/albedo)")
rows = []
for ix in range(6):
    for iz in range(3):
        x = -5.0 + ix * 1.2
        z = -72.0 - iz * 4.0
        (sx, sy), d = project(shot, (x, 0.006, z))
        if sx is None or not (0 <= sx < 540 and 0 <= sy < 960):
            print(f"  t{ix}-{iz}      ({x:5.2f},{z:6.1f})   OFF FRAME")
            continue
        c = img[int(sy) - 4:int(sy) + 5, int(sx) - 4:int(sx) + 5].reshape(-1, 3).mean(0)
        lin = srgb_to_lin(c)
        Y = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
        rows.append((d, Y / A))
        print(f"  t{ix}-{iz}      ({x:5.2f},{z:6.1f})  {d:6.2f}   "
              f"#{int(c[0]):02X}{int(c[1]):02X}{int(c[2]):02X}   {Y:.4f}   {Y/A:.4f}")
if rows:
    rows.sort()
    near = [r for d, r in rows if d < 14]
    far = [r for d, r in rows if d >= 14]
    print()
    print(f"near (<14 m): mean response {np.mean(near):.4f}  n={len(near)}"
          if near else "near: none")
    print(f"far  (>=14 m): mean response {np.mean(far):.4f}  n={len(far)}"
          if far else "far: none")
    if near and far:
        print(f"ratio far/near = {np.mean(far)/np.mean(near):.3f}  "
              f"(a constant-albedo flat plane under one sun must be 1.000)")
