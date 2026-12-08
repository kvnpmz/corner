"""scratch/_seatdbg.py - the anchoring arithmetic, printed step by step."""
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

fig = Figure(name="carl", height=1.82, build="average", skin="dark",
             shirt="#39434D", trousers="#2C3540", hair="#1E1611", shoe="#241F1A", seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
W = A.seated_world(A.sit_key(0.0, 0.0, 0.0))
V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
hv = fig.head_verts
print("raw    hips %.3f  soles %.3f  crown %.3f" % (
    W[R.NAMES.index("hips")][1, 3], V[:, 1].min(), V[:hv, 1].max()))
lift = A.SIT["hip_y"] - float(W[R.NAMES.index("hips")][1, 3])
V2 = V + np.array([0, lift, 0])
print("lift   %.3f -> hips %.3f  soles %.3f  crown %.3f" % (
    lift, A.SIT["hip_y"], V2[:, 1].min(), V2[:hv, 1].max()))
pan_at = A.SIT["hip_y"] - 0.27
sole = float(V2[:, 1].min())
V3 = V2 + np.array([0, pan_at - sole, 0])
print("pan    %.3f  shift %+.3f -> soles %.3f  crown %.3f  margin %+.4f" % (
    pan_at, pan_at - sole, V3[:, 1].min(), V3[:hv, 1].max(), 0.72 - V3[:hv, 1].max()))
print("head verts %d  head rest crown %.3f" % (hv, fig.V[:hv, 1].max()))
