"""interpen.py - do the parts actually intersect each other, and by how much.

Kit/cast.py assembles separate shells and relies on them overlapping where they should (the arm
inside the chest, the trouser ring inside the shirt). Where a shell overlaps one it should MISS,
the render shows a hard black patch: the surface is inside another solid, so the visible face is
a back face in shadow.

Method: for each pair that should be disjoint, find vertices of A that lie inside B's convex-ish
hull in the horizontal plane at the same height, approximated by "inside B's ring at that y" (the
rings are star-shaped about their centre, which every loft here is). Report the deepest
penetration in mm.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit"))
import cast as C

fig = C.Figure(name="carl", height=1.82, build="average", skin="dark",
               shirt="#C8C4B8", trousers="#38495E", hair="#1E1611", shoe="#241F1A", seed=3)
H = fig.h
names = ("head", "ear.L", "ear.R", "torso", "hips", "arm.L", "palm.L", "fingers.L", "thumb.L",
         "arm.R", "palm.R", "fingers.R", "thumb.R", "leg.L", "foot.L", "leg.R", "foot.R", "hair")
P = {nm: fig.parts[i][0] for i, nm in enumerate(names)}


def ring_at(V, y, tol=0.01):
    s = V[np.abs(V[:, 1] - y) < tol]
    return s


def inside_depth(A, B):
    """For each vertex of A, how far inside B's local radius at that height.  B is assumed to be
    a loft about a vertical axis through the mean of its ring; the radius is measured in the
    2-D (x, z) plane, so this is a radial test, exact for a circular ring and conservative for
    an elliptical one."""
    cx = 0.5 * (B[:, 0].min() + B[:, 0].max())
    worst = 0.0
    where = None
    for p in A:
        s = ring_at(B, p[1], 0.012)
        if len(s) < 6:
            continue
        r = np.hypot(s[:, 0] - cx, s[:, 2] - 0.5 * (s[:, 2].min() + s[:, 2].max()))
        rmax = r.max() if len(r) else 0
        d = np.hypot(p[0] - cx, p[2] - 0.5 * (s[:, 2].min() + s[:, 2].max()))
        if d < rmax:
            depth = rmax - d
            if depth > worst:
                worst, where = depth, p
    return worst, where


pairs = [("palm.R", "leg.R"), ("fingers.R", "leg.R"), ("thumb.R", "leg.R"),
         ("palm.L", "leg.L"), ("fingers.L", "leg.L"),
         ("arm.R", "torso"), ("arm.L", "torso"),
         ("palm.R", "hips"), ("fingers.R", "hips"),
         ("head", "hair")]
print("penetration of one part into another (mm; > 0 means A is inside B):")
for a, b in pairs:
    d, where = inside_depth(P[a], P[b])
    tag = ""
    if d > 0.003 and b in ("leg.R", "leg.L", "hips"):
        tag = "   <-- should be disjoint"
    print("  %-10s into %-7s %5.1f mm%s" % (a, b, d * 1000, tag))

# and the hand's height against the thigh's widest point, which is what makes the overlap happen
print()
f = P["fingers.R"]
l = P["leg.R"]
print("fingers.R y %.3f..%.3f m; leg.R widest at y %.3f m (half-width %.3f m)"
      % (f[:, 1].min(), f[:, 1].max(), l[np.argmax(l[:, 0]), 1], l[:, 0].max()))
print("fingers.R |x| %.3f..%.3f m; leg.R |x| max %.3f m  -> overlap %.1f mm"
      % (np.abs(f[:, 0]).min(), np.abs(f[:, 0]).max(), l[:, 0].max(),
         max(0.0, (l[:, 0].max() - np.abs(f[:, 0]).min()) * 1000)))
