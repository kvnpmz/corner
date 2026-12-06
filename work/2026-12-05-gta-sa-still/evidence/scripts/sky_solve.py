import math
import sys
sys.path.insert(0, "evidence/scripts")
from cam_math import project

CAM = (0.25, 1.75, 2.7)
YAW, PITCH, FOV = 11.0, -4.0, 70.0


def row_at(y, z, cam=CAM):
    p = project((0.0, y, z), cam, YAW, PITCH, FOV, 800, 600)
    return p[1] if p else None


def solve(y_row, z):
    lo, hi = -50.0, 900.0
    for _ in range(60):
        mid = (lo + hi) / 2
        r = row_at(mid, z)
        if r is None:
            lo = mid
            continue
        # higher y -> smaller row (higher on screen)
        if r > y_row:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


for z in (-317.3, -327.3, -337.3):
    print("z=%.1f  row .44 -> y=%.2f   .50 -> %.2f   .56 -> %.2f" % (z, solve(0.44, z), solve(0.50, z), solve(0.56, z)))
print("horizon row:", 0.5 - math.tan(math.radians(PITCH)) / (2 * math.tan(math.radians(FOV / 2))))
