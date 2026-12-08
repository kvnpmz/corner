"""install the corner as a 26-point polyline into PATH; drop the spline from the walk so the turn
rate is exactly what the points say.  Then recompute WALK_T and the beats at WALK_SPEED."""
import io
import math
import re
import sys

sys.path.insert(0, "/workspace/work/2026-12-06-gta-sa-corner/kit")
p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()

head = [(-9.2, 68.2, 0.16), (-8.4, 68.45, 0.16), (-7.6, 68.72, 0.16), (-7.05, 69.02, 0.16),
        (-6.3, 69.5, 0.16), (-5.55, 69.85, 0.16)]
p0, p1, R = (-5.55, 69.85), (-4.95, 70.45), 1.2
n0 = (p0[0] - math.sin(math.radians(25)) * R, p0[1] + math.cos(math.radians(25)) * R)
n1 = (p1[0] - math.sin(math.radians(115)) * R, p1[1] + math.cos(math.radians(115)) * R)
c = ((n0[0] + n1[0]) / 2.0, (n0[1] + n1[1]) / 2.0)
a0 = math.atan2(p0[1] - c[1], p0[0] - c[0])
a1 = math.atan2(p1[1] - c[1], p1[0] - c[0])
d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
N = 26
arc = [(c[0] + R * math.cos(a0 + d * k / float(N)), c[1] + R * math.sin(a0 + d * k / float(N)), 0.08)
       for k in range(1, N)]
tail = [(-4.95, 70.45, 0.0), (-4.6, 70.95, 0.0), (-4.53, 71.45, 0.0), (-3.8, 71.55, 0.0),
        (-3.05, 71.58, 0.0), (-2.35, 71.55, 0.0)]
lines = ["PATH = ["]
for q in head + arc + tail:
    lines.append("    (%.3f, %.3f, %.2f)," % q)
lines.append("]")
i = s.index("PATH = [")
j = s.index("\n]\n", i) + 3
s = s[:i] + "\n".join(lines) + "\n" + s[j:]

# the walk reads the path directly (no spline), and so does the heading window
s = s.replace("ROUTE = spline(PATH)", "ROUTE = PATH", 1)
s = s.replace("WALK_SPEED = 1.364", "WALK_SPEED = 1.364", 1)
if "WALK_SPEED =" not in s:
    s = s.replace("WALK_FRAMES = 22.0", "WALK_SPEED = 1.364              # B3's measured speed\nWALK_FRAMES = 22.0", 1)
s = re.sub(r"it = max\(0\.0, t - 0\.7\)(?: \* \([^)]*\))? if si == 1 else 0\.0",
           "it = max(0.0, t - 0.7) * (WALK_SPEED / (0.500 * 30.0 / 22.0)) if si == 1 else 0.0", s)
io.open(p, "w").write(s)

import importlib  # noqa: E402
import blocking as B  # noqa: E402
importlib.reload(B)
L = B.path_len(B.PATH)
T = L / B.WALK_SPEED
T_HAND = 0.7 + T
T_OPEN, T_SIT, T_SHUT = T_HAND + 0.35, T_HAND + 0.55, T_HAND + 2.55
first_shut = 0.7 + T + 0.35 + 0.55 + 2.0
s = io.open(p).read()
s = re.sub(r"WALK_T = [^\n]*", "WALK_T = path_len(PATH) / WALK_SPEED", s, count=1)
s = re.sub(r"T_HAND, T_OPEN, T_SIT, T_SHUT = [^\n]*",
           "T_HAND, T_OPEN, T_SIT, T_SHUT = %.2f, %.2f, %.2f, %.2f" % (T_HAND, T_OPEN, T_SIT, T_SHUT),
           s, count=1)
io.open(p, "w").write(s)
print("route %.2f m, walk %.2f s -> shot 2 needs %.2f s; ends %.2f, car moves at 16.7 s"
      % (L, T, T_SHUT + 0.4, T_SHUT + 0.4))
