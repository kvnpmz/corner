"""scratch/_baked_seat2.py - where is the HEAD in the baked seat, and does the whole figure move?

Reads media/cast/<name>_Sit0.glb (the mesh the film draws).  Prints the bbox of the five material
parts (skin/shirt/trousers/hair/shoe), so head (skin+hair top), knee (trousers front) and sole
(skin/shoe bottom) are separable, then the crown above the seat pan under two anchorings.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import glbmesh  # noqa: E402

PAN, ROOF = 0.24, 0.72

for who in ("carl", "driver"):
    p = os.path.join(ROOT, "media", "cast", "%s_Sit0.glb" % who)
    if not os.path.exists(p):
        continue
    tris = glbmesh.triangles(p)
    print("== %s_Sit0.glb" % who)
    by = {}
    for t in tris:
        by.setdefault(t["material"], []).append(t["V"])
    for m, vs in sorted(by.items()):
        V = np.concatenate(vs)
        print("   %-10s y %.3f..%.3f  z %.3f..%.3f  x %.3f..%.3f"
              % (m, V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max(),
                 V[:, 0].min(), V[:, 0].max()))
