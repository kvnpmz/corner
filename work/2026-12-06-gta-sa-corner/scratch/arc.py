"""the pavement->kerb turn as one continuous 90-degree arc, so its turn rate is 1/R everywhere and
the block never has to pivot 60 deg in one stride.  Tries R = 0.8..1.6 and prints the route."""
import math
import sys

sys.path.insert(0, "/workspace/work/2026-12-06-gta-sa-corner/kit")
import blocking as B  # noqa: E402

head = [(-9.2, 68.2, 0.16), (-8.4, 68.45, 0.16), (-7.6, 68.72, 0.16), (-7.05, 69.02, 0.16),
        (-6.3, 69.5, 0.16), (-5.55, 69.85, 0.16)]
tail = [(-4.95, 70.45, 0.0), (-4.6, 70.95, 0.0), (-4.53, 71.45, 0.0), (-3.8, 71.55, 0.0),
        (-3.05, 71.58, 0.0), (-2.35, 71.55, 0.0)]
for R in (0.8, 1.0, 1.2, 1.6):
    p0, p1 = head[-1], tail[0]
    n0 = (p0[0] - math.sin(math.radians(25)) * R, p0[1] + math.cos(math.radians(25)) * R)
    n1 = (p1[0] - math.sin(math.radians(115)) * R, p1[1] + math.cos(math.radians(115)) * R)
    c = ((n0[0] + n1[0]) / 2.0, (n0[1] + n1[1]) / 2.0)
    a0 = math.atan2(p0[1] - c[1], p0[0] - c[0])
    a1 = math.atan2(p1[1] - c[1], p1[0] - c[0])
    d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    pts = [(c[0] + R * math.cos(a0 + d * k / 6.0), c[1] + R * math.sin(a0 + d * k / 6.0), 0.08)
           for k in range(0, 7)]
    path = head[:-1] + pts + tail
    S = B.spline(path, 40)
    print("R %.1f centre (%.2f, %.2f) arc from (%.2f, %.2f) to (%.2f, %.2f) len %.2f"
          % (R, c[0], c[1], p0[0], p0[1], p1[0], p1[1], B.path_len(S)))
