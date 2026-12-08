"""scratch/_seatdbg4.py - the glb vs the in-memory skinned pose: where does 1.810 come from?"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import animate as A          # noqa: E402
import cast_export as CE     # noqa: E402
import glbmesh               # noqa: E402
from cast import Figure      # noqa: E402

tris = glbmesh.triangles(os.path.join(ROOT, "media", "cast", "carl_Sit0.glb"))
for t in tris:
    print("%-10s V %4d y %.3f..%.3f" % (t["material"], len(t["V"]), t["V"][:, 1].min(),
                                        t["V"][:, 1].max()))

fig = Figure(name="carl", height=1.82, build="average", skin="dark", shirt="#39434D",
             trousers="#2C3540", hair="#1E1611", shoe="#241F1A", seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
W = A.seated_world(A.sit_key(0.0, 0.0, 0.0))
V = np.asarray(CE.skin_world(prim, W), np.float64)
# glbmesh writes Y-up; the rig is Y-up already
print("memory   rows %d  y %.3f..%.3f" % (len(V), V[:, 1].min(), V[:, 1].max()))
# compare the sorted y distributions
g = np.concatenate([t["V"][:, 1] for t in tris])
for q in (0, 1, 50, 90, 99, 100):
    print("  p%-3d memory %.3f  glb %.3f" % (q, np.percentile(V[:, 1], q), np.percentile(g, q)))
