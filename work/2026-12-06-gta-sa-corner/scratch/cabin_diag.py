"""diagnose the two frames where the crown column had no projected roofline."""
import json, math, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import numpy as np
import glbmesh
from _coupe import Car, project

d = json.load(open(os.path.join(ROOT, "blocking.json")))
car = Car(os.path.join(ROOT, "media", "car.glb"))
roof = glbmesh.part_triangles(os.path.join(ROOT, "media", "car.glb"), "car_roof").reshape(-1, 3)
P = glbmesh.part_triangles(os.path.join(ROOT, "media", "cast", "driver_Drive0.glb")).reshape(-1, 3)[::3]
for f in (330, 735):
    c = d["cam"][f]
    cp = d["car"][f]
    lens = d["shots"][c["shot"]]["lens"]
    yaw = cp[3] + math.pi
    ca, sa = math.cos(yaw), math.sin(yaw)
    bx, by, bz = cp[0] + 0.34, 0.0, cp[2] + 0.16
    W = np.array([(bx + p[0] * ca - p[2] * sa, by + p[1], bz - p[0] * sa - p[2] * ca) for p in P])
    pr = [project(tuple(p), c["cam"], c["target"], lens) for p in W]
    top = min(pr, key=lambda q: q[1])
    print(f, "shot", c["shot"], "cam", c["cam"], "crown px", [round(v) for v in top[:2]])
    cc, ss = math.cos(cp[3]), math.sin(cp[3])
    RW = np.array([(cp[0] + q[0] * cc + q[2] * ss, cp[1] + q[1], cp[2] - q[0] * ss + q[2] * cc)
                   for q in roof])
    rp = [project(tuple(p), c["cam"], c["target"], lens) for p in RW]
    ok = [q for q in rp if q]
    print("  roof visible pts", len(ok), "of", len(rp),
          "x", round(min(q[0] for q in ok)), round(max(q[0] for q in ok)) if ok else None,
          "y", round(min(q[1] for q in ok)) if ok else None, round(max(q[1] for q in ok)) if ok else None)
