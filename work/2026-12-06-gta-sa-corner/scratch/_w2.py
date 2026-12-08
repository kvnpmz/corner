
import sys, numpy as np
sys.path.insert(0, "kit")
import glb
js, b = glb.read("media/cast/carl.glb")
J = js["skins"][0]["joints"]
print("joints:", [js["nodes"][j].get("name") for j in J])
tot = np.zeros(len(J))
for pi, prim in enumerate(js["meshes"][0]["primitives"]):
    Ji = glb.accessor(js, b, prim["attributes"]["JOINTS_0"]).astype(int)
    W = glb.accessor(js, b, prim["attributes"]["WEIGHTS_0"]).astype(float)
    n = len(Ji)
    print("\nprim", pi, "ma", prim["material"], "verts", n)
    # per-slot summary
    for s in range(4):
        w = W[:, s]
        print("   slot %d: nz=%d (%.1f%%) mass=%.1f mean(of nz)=%.2f" % (s, (w>0).sum(), 100*(w>0).mean(), w.sum(), w[w>0].mean() if (w>0).any() else 0))
    for j in range(len(J)):
        m = (W * (Ji == j)).sum()
        tot[j] += m
print("\nper-joint total vertex weight (all prims):")
for j in range(len(J)):
    print("  %-12s %10.1f" % (js["nodes"][J[j]].get("name"), tot[j]))
print("  TOTAL %.1f" % tot.sum())
