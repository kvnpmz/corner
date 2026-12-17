import bpy, bmesh, math
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/workspace/films/ps2/corner/media/cast_sh2/marv.glb")
sh = bpy.data.objects["hero_5"]
bm = bmesh.new(); bm.from_mesh(sh.data); bm.transform(sh.matrix_world)
nf = np.load("/workspace/test/opus55_style/work/marvtex/neck_field.npz")
cx, cy = nf["center"]
print("center", cx, cy, "arm loc", [o.location[:] for o in bpy.data.objects if o.type=="ARMATURE"])
loops = []
bv = [v for v in bm.verts if v.is_boundary and v.co.z > 0.45]
for v in sorted(bv, key=lambda v: math.atan2(v.co.x - cx, -(v.co.y - cy))):
    r = math.hypot(v.co.x - cx, v.co.y - cy)
    print("th %6.1f r %.3f z %.3f  x %.3f y %.3f" % (math.degrees(math.atan2(v.co.x - cx, -(v.co.y - cy))), r, v.co.z, v.co.x, v.co.y))
