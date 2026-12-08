"""scratch/_seatdbg2.py - the highest posed corner, and which rest vertex/bone it came from."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import animate as A          # noqa: E402
import cast_export as CE     # noqa: E402
import cast_rig as R         # noqa: E402
from cast import Figure      # noqa: E402

fig = Figure(name="carl", height=1.82, build="average", skin="dark", shirt="#39434D",
             trousers="#2C3540", hair="#1E1611", shoe="#241F1A", seed=3)
fig.assemble()
own = np.argmax(fig.W, axis=1)
names = [b[0] for b in R.BONES]
P = np.asarray(fig.V)
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
print("P rows %d (V rows %d)  head_verts %d" % (len(P), len(fig.V), fig.head_verts))
W0 = R.fk({b: (0, 0, 0) for b in names})
W1 = A.seated_world(A.sit_key(0.0, 0.0, 0.0))
for lbl, W in (("rest", W0), ("sit", W1)):
    V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
    i = int(np.argmax(V[:, 1]))
    r = int(np.argmin(np.linalg.norm(P - V[i], axis=1)))
    print("%-4s highest corner y %.3f  rest vertex y %.3f  owner %s  (%s)"
          % (lbl, V[i, 1], P[r, 1], names[own[r]],
             "head region" if r < fig.head_verts else "not head"))
