"""Calibrate Cycles light-only DIFFUSE bake against a live render: grey plane, one light."""
import sys

import bpy
import numpy as np

sys.path.insert(0, "/workspace/test/inkwell/src")
import bl_util as U  # noqa: E402
from bake import bake_object  # noqa: E402


def setup(kind):
    scn = U.reset()
    bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0, 0, 0))
    pl = bpy.context.object
    m = U.principled("grey", None, color=(0.5, 0.5, 0.5, 1), rough=0.9, spec=0.0)
    U.assign(pl, m)
    U.world_color((0, 0, 0), 0.0)
    if kind == "sun":
        li = bpy.data.lights.new("L", "SUN")
        li.energy = 3.0
        ob = bpy.data.objects.new("L", li)
        scn.collection.objects.link(ob)
    else:
        U.area_light("L", (0, 0, 1.5), (0, 0, 0), size=1.0, energy=100, color=(1, 1, 1))
    U.camera((0, 0, 3.0), (0, 0, 0), lens=50)
    U.cycles(scn, samples=64, w=64, h=64, denoise=False)
    return scn, pl


for kind in ("sun", "area"):
    scn, pl = setup(kind)
    U.render(f"/workspace/test/inkwell/scratch/exptest/calib_{kind}.exr")
    scn.render.image_settings.file_format = "OPEN_EXR"
    scn.render.filepath = f"/workspace/test/inkwell/scratch/exptest/calib_{kind}_live"
    bpy.ops.render.render(write_still=True)
    bake_object(pl, 64, f"/workspace/test/inkwell/scratch/exptest/calib_{kind}_bake.exr", 64)
    img = bpy.data.images.load(f"/workspace/test/inkwell/scratch/exptest/calib_{kind}_bake.exr")
    px = np.array(img.pixels[:]).reshape(64, 64, 4)
    print("CALIB", kind, "bake centre", px[28:36, 28:36, :3].mean((0, 1)).round(4), flush=True)
    rd = bpy.data.images.load(f"/workspace/test/inkwell/scratch/exptest/calib_{kind}_live.exr")
    px = np.array(rd.pixels[:]).reshape(64, 64, 4)
    print("CALIB", kind, "live centre", px[28:36, 28:36, :3].mean((0, 1)).round(4), flush=True)
