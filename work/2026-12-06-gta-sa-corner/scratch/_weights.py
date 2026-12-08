
import sys, numpy as np
sys.path.insert(0, "kit")
import glb
js, b = glb.read("media/cast/carl.glb")
prim = js["meshes"][0]["primitives"][0]
print("primitives:", len(js["meshes"][0]["primitives"]))
for pi, prim in enumerate(js["meshes"][0]["primitives"]):
    J = glb.accessor(js, b, prim["attributes"]["JOINTS_0"])
    W = glb.accessor(js, b, prim["attributes"]["WEIGHTS_0"]).astype(float)
    print("prim", pi, "verts", len(J), "mat", prim.get("material"))
    print("   JOINTS hist:", {int(k): int(v) for k, v in zip(*np.unique(J, return_counts=True))})
    print("   weights rowsum min/max: %.4f %.4f ; sum(W[:,1]) = %.3f of %d verts" % (W.sum(1).min(), W.sum(1).max(), W[:,1].sum(), len(W)))
    print("   per-joint weight mass:", {int(j): round(float(W[np.where(J==j)[0]].sum()),2) for j in np.unique(J)})
