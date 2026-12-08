"""print per-node bbox, materials, node hierarchy for a car glb. usage: python3 measure_car.py X.glb"""
import sys, json, numpy as np
sys.path.insert(0, "kit")
import glbmesh as G
p = sys.argv[1]
js, blob = G.read(p)
print("nodes:")
for i, n in enumerate(js["nodes"]):
    print(" ", i, n.get("name"), {k: n[k] for k in ("translation", "rotation", "scale", "children", "mesh") if k in n})
print("materials:", [m.get("name") for m in js.get("materials", [])])
for t in G.triangles(p):
    V = t["V"][t["I"]].reshape(-1, 3)
    print("%-26s %-18s tris %5d  x %+.3f..%+.3f  y %+.3f..%+.3f  z %+.3f..%+.3f" % (
        t["name"], t["material"], len(t["I"]), *[v for a in range(3) for v in (V[:, a].min(), V[:, a].max())]))
A = G.part_triangles(p).reshape(-1, 3)
print("ALL x %+.3f..%+.3f y %+.3f..%+.3f z %+.3f..%+.3f" % tuple(v for a in range(3) for v in (A[:, a].min(), A[:, a].max())))
