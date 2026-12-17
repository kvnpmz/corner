import sys

import numpy as np

src = sys.argv[1]
out = sys.argv[2]
sys.path.insert(0, src)
import scene
from model import Mesh

times = [0.0, 0.4, 1.0, 1.234, 2.17, 3.33, 4.97]
d = {}
for i, t in enumerate(times):
    a = scene.action(t)
    m = Mesh(compact=True)
    scene.character(m, t, a)
    for k, v in m.pack().items():
        d[f"char_{i}_{k}"] = v
    m2 = Mesh()
    scene.snow(m2, t)
    for k, v in m2.pack().items():
        d[f"snow_{i}_{k}"] = v
    m3 = Mesh()
    with m3.at(a["cup"], a["cr"]):
        scene.mug(m3, a["tilt"], 0.5)
    for k, v in m3.pack().items():
        d[f"mug_{i}_{k}"] = v
np.savez(out, **d)
print("dumped", len(d))
