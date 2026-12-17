"""Which cloth-atlas texels sit on the top band of the shirt (shoulders / back neck)?"""
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/workspace/films/ps2/corner/media/cast_sh2/marv.glb")
o = bpy.data.objects["hero_5"]
me = o.data
uv = me.uv_layers.active
pts = []
for poly in me.polygons:
    for li in poly.loop_indices:
        v = me.vertices[me.loops[li].vertex_index]
        co = o.matrix_world @ v.co
        if co.z > 0.58:
            u, w = uv.data[li].uv
            pts.append((int(u * 1024), int((1 - w) * 1024), round(co.x, 3), round(co.y, 3), round(co.z, 3)))
pts = sorted(set(pts))
print("N", len(pts))
import collections
side = collections.defaultdict(list)
for p in pts:
    key = ("front" if p[3] < 0 else "back", "L" if p[2] > 0.0 else "R")
    side[key].append(p)
for k, v in side.items():
    xs = [p[0] for p in v]; ys = [p[1] for p in v]
    print(k, len(v), "tex x %d-%d y %d-%d" % (min(xs), max(xs), min(ys), max(ys)))
    for p in v[:: max(1, len(v) // 12)]:
        print("   ", p)
