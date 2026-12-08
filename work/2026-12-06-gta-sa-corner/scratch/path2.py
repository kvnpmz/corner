"""PATH, geometric rather than traced-looking: two straight legs (pavement east, then along the
car north) joined by ONE 90-degree arc of radius 1.5 m at the pavement/road corner.  Straight
legs carry no intermediate points, so the only curvature is the arc (1/R = 67 deg/m; over a 10-frame
window, 0.45 m, that is ~30 deg - under the 45 the gate allows).  The arc's centre is on the
inside (west) of the corner, as a street's kerb is: the turn curves right onto the road."""
import io
import math
import sys

sys.path.insert(0, "/workspace/work/2026-12-06-gta-sa-corner/kit")
p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()

A = (-9.20, 68.20)                       # start, by the shopfront
M = (-4.62, 69.75)                       # the corner point: pavement -> road
E = (-2.35, 71.55)                       # the seat line
R = 1.5
# entry heading 0 deg (east); exit heading 90 deg (north).  Centre west and north of M.
cx, cy = M[0] + R, M[1] - R   # centre east+north of M: arc starts at M going east, ends north of the centre
arc = [(cx + R * math.cos(math.radians(90 * k / 20.0)),
        cy + R * math.sin(math.radians(90 * k / 20.0))) for k in range(0, 21)]
# arc[0] = (cx, cy-R) = M on the east-going leg; arc[-1] = (cx+R, cy) = on the north-going leg
pts = [A, M] + arc[1:] + [E]
out = [pts[0]]
for q in pts[1:]:
    if math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 0.005:
        out.append(q)
lines = ["PATH = [   # start -> corner arc (R %.1f) -> along the car" % R]
for q in out:
    lines.append("    (%.3f, %.3f, 0.16)," % q)
lines.append("]")
i = s.index("PATH = [")
j = s.index("\n]\n", i) + 3
s = s[:i] + "\n".join(lines) + "\n" + s[j:]
io.open(p, "w").write(s)
print("PATH: %d points, %.2f m head, arc R %.1f" % (len(out), math.hypot(M[0] - A[0], M[1] - A[1]), R))
