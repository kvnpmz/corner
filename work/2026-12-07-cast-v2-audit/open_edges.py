"""open_edges.py - where the 48 open edges in the assembled cast actually are.

An open edge is a triangle edge used once. cast.py closes the head and the hair, so the expected
open edges are the rings that are MEANT to meet another part (collar, wrist, ankle). This prints
them by part and by height, so "48 open edges" becomes a location instead of a number.
"""
import collections
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit"))
import cast as C

fig = C.Figure(name="carl", height=1.82, build="average", skin="dark",
               shirt="#C8C4B8", trousers="#38495E", hair="#1E1611", shoe="#241F1A", seed=3)
fig.assemble()
V, F = fig.V, fig.F
ids = {}
key = np.round(V, 5)
idmap = np.zeros(len(V), np.int64)
for i, p in enumerate(key):
    idmap[i] = ids.setdefault((p[0], p[1], p[2]), len(ids))
edges = collections.Counter()
tri_of = {}
for ti, tri in enumerate(F):
    a, b, c = idmap[tri[0]], idmap[tri[1]], idmap[tri[2]]
    for e in ((a, b), (b, c), (c, a)):
        k = tuple(sorted(e))
        edges[k] += 1
        tri_of.setdefault(k, ti)
op = [k for k, n in edges.items() if n != 2]
print("open edges %d of %d" % (len(op), len(edges)))
# report by y band, since a collar edge and a wrist edge are at different heights
ys = []
for (a, b) in op:
    ys.append(0.5 * (V[np.where(idmap == a)[0][0], 1] + V[np.where(idmap == b)[0][0], 1]))
ys = np.array(ys)
for lo, hi, nm in ((0.0, 0.08, "ankle/sole"), (0.44, 0.56, "wrist+hem"),
                   (0.77, 0.85, "collar/shoulder"), (0.0, 99, "all")):
    if nm == "all":
        sel = np.ones(len(ys), bool)
    else:
        sel = (ys >= lo * fig.h) & (ys <= hi * fig.h) if nm != "ankle/sole" else (ys <= hi * fig.h)
    print("  %-18s %3d edges  y %.3f..%.3f m" % (nm, int(sel.sum()),
          (ys[sel].min() if sel.any() else 0), (ys[sel].max() if sel.any() else 0)))
# nearest-part attribution
print()
bounds = []
off = 0
for i, (pv, pf, puv, k) in enumerate(fig.parts):
    bounds.append((off, off + len(pv), i))
    off += len(pv)
names = ("head", "ear.L", "ear.R", "torso", "hips", "arm.L", "palm.L", "fingers.L", "thumb.L",
         "arm.R", "palm.R", "fingers.R", "thumb.R", "leg.L", "foot.L", "leg.R", "foot.R", "hair")
cnt = collections.Counter()
for ti in range(len(F)):
    tri = F[ti]
    a, b, c = idmap[tri[0]], idmap[tri[1]], idmap[tri[2]]
    for e in ((a, b), (b, c), (c, a)):
        if edges[tuple(sorted(e))] != 2:
            v0 = tri[0]
            for (lo, hi, i) in bounds:
                if lo <= v0 < hi:
                    cnt[names[i]] += 1
                    break
for nm, n in cnt.most_common():
    print("  %-10s %3d open edge-uses" % (nm, n))
