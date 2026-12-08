# blender -b -P car/probe_flank.py -- media/car_closed.glb : wall crossings through the west door area
import bpy, sys, mathutils
from mathutils.bvhtree import BVHTree
src = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ob = bpy.data.objects["car_body"]
dg = bpy.context.evaluated_depsgraph_get()
me = ob.evaluated_get(dg).to_mesh()
mw = ob.matrix_world
verts = [mw @ v.co for v in me.vertices]
bvh = BVHTree.FromPolygons(verts, [p.vertices for p in me.polygons])
print("color attrs", [a.name for a in me.color_attributes], "scale", tuple(ob.scale))
for y in (0.5, 0.7, 0.9, 1.1):
    for z in (-0.4, 0.0, 0.3):
        o = mathutils.Vector((-1.5, -z, y)); d = mathutils.Vector((1, 0, 0)); xs = []  # glTF (x,y,z) -> blender (x,-z,y)
        while True:
            hit = bvh.ray_cast(o, d, 3.0)
            if hit[0] is None: break
            xs.append(round(hit[0].x, 3)); o = hit[0] + d * 1e-4
            if hit[0].x > 0: break
        print("y %.1f z %+.1f  crossings x<0: %s" % (y, z, [x for x in xs if x < 0]))
