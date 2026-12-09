"""vertical rays through car/car_body.glb at the two seat lines: every surface crossing (y).
usage: python3 evidence/cabin_rays.py   (car-local glTF: x across, y up, z along, nose +z)"""
import sys, numpy as np
sys.path.insert(0, "kit"); import glbmesh
T = np.concatenate([t["V"][t["I"]] for t in glbmesh.triangles("car/car_body.glb") if t["name"] == "car_body"])
A, B, C = T[:, 0], T[:, 1], T[:, 2]
def ys(x, z):
    o = np.array([x, -1.0, z]); d = np.array([0, 1.0, 0])
    e1, e2 = B - A, C - A; p = np.cross(d, e2); det = (e1 * p).sum(1)
    ok = np.abs(det) > 1e-12; inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    tv = o - A; u = (tv * p).sum(1) * inv; q = np.cross(tv, e1); v = (q * d).sum(1) * inv
    t = (e2 * q).sum(1) * inv; h = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
    return sorted(round(float(o[1] + tt), 3) for tt in t[h])
for x in (-0.42, 0.42):
    print("x %+.2f" % x)
    for z in np.arange(-0.8, 1.41, 0.2):
        print("   z %+.1f  crossings y %s" % (z, ys(x, z)))
