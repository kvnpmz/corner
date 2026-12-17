"""Same calibration, but inside the head-test scene: wall seen head-on by an ortho camera."""
import sys

import bpy
import numpy as np

sys.path.insert(0, "/workspace/test/inkwell/src")
import bl_util as U  # noqa: E402
import headtest as H  # noqa: E402
from bake import bake_object  # noqa: E402

D = "/workspace/test/inkwell/scratch/exptest/"
for spec in (0.3, 0.0):
    scn, obs = H.scene()
    H.show(obs, {"body_hi", "eyes_hi", "cloth_hi", "wall"})
    wall = obs["wall"]
    bsdf = wall.active_material.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Specular IOR Level"].default_value = spec
    cam = U.camera((0, -2.0, 0.9), (0, 0.75, 0.9), lens=50)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 3.0
    U.cycles(scn, samples=64, w=150, h=120, denoise=False)
    scn.render.image_settings.file_format = "OPEN_EXR"
    scn.render.filepath = D + f"c2_live_{spec}"
    bpy.ops.render.render(write_still=True)
    bake_object(wall, 128, D + f"c2_bake_{spec}.exr", 64)
    live = np.array(bpy.data.images.load(D + f"c2_live_{spec}.exr").pixels[:]).reshape(120, 150, 4)[..., :3]
    bake = np.array(bpy.data.images.load(D + f"c2_bake_{spec}.exr").pixels[:]).reshape(128, 128, 4)[..., :3]
    # Both images are bottom-up; ortho 3.0 wide covers the 3.0 x 2.4 wall exactly.
    for fx, fy in ((0.5, 0.5), (0.15, 0.8), (0.85, 0.8), (0.85, 0.2)):
        lv = live[int(fy * 119), int(fx * 149)]
        bk = bake[int(fy * 127), int(fx * 127)] * np.array([0.55, 0.42, 0.30])
        print(f"CALIB2 spec={spec} at ({fx},{fy}) live {lv.round(3)} bake*alb {bk.round(3)} ratio {(lv.mean() / bk.mean()):.2f}", flush=True)
