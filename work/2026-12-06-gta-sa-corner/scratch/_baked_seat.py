"""scratch/_baked_seat.py - measure the seat on the BAKED glb the film draws (media/cast/<name>_Sit0.glb).

seat_margin.py re-skins in memory; this reads the file on disk through kit/glbmesh.py, so it is the
mesh raea loads.  glb is Y-up; the exporter writes the baked mesh in the rig's world frame.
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
    for tag in ("Sit0", "Drive0"):
        p = os.path.join(ROOT, "media", "cast", "%s_%s.glb" % (who, tag))
        if not os.path.exists(p):
            print("  %-7s %-6s (no file)" % (who, tag))
            continue
        tris = glbmesh.triangles(p)
        V = np.concatenate([t["V"] for t in tris])
        names = sorted({t["name"] for t in tris})
        print("  %-7s %-6s %d parts %s  bbox y %.3f..%.3f  x %.3f..%.3f  z %.3f..%.3f"
              % (who, tag, len(tris), names[:3], V[:, 1].min(), V[:, 1].max(),
                 V[:, 0].min(), V[:, 0].max(), V[:, 2].min(), V[:, 2].max()))
