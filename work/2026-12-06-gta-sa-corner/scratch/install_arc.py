"""install the R=1.2 corner arc in PATH, drop the heading lag, recompute WALK_T and the beats."""
import io
import math
import re
import sys

sys.path.insert(0, "/workspace/work/2026-12-06-gta-sa-corner/kit")
p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()

R = 1.2
head = [(-9.2, 68.2, 0.16), (-8.4, 68.45, 0.16), (-7.6, 68.72, 0.16), (-7.05, 69.02, 0.16),
        (-6.3, 69.5, 0.16), (-5.55, 69.85, 0.16)]
tail = [(-4.95, 70.45, 0.0), (-4.6, 70.95, 0.0), (-4.53, 71.45, 0.0), (-3.8, 71.55, 0.0),
        (-3.05, 71.58, 0.0), (-2.35, 71.55, 0.0)]
p0, p1 = head[-1], tail[0]
n0 = (p0[0] - math.sin(math.radians(25)) * R, p0[1] + math.cos(math.radians(25)) * R)
n1 = (p1[0] - math.sin(math.radians(115)) * R, p1[1] + math.cos(math.radians(115)) * R)
c = ((n0[0] + n1[0]) / 2.0, (n0[1] + n1[1]) / 2.0)
a0 = math.atan2(p0[1] - c[1], p0[0] - c[0])
a1 = math.atan2(p1[1] - c[1], p1[0] - c[0])
d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
arcpts = [(c[0] + R * math.cos(a0 + d * k / 6.0), c[1] + R * math.sin(a0 + d * k / 6.0), 0.08)
          for k in range(1, 6)]
lines = ["PATH = ["]
for q in head:
    lines.append("    (%.3f, %.3f, %.2f)," % q)
for q in arcpts:
    lines.append("    (%.3f, %.3f, 0.08),          # the kerb corner, radius %.1f m - one arc" % (q[0], q[1], R))
for q in tail:
    lines.append("    (%.3f, %.3f, %.2f)," % q)
lines.append("]")
i = s.index("PATH = [")
j = s.index("\n]\n", i) + 3
s = s[:i] + "\n".join(lines) + "\n" + s[j:]

# heading: no lag - the arc's turn rate is 1/R (75 deg/m) and the 0.17 s window already smooths
s = re.sub(r"                uu = \(t - 0\.7\) / WALK_T\n                lag = 0\.9 / PATH_L\n"
           r"                a5 = path_point_linear\(ROUTE, max\(0\.0, uu - lag - 0\.02\)\)\n"
           r"                b5 = path_point_linear\(ROUTE, max\(0\.0, min\(1\.0, uu - lag \+ 0\.15\)\)\)",
           "                uu = (t - 0.7) / WALK_T\n"
           "                a5 = path_point_linear(ROUTE, max(0.0, uu - 0.02))\n"
           "                b5 = path_point_linear(ROUTE, max(0.0, min(1.0, uu + 0.15)))", s)
io.open(p, "w").write(s)

# WALK_T from the new route
import importlib  # noqa: E402
import blocking as B  # noqa: E402
importlib.reload(B)
L = B.path_len(B.spline(B.PATH))
T = L / (0.500 * 30.0 / 22.0)
T_HAND = 0.7 + T
T_OPEN, T_SIT, T_SHUT = T_HAND + 0.35, T_HAND + 0.55, T_HAND + 2.55
s = io.open(p).read()
s = re.sub(r"WALK_T = [0-9.]+", "WALK_T = %.3f" % T, s, count=1)
s = re.sub(r"T_HAND, T_OPEN, T_SIT, T_SHUT = [0-9., ]+",
           "T_HAND, T_OPEN, T_SIT, T_SHUT = %.2f, %.2f, %.2f, %.2f" % (T_HAND, T_OPEN, T_SIT, T_SHUT),
           s, count=1)
io.open(p, "w").write(s)
print("route %.2f m, WALK_T %.2f, beats %.2f %.2f %.2f %.2f" % (L, T, T_HAND, T_OPEN, T_SIT, T_SHUT))
