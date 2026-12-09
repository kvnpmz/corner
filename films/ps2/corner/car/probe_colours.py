# blender -b -P car/probe_colours.py -- car/car_body.glb : face colour clusters above the beltline
import bpy, sys
from collections import Counter
src = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ob = bpy.data.objects["car_body"]; me = ob.data; mw = ob.matrix_world
ca = me.color_attributes[0]; print("attr", ca.name, ca.domain, ca.data_type)
cnt = Counter(); where = {}
for p in me.polygons:
    c = mw @ p.center; x, y, z = c.x, c.z, -c.y          # blender -> glTF
    if y < 0.90: continue
    if ca.domain == "CORNER":
        col = [sum(ca.data[li].color[i] for li in p.loop_indices) / p.loop_total for i in range(3)]
    else:
        col = [sum(ca.data[vi].color[i] for vi in p.vertices) / len(p.vertices) for i in range(3)]
    k = tuple(round(v, 2) for v in col); cnt[k] += 1
    where.setdefault(k, []).append((round(x, 2), round(y, 2), round(z, 2)))
for k, n in cnt.most_common(8):
    w = where[k]; print(k, n, "x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (min(a[0] for a in w), max(a[0] for a in w), min(a[1] for a in w), max(a[1] for a in w), min(a[2] for a in w), max(a[2] for a in w)))
