"""scratch/_seatdbg3.py - the seated pose, per bone: owned box top and centroid (Y-up, -z fwd)."""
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
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
W = A.seated_world(A.sit_key(0.0, 0.0, 0.0))
V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
print("hips joint %.3f  spine joint %.3f  head joint %.3f  crown-joint %.3f" % (
    W[R.NAMES.index("hips")][1, 3], W[R.NAMES.index("spine")][1, 3],
    W[R.NAMES.index("head")][1, 3], W[R.NAMES.index("head")][1, 3] + R.CROWN))
for i, nm in enumerate(names):
    sel = own == i
    if not sel.any():
        continue
    print("  %-11s n %4d  y %+.3f..%+.3f  z %+.3f..%+.3f  cen y %+.3f"
          % (nm, sel.sum(), V[sel, 1].min(), V[sel, 1].max(), V[sel, 2].min(), V[sel, 2].max(),
             V[sel, 1].mean()))
