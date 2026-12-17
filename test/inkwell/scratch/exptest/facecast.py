import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, "/workspace/test/inkwell/src")
import scene as SC  # noqa: E402
import bl_util as U  # noqa: E402

scn = U.reset()
SC.build_set()
SC.lights()
SC.outside()
obs, _ = SC.load_variant("turn", "char")
for k, o in obs.items():
    o.hide_set(k.endswith("_lo"))
    o.hide_viewport = k.endswith("_lo")
dg = bpy.context.evaluated_depsgraph_get()
to_sun = -SC.SUN_DIR
print("FACECAST keys", list(obs.keys()), flush=True)
body = obs[[k for k in obs if k.endswith("body_hi")][0]]
me = body.evaluated_get(dg).to_mesh()
co = np.array([v.co[:] for v in me.vertices])
nrm = np.array([v.normal[:] for v in me.vertices])
head = (co[:, 2] > 0.68) & (co[:, 2] < 0.82) & (np.abs(co[:, 1] + 0.14) < 0.12)
facing = head & (nrm @ np.array(to_sun[:]) > 0.3)
idx = np.where(facing)[0][::max(1, facing.sum() // 12)]
print("FACECAST facing-sun head verts:", facing.sum(), flush=True)
for i in idx:
    p = Vector(co[i]) + Vector(nrm[i]) * 0.004
    hit, loc, n, fi, ob, _ = scn.ray_cast(dg, p, to_sun)
    t = (-1.15 - p.x) / to_sun.x
    w = p + to_sun * t
    print(f"FACECAST v{i} at ({p.x:+.2f},{p.y:+.2f},{p.z:.2f}) -> {('HIT ' + ob.name + f' at ({loc.x:+.2f},{loc.y:+.2f},{loc.z:.2f})') if hit else 'free'}  window y={w.y:+.2f} z={w.z:.2f}", flush=True)
