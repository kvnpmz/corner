"""Where on the body atlas is the neck skin, and where on the cloth atlas is the neckline?"""
import bpy, bmesh
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/workspace/films/ps2/corner/media/cast_sh2/marv.glb")
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
names = [b.name for b in arm.data.bones]
neck = next((b for b in arm.data.bones if "neck" in b.name.lower()), None)
print("neck bone", neck.name if neck else None)
nz = (arm.matrix_world @ neck.head_local).z if neck else 1.5
print("neck z", nz)
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    imgs = []
    for s in o.material_slots:
        if s.material and s.material.node_tree:
            imgs += [n.image.name for n in s.material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
    me = o.data
    uv = me.uv_layers.active
    if uv is None:
        continue
    zs = [(o.matrix_world @ v.co).z for v in me.vertices]
    print(o.name, imgs, "verts", len(me.vertices), "z range %.3f %.3f" % (min(zs), max(zs)))
    # loops near neck height band
    us = []
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            z = (o.matrix_world @ me.vertices[vi].co).z
            if nz - 0.06 < z < nz + 0.04:
                co = o.matrix_world @ me.vertices[vi].co
                us.append((round(uv.data[li].uv.x, 3), round(uv.data[li].uv.y, 3), round(co.x, 3), round(co.y, 3), round(z, 3)))
    us = sorted(set(us))
    print("  neck-band loops", len(us))
    for u in us[:: max(1, len(us) // 25)]:
        print("   ", u)
