"""PATH rebuilt without hand-typed corners: a line along the pavement, a half-circle U-turn at the
east end (radius 1.3 m, clutter-free at (69.75, 71.05)), a line down and along the car.  Straight
segments get no intermediate points (a gentle angle between long segments is a floor, not a turn),
so only the arc has any curvature.  Points are de-duplicated where the lines meet the arc."""
import io
import math
import sys

sys.path.insert(0, "/workspace/work/2026-12-06-gta-sa-corner/kit")
p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()

A = (-9.20, 68.20)            # start, by the shopfront
C = (-6.0, 69.75)             # U-turn centre, 1.3 m out from the pavement line
R = 1.3
# pavement leg: start -> arc entry (heading 0 deg east)
pav_end = (C[0], C[1] - R)
# U-turn: entry heading 0 (east), clockwise 180 deg -> exit heading 180 (west) at C + (0, +R)
arc = [(C[0] + R * math.sin(math.pi - math.pi * k / 30.0), C[1] - R * math.cos(math.pi - math.pi * k / 30.0))
       for k in range(1, 30)]
# line west from C+(0,+R) to the mouth, then a 90 deg right turn into the car's mouth
Q = (-4.62, 70.95)            # turn into the road, tangent heading 180 -> 270 (south)
R2 = 0.9
# quarter arc: centre to the left of travel at entry (south of the westbound line)
c2 = (Q[0] - R2 * math.sin(math.radians(180 - 45)) * 0, 0)
cx, cy = Q[0], Q[1] - R2      # left of westbound travel is south
q_arc = [(cx + R2 * math.cos(math.radians(90 + 90 * k / 12.0)),
          cy + R2 * math.sin(math.radians(90 + 90 * k / 12.0))) for k in range(0, 13)]
# exit of the quarter arc is at (cx - R2, cy) heading 270 (south); carry on to the seat line
tail = [(-4.62, 71.45), (-3.80, 71.52), (-3.05, 71.55), (-2.35, 71.55)]
pts = [A, pav_end] + arc + [(-C[0] + 0.0 + C[0] - 0.0 - 1.35, C[1] + R)] + q_arc[1:] + tail
# drop points closer than 5 mm to the previous one
out = [pts[0]]
for q in pts[1:]:
    if math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 0.005:
        out.append(q)
z = 0.16
lines = ["PATH = ["]
for q in out:
    lines.append("    (%.3f, %.3f, %.2f)," % (q[0], q[1], z))
lines.append("]")
i = s.index("PATH = [")
j = s.index("\n]\n", i) + 3
s = s[:i] + "\n".join(lines) + "\n" + s[j:]
io.open(p, "w").write(s)
print("\n".join(lines[:6]), "\n...", len(out), "points")
