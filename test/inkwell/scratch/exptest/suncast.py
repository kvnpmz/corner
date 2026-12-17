"""Which object blocks the sun? Cast rays from back-wall points toward the sun."""
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, "/workspace/test/inkwell/src")
import scene as SC  # noqa: E402
import bl_util as U  # noqa: E402

scn = U.reset()
SC.build_set()
SC.lights()
card = SC.outside()
SC.load_variant("down", "char")
dg = bpy.context.evaluated_depsgraph_get()
to_sun = -SC.SUN_DIR
print("SUNCAST card visible_shadow:", card.visible_shadow, flush=True)
for x in (-0.3, -0.1, 0.1, 0.3, 0.6, 0.9):
    for z in (0.3, 0.6, 0.9, 1.2):
        p = Vector((x, 1.04, z))
        hit, loc, nrm, idx, ob, _ = scn.ray_cast(dg, p + to_sun * 0.002, to_sun)
        # where the ray crosses the window plane x = -1.15
        t = (-1.15 - p.x) / to_sun.x
        w = p + to_sun * t
        print(f"SUNCAST wall ({x:+.1f},{z:.1f}) -> {'HIT ' + ob.name if hit else 'free'}"
              f"{'' if not hit else f' at ({loc.x:+.2f},{loc.y:+.2f},{loc.z:+.2f})'}  window-plane crossing y={w.y:+.2f} z={w.z:.2f}", flush=True)
