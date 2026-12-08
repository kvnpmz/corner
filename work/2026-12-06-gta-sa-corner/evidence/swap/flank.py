"""west (-x) flank of the wedge body: glass (dark vertex colour) and paint extents by height.
usage: python3 evidence/swap/flank.py media/car_closed.glb"""
import sys, numpy as np
sys.path.insert(0, "kit"); import glbmesh as G
js, blob = G.read(sys.argv[1])
p = js["meshes"][js["nodes"][0]["mesh"]]["primitives"][0]
s = np.array(js["nodes"][0]["scale"])
P = G.acc(js, blob, p["attributes"]["POSITION"]).astype(float) * s
C = G.acc(js, blob, p["attributes"]["COLOR_0"]).astype(float)
C = C / (65535 if C.max() > 255 else 255 if C.max() > 1.5 else 1)
lum = C[:, :3].mean(1)
for nm, sg in (("west -x", -1), ("east +x", 1)):
    side = sg * P[:, 0] > 0.70
    g = side & (lum < 0.25)
    print(nm, "glass verts %d  y %.3f..%.3f  z %.3f..%.3f" % (g.sum(), P[g, 1].min(), P[g, 1].max(), P[g, 2].min(), P[g, 2].max()))
    for y0 in np.arange(0.35, 1.25, 0.1):
        m = side & (P[:, 1] >= y0) & (P[:, 1] < y0 + 0.1)
        if m.any():
            print("   y %.2f-%.2f  outer |x| max %.3f  dark %d/%d" % (y0, y0 + .1, np.abs(P[m, 0]).max(), (lum[m] < .25).sum(), m.sum()))
