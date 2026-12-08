"""_wbug.py - rebuild the figure with the project's own cast module and compare the weights it
computes (fig.W, fig.J) with the JOINTS_0/WEIGHTS_0 actually written into the glb."""
import sys, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import glb
import cast as castmod

actor = dict(name="carl", height=1.82, build="average", skin="dark",
             shirt="#39434D", trousers="#2C3540", hair="#1E1611", shoe="#241F1A", seed=3)
fig = castmod.Figure(**actor) if hasattr(castmod.Figure, "__init__") else None
fig.build_rig()
fig.assemble()
W, J = fig.W, fig.J
print("fig.W %s fig.J %s   (n verts = %d, %d bones)" % (W.shape, J.shape, len(fig.V), len(W.T)))
names = [b[0] for b in castmod.BONES]

# what the project's own weights say
per_bone = W.sum(axis=0)
print("\nfigure's own weight mass per bone:")
for k, nm in enumerate(names):
    print("  %-12s %8.1f  (%5.2f%%)" % (nm, per_bone[k], 100 * per_bone[k] / per_bone.sum()))
print("  bones with any weight: %d of %d" % (int((per_bone > 0).sum()), len(names)))

# what the glb has
js, b = glb.read(os.path.join(ROOT, "media", "cast", "carl.glb"))
sk = js["skins"][0]
jnames = [js["nodes"][j].get("name") for j in sk["joints"]]
gm = np.zeros(len(jnames))
for prim in js["meshes"][0]["primitives"]:
    Ji = glb.accessor(js, b, prim["attributes"]["JOINTS_0"]).astype(np.int64)
    Wt = glb.accessor(js, b, prim["attributes"]["WEIGHTS_0"]).astype(np.float64)
    for s in range(4):
        nz = Wt[:, s] > 0
        gm += np.bincount(Ji[nz, s], Wt[nz, s], minlength=len(jnames))
print("\nglb's JOINT_0 weight mass per joint:")
for k, nm in enumerate(jnames):
    print("  %-12s %8.1f  (%5.2f%%)" % (nm, gm[k], 100 * gm[k] / gm.sum()))

# reproduce the exporter's take_along_axis step to see whether it is the cause
print("\nreproducing cast_export_local.py's slot pick:")
print("  order = argsort(-W, 1)[:, :2]  (column indices of the two strongest bones)")
print("  j0    = take_along_axis(J, order, 1)")
order = np.argsort(-W, axis=1)[:, :2]
j0 = np.take_along_axis(J, order, 1)
w0 = np.take_along_axis(W, order, 1)
print("  columns chosen            :", np.bincount(order[:, 0], minlength=len(names)).tolist())
print("  joint indices they yield  :", np.bincount(j0[:, 0], minlength=len(names)).tolist())
print("  (= bone 0 '%s' whenever the nearest bone's column index is not 0 or 1)"
      % names[0])
print("\n  verts whose slot-0 joint index is right: %d / %d"
      % (int((j0[:, 0] == order[:, 0]).sum()), len(j0)))
