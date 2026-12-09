"""count red-ish and bright/white-ish vertex colours at each end of car_body. usage: python3 red_ends.py X.glb"""
import sys, numpy as np
sys.path.insert(0, "kit")
import glbmesh as G
js, blob = G.read(sys.argv[1])
p = js["meshes"][js["nodes"][0]["mesh"]]["primitives"][0]
P = G.acc(js, blob, p["attributes"]["POSITION"]).astype(float)
C = G.acc(js, blob, p["attributes"]["COLOR_0"]).astype(float)
if C.max() > 1.5: C = C / (65535 if C.max() > 255 else 255)
r, g, b = C[:, 0], C[:, 1], C[:, 2]
red = (r > 0.35) & (r > 2.5 * g) & (r > 2.5 * b)
bright = (r > 0.6) & (g > 0.6) & (b > 0.5)
for nm, m in (("red", red), ("bright", bright)):
    z = P[m, 2]
    print(nm, "n=%d" % m.sum(), "z<-1.8: %d" % (z < -1.8).sum(), "z>+1.8: %d" % (z > 1.8).sum())
