import bpy, sys, math
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath="/workspace/tools/thirdparty/makehuman/makehuman/data/3dobjs/base.obj")
objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
print("objects after import", [(o.name, len(o.data.vertices)) for o in objs])
o=objs[0]
vs=[v.co.copy() for v in o.data.vertices]
def bounds(tag):
    xs=[v.x for v in vs]; ys=[v.y for v in vs]; zs=[v.z for v in vs]
    print(tag, "x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f"%(min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)))
bounds("import")
o.rotation_euler=(math.radians(-90),0,0)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
vs=[v.co.copy() for v in o.data.vertices]
bounds("rot-90")
o.scale=(0.1055,)*3
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
vs=[v.co.copy() for v in o.data.vertices]
low=min(v.z for v in vs); mx=max(v.z for v in vs)
print("low",low,"high",mx)
# top 8 by |x|
order=sorted(range(len(vs)), key=lambda i: -abs(vs[i].x))[:8]
for i in order:
    print("maxx vert", [round(c,3) for c in vs[i]])
