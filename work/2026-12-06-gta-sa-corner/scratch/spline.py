"""the block walks on a spline through PATH with out-of-corner smoothing, so the bearing he reads
and the bearing he travels are the same curve; newtons are traced for a frame of 30."""
import io
import math
import sys

sys.path.insert(0, "/workspace/work/2026-12-06-gta-sa-corner/kit")
import blocking as B  # noqa: E402

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()


def sub(old, new):
    global s
    assert s.count(old) == 1, (old[:70], s.count(old))
    s = s.replace(old, new)


sub("def path_len(path):", '''def spline(pts, n=40):
    """a centripetal Catmull-Rom through pts: the route as a curve, so the step he walks and the
    bearing he faces come from one surface (a polyline's corners made the block turn early)."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            q = []
            for d in range(2):
                q.append(0.5 * ((2 * p1[d]) + (-p0[d] + p2[d]) * t +
                                (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * t2 +
                                (-p0[d] + 3 * p1[d] - 3 * p2[d] + p3[d]) * t3))
            out.append((q[0], q[1], p1[2]))
    out.append(pts[-1])
    return out


def path_len(path):''')


def path_point_linear(path, p):
    segs, total = [], 0.0
    for a, b in zip(path, path[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        segs.append((a, b, d))
        total += d
    s_ = max(0.0, min(1.0, p)) * total
    for a, b, d in segs:
        if s_ <= d or (a, b, d) == segs[-1]:
            k = 0.0 if d == 0 else s_ / d
            return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2])
        s_ -= d
    return path[-1]


sub("            sit = 0.0\n            if T_OPEN", "            ROUTE = spline(PATH)\n"
    "            sit = 0.0\n            if T_OPEN")
sub("                pos = path_point(PATH, (t - 0.7) / WALK_T)",
    "                pos = path_point_linear(ROUTE, (t - 0.7) / WALK_T)")
sub("                a5 = path_point(PATH, max(0.0, (t - 0.7) / WALK_T - 0.02))\n"
    "                b5 = path_point(PATH, min(1.0, (t - 0.7) / WALK_T + 0.15))",
    "                a5 = path_point_linear(ROUTE, max(0.0, (t - 0.7) / WALK_T - 0.02))\n"
    "                b5 = path_point_linear(ROUTE, min(1.0, (t - 0.7) / WALK_T + 0.15))")
sub("                a5 = path_point(PATH, max(0.0, u - 0.02))",
    "                a5 = path_point_linear(ROUTE, max(0.0, u - 0.02))")
io.open(p, "w").write(s)

# WALK_T is the spline's length now
s = io.open(p).read()
import importlib  # noqa: E402
importlib.reload(B)
L = B.path_len(B.spline(B.PATH))
T = L / (0.500 * 30.0 / 22.0)
s = io.open(p).read()
import re  # noqa: E402
s = re.sub(r"WALK_T = [0-9.]+", "WALK_T = %.3f" % T, s, count=1)
io.open(p, "w").write(s)
print("spline route %.2f m, WALK_T %.2f s" % (L, T))
