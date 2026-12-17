"""Run in background Blender after export."""

import bpy, glob, os, json

folder = "media/cast_part11/"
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
with open("out/part11/blender_import.json", "w") as fp:
    json.dump(result, fp, indent=2)

extras = {}
for name in ("single", "double", "bag", "bouquet", "front","handoff","sightline"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = os.path.abspath("media/part11/" + name + ".glb")
    assert "FINISHED" in bpy.ops.import_scene.gltf(filepath=p)
    objects = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    for o in objects:
        o.data.calc_loop_triangles()
    count = sum(len(o.data.loop_triangles) for o in objects)
    assert count == json.load(open("media/part11/triangles.json"))[name]
    extras[name] = count
with open("out/part11/verification/blender_food.json", "w") as fp:
    json.dump(extras, fp, indent=2)
