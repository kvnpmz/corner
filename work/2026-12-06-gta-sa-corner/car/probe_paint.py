# blender -b -P car/probe_paint.py -- car/car_body.glb /tmp/probe.glb : paint colour clusters loud
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
ob = bpy.data.objects["car_body"]; me = ob.data; ca = me.color_attributes[0]
LOUD = {(0.43, 0.46, 0.5): (1, 0, 0, 1), (0.02, 0.03, 0.04): (0, 1, 0, 1), (0.0, 0.0, 0.01): (0, 0, 1, 1)}
for p in me.polygons:
    col = tuple(round(sum(ca.data[li].color[i] for li in p.loop_indices) / p.loop_total, 2) for i in range(3))
    if col in LOUD:
        for li in p.loop_indices: ca.data[li].color = LOUD[col]
bpy.ops.export_scene.gltf(filepath=a[1], export_format="GLB", export_vertex_color="ACTIVE")
