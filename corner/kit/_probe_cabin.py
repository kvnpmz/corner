"""scratch probe: what the in-shot C2 check needs, measured rather than assumed."""
import json, math, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import numpy as np
import glbmesh
from _coupe import Car, project
import blocking

d = json.load(open(os.path.join(ROOT, "blocking.json")))
car = Car(os.path.join(ROOT, "library", "car.glb"))
print("roof_under", car.roof_under, car.roof_src, "lo", car.lo, "hi", car.hi)
roof = glbmesh.part_triangles(os.path.join(ROOT, "library", "car.glb"), "car_roof").reshape(-1, 3)
print("roof pts", len(roof), "x", roof[:, 0].min(), roof[:, 0].max(), "z", roof[:, 2].min(), roof[:, 2].max())
print("glass_x", car.glass_x)
import animate as A, cast_rig as R, cast_export as E
P = A.sit_key("Drive") if hasattr(A, "sit_key") else None
w = R.fk(P)
print("hip world", w[R.hip] if hasattr(R, "hip") else "?")
for f in range(330, 900, 30):
    c = d["cam"][f]
    if not c.get("car_visible"):
        continue
    cp = d["car"][f]
    p = d["man"][f] if isinstance(d["man"], list) else None
    print(f, "shot", c["shot"], "cam", c["cam"], "car", cp[0], cp[2], "man", (p or {}).get("pos") if p else d["man"].get(str(f)))
    if f > 700:
        break
print("SEAT", blocking.SEAT, "CAR_PARK", blocking.CAR_PARK)
