"""one closed turn into the car, no transition point: the turn is a single 120-degree arc (radius
2.0 m) from the pavement heading to the car-mouth heading, with the walk params given in file
order.  Also: choose SHOT2_START so the beats fit in 12 s (shot 2 = 360 = 12.0 s)."""
import io
import math
import re
import sys

sys.path.insert(0, "/workspace/work/2026-12-06-gta-sa-corner/kit")
p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()

head = [(-9.2, 68.2, 0.16), (-8.4, 68.45, 0.16), (-7.6, 68.72, 0.16), (-7.05, 69.02, 0.16),
        (-6.3, 69.5, 0.16), (-5.7, 69.8, 0.16)]
tail = [(-3.8, 71.55, 0.0), (-3.05, 71.58, 0.0), (-2.35, 71.55, 0.0)]
R = 2.0
p0, p1 = head[-1], tail[0]
# entry heading 20 deg (east-north-east), exit heading 140 deg (toward the car's mouth at the
# road side); normals on the LEFT of travel
n0 = (p0[0] - math.sin(math.radians(20)) * R, p0[1] + math.cos(math.radians(20)) * R)
n1 = (p1[0] - math.sin(math.radians(140)) * R, p1[1] + math.cos(math.radians(140)) * R)
c = ((n0[0] + n1[0]) / 2.0, (n0[1] + n1[1]) / 2.0)
a0 = math.atan2(p0[1] - c[1], p0[0] - c[0])
a1 = math.atan2(p1[1] - c[1], p1[0] - c[0])
d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
N = 24
arc = [(c[0] + R * math.cos(a0 + d * k / float(N)), c[1] + R * math.sin(a0 + d * k / float(N)), 0.08)
       for k in range(0, N + 1)]
pts = head + arc[1:-1] + [(-4.6, 71.3, 0.0)] + tail
lines = ["PATH = ["]
for q in pts:
    lines.append("    (%.3f, %.3f, %.2f)," % q)
lines.append("]")
i = s.index("PATH = [")
j = s.index("\n]\n", i) + 3
s = s[:i] + "\n".join(lines) + "\n" + s[j:]
io.open(p, "w").write(s)

import importlib  # noqa: E402
import blocking as B  # noqa: E402
importlib.reload(B)
L = B.path_len(B.PATH)
T = L / B.WALK_SPEED
T_HAND = 0.7 + T
T_OPEN, T_SIT, T_SHUT = T_HAND + 0.35, T_HAND + 0.55, T_HAND + 2.55
print("route %.2f m, walk %.2f s, shot 2 needs %.2f s" % (L, T, T_SHUT + 0.55))
# turn rates along the path
cum, brs = [0.0], []
for a, b in zip(B.PATH, B.PATH[1:]):
    cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
for i in range(1, len(B.PATH) - 1):
    brs.append((cum[i], math.degrees(math.atan2(B.PATH[i + 1][0] - B.PATH[i - 1][0],
                                                -(B.PATH[i + 1][1] - B.PATH[i - 1][1])))))
un = [brs[0][1]]
for c_, b_ in brs[1:]:
    un.append(un[-1] + (b_ - un[-1] + 180) % 360 - 180)
rates = [abs((un[k + 1] - un[k]) / (brs[k + 1][0] - brs[k][0])) for k in range(len(un) - 1)]
print("max turn %.0f deg/m (a 10-frame window sees %.0f deg)" % (max(rates), max(rates) * 0.45))
