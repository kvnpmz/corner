import sys

import numpy as np

src = sys.argv[1]
out = sys.argv[2]
sys.path.insert(0, src)
import scene
from model import Mesh

d = {}
times = [0.0, 0.4, 1.0, 1.234, 2.17, 3.33, 4.97]
for i in range(1, 12):
    pos = [(0.5 * (i % 4) - 0.75), 0.17 * (i // 4), -0.25 * (i // 4)]
    for j, t in enumerate(times):
        ti = (t + 0.47 * i) % 5
        actor = Mesh(compact=True)
        with actor.at(pos):
            scene.character(actor, ti, scene.action(ti))
        for k, v in actor.pack().items():
            d[f"a{i}_{j}_{k}"] = v
np.savez(out, **d)
print("dumped", len(d))
