"""Why are live renders ~2.5-3x brighter than light-only bake x albedo? Render small probes."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, "/workspace/test/inkwell/src")
import bl_util as U  # noqa: E402
import headtest as H  # noqa: E402

OUT = Path("/workspace/test/inkwell/scratch/exptest")
for tag, exp, den in (("e0_den", 0.0, True), ("em15_den", -1.5, True), ("em15_noden", -1.5, False)):
    scn, obs = H.scene()
    U.cycles(scn, samples=16, w=180, h=320, denoise=den)
    scn.view_settings.exposure = exp
    H.show(obs, {"body_hi", "eyes_hi", "cloth_hi", "wall"})
    print("PROBE", tag, "scene", scn.name, "ctx scene", bpy.context.scene.name, "exposure", scn.view_settings.exposure,
          "ctx exposure", bpy.context.scene.view_settings.exposure, flush=True)
    U.render(OUT / f"{tag}.png")
    lights = [(o.name, o.data.type, o.data.energy, o.visible_diffuse if hasattr(o, "visible_diffuse") else None)
              for o in bpy.context.scene.objects if o.type == "LIGHT"]
    print("PROBE lights", lights, flush=True)
