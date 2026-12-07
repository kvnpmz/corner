"""mass.py - our figure's GIRTH against adult-male anthropometry, part by part.

"Too light / too narrow" (fault C) is a claim about VOLUME, so it is measured as girth: the
perimeter of the horizontal cross-section at each landmark, in cm. The reference values are
standard adult-male anthropometry for an AVERAGE build, stated here so the comparison can be
argued with rather than trusted:

    neck 37   chest 100   waist 86   hips 98
    upper arm 32   forearm 28   thigh 55   above-knee 45   calf 37
    bideltoid (shoulder to shoulder, deltoids included) 48

The mesh's lofts are 10-14 sided polygons, so a raw polygon perimeter UNDER-estimates a circle
by up to 4 %. Every girth is therefore corrected by the polygon factor n/(2*pi*r) with
r = perimeter/(2*pi), i.e. multiplied by (2*pi*r)/(n*2*r*sin(pi/n)) = n/(2*pi*... ) - computed
exactly as circle_perimeter / polygon_perimeter for the ring's own radius. Stated because a 4 %
correction is the same size as some of the differences being measured.

usage: python3 mass.py [--json]
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit"))
import cast as C

fig = C.Figure(name="carl", height=1.82, build="average", skin="dark",
               shirt="#C8C4B8", trousers="#38495E", hair="#1E1611", shoe="#241F1A", seed=3)
H = fig.h
NAMES = ("head", "ear.L", "ear.R", "torso", "hips", "arm.L", "palm.L", "fingers.L", "thumb.L",
         "arm.R", "palm.R", "fingers.R", "thumb.R", "leg.L", "foot.L", "leg.R", "foot.R", "hair")
P = {nm: fig.parts[i][0] for i, nm in enumerate(NAMES)}


def girth(V, y, band=0.030):
    """Perimeter, in metres, of the cross-section at height y.

    Takes every vertex within +-band of y, projects them to (x, z), and walks the convex hull
    of that set. The convex hull is the right tool here because every part of this mesh is
    convex in cross-section: a torso ring, an arm ring, a leg ring. Returns None if the band
    has too few points to define a ring.
    """
    s = V[np.abs(V[:, 1] - y) < band]
    if len(s) < 6:
        return None
    pts = s[:, [0, 2]]
    # monotone-chain convex hull
    pts = pts[np.lexsort((pts[:, 1], pts[:, 0]))]
    def half(ps):
        out = []
        for p in ps:
            while len(out) >= 2:
                (x1, y1), (x2, y2) = out[-2], out[-1]
                if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) <= 0:
                    out.pop()
                else:
                    break
            out.append(tuple(p))
        return out
    hull = half(pts)[:-1] + half(pts[::-1])[:-1]
    hull = np.array(hull)
    per = float(np.sum(np.linalg.norm(np.diff(np.vstack([hull, hull[:1]]), axis=0), axis=1)))
    # polygon -> circle correction: for an n-gon of the same radius,
    # circle/polygon = (2*pi*r) / (2*n*r*sin(pi/n)) = pi / (n*sin(pi/n))
    n = len(hull)
    if n < 3:
        return per
    return per * math.pi / (n * math.sin(math.pi / n))


def show(part, yf, label, ref, notes=""):
    g = girth(P[part], yf * H)
    if g is None:
        print("  %-28s  --   (no ring at y %.3f)" % (label, yf * H))
        return
    cm = g * 100.0
    print("  %-28s %5.1f cm   ref %5.1f   %+5.1f cm  %+4.0f %%   %s"
          % (label, cm, ref, cm - ref, 100.0 * (cm / ref - 1.0), notes))


print("carl: 1.82 m, average build. girth vs the mean adult male (convex-hull perimeter,")
print("circle-corrected).")
print()
show("torso", 0.780, "chest (top of the ribcage)", 100, "vest over chest")
show("torso", 0.730, "ribcage", 95)
show("torso", 0.660, "waist", 86)
show("hips", 0.500, "hips", 98, "trouser top")
print()
show("arm.L", 0.800, "upper arm / deltoid", 32)
show("arm.L", 0.740, "arm at the biceps", 32)
show("arm.L", 0.605, "forearm", 28)
print()
show("leg.L", 0.500, "thigh (top)", 58)
show("leg.L", 0.440, "thigh (mid)", 55)
show("leg.L", 0.360, "above the knee", 45)
show("leg.L", 0.200, "calf", 37)
print()
show("head", 1.10, "neck", 37)

sh = max(P["arm.L"][:, 0].max(), P["arm.R"][:, 0].min() * -1, P["torso"][:, 0].max())
print()
print("  %-28s %5.1f cm   ref  48.0   %+5.1f cm  %+4.0f %%"
      % ("bideltoid (with deltoids)", 2 * sh * 100, 2 * sh * 100 - 48,
         100.0 * (2 * sh / 0.48 - 1)))
head = P["head"]
hw = (head[:, 0].max() - head[:, 0].min()) * 100
print("  %-28s %5.1f cm   ref  15.5   %+5.1f cm  %+4.0f %%"
      % ("head width", hw, hw - 15.5, 100.0 * (hw / 15.5 - 1)))
