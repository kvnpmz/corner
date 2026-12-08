
import sys, os
import numpy as np
sys.path.insert(0, "kit")
import glb, cast as castmod
fig = castmod.Figure(name="carl", height=1.82, build="average", skin="dark",
        shirt="#39434D", trousers="#2C3540", hair="#1E1611", shoe="#241F1A", seed=3)
fig.build_rig(); fig.assemble()
print("fig verts", len(fig.V))
print("bincount fig.J[:,0] (nearest bone):", np.bincount(fig.J[:,0], minlength=20).tolist())
print("bincount fig.J[:,1] (second bone) :", np.bincount(fig.J[:,1], minlength=20).tolist())
print("top bone by W:", int(np.argmax(fig.W.sum(0))), fig.W.sum(0).round(1).tolist())

js,b = glb.read("media/cast/carl.glb")
J0all=[]; W0all=[]
for prim in js["meshes"][0]["primitives"]:
    J0all.append(glb.accessor(js,b,prim["attributes"]["JOINTS_0"]))
    W0all.append(glb.accessor(js,b,prim["attributes"]["WEIGHTS_0"]))
J = np.concatenate(J0all); W = np.concatenate(W0all)
print("glb verts", len(J))
for s in range(2):
    print("slot %d JOINTS hist:"%s, np.bincount(J[:,s], minlength=20).tolist())
    print("slot %d weight mass per joint:"%s, [round(float(W[J[:,s]==k, s].sum()),1) for k in range(20)])
print("weight sums slot0/slot1 mean:", round(float(W[:,0].mean()),3), round(float(W[:,1].mean()),3))
