import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/workspace/tools/thirdparty/soldier_test.glb")
print("OBJECTS", [(o.name, o.type, tuple(round(v, 3) for v in o.dimensions), tuple(round(v, 3) for v in o.location)) for o in bpy.data.objects])
for o in bpy.data.objects:
    if o.type == "MESH":
        print("MESH", o.name, "verts", len(o.data.vertices), "dims", tuple(round(v, 3) for v in o.dimensions))
