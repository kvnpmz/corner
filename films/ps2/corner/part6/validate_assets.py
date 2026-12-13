"""Run in background Blender after export."""

import bpy, glob, os, json

folder = "media/cast_part6/"
expected = json.load(open(folder + "triangles.json"))
result = {}
for name, count in expected.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = os.path.abspath(folder + name + ".glb")
    assert "FINISHED" in bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o.data for o in bpy.context.scene.objects if o.type == "MESH"]
    for mesh in meshes:
        mesh.calc_loop_triangles()
    total = sum(len(m.loop_triangles) for m in meshes)
    result[name] = dict(
        triangles=total,
        meshes=len(meshes),
        material_slots=sum(len(m.materials) for m in meshes),
        dimensions=[list(o.dimensions) for o in bpy.context.scene.objects if o.type == "MESH"],
    )
    assert count == total, (name, count, total)
print(result)
with open("out/part6/blender_import.json", "w") as fp:
    json.dump(result, fp, indent=2)
