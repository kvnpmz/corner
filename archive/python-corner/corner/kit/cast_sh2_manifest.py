"""cast_sh2_manifest.py - measure each held/animated clip of an SH2 cast GLB, in the GLB's own (glTF, y-up)
frame at model origin, yaw 0 (the character faces +z). Prints JSON: per clip the hip joint, the head joint,
the crown (highest vertex), the sole (lowest vertex), and the clip length.
usage: blender -b --factory-startup --python kit/cast_sh2_manifest.py -- <glb> <out.json>"""
import bpy, json, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
g = lambda v: [round(v.x, 4), round(v.z, 4), round(-v.y, 4)]
out = {}
arm.animation_data_create()
for act in bpy.data.actions:
    arm.animation_data.action = act
    bpy.context.scene.frame_set(int(act.frame_range[0])); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    P = arm.pose.bones; M = arm.matrix_world
    hip = (M @ P["upperleg01.L"].head + M @ P["upperleg01.R"].head) / 2
    zs = []
    for o in meshes:
        e = o.evaluated_get(dg); me = e.to_mesh(); mw = o.matrix_world
        zs += [(mw @ v.co).z for v in me.vertices]; e.to_mesh_clear()
    nm = act.name.split("|")[-1]
    out[nm] = dict(hip=g(hip), head=g(M @ P["head"].head), crown_y=round(max(zs), 4), sole_y=round(min(zs), 4),
                   seconds=round((act.frame_range[1] - act.frame_range[0]) / 30, 3))
json.dump(out, open(a[1], "w"), indent=1)
print("MANIFEST", a[1], len(out), "clips")
