"""bake_hand.py - Destiny's own right forearm and hand, baked rigid from her SH2 cast model in a held clip (SitCarHeld:
the fingers curl as on a grip), for Part 4's dial insert. Keeps faces weighted to the forearm/wrist/finger bones,
with her own skin material. Writes OUT.glb in the model's frame (y up) plus OUT.json with the wrist, elbow and
fingertip points; club/make_set.py places it on the knob.
usage: blender -b --factory-startup --python kit/bake_hand.py -- library/cast_sh2/destiny.glb CLIP OUT.glb"""
import bpy, bmesh, json, sys
a = sys.argv[sys.argv.index("--") + 1:]
src, clip, out = a
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
act = next(x for x in bpy.data.actions if x.name.split("|")[-1] == clip)
arm.animation_data_create(); arm.animation_data.action = act
bpy.context.scene.frame_set(int(act.frame_range[0])); bpy.context.view_layer.update()
KEEP = ("lowerarm01.R", "lowerarm02.R", "wrist.R") + tuple(f"finger{k}-{j}.R" for k in range(1, 6) for j in (1, 2, 3))
dg = bpy.context.evaluated_depsgraph_get()
keep_objs = []
for o in [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]:
    idx = {g.index for g in o.vertex_groups if g.name in KEEP}
    if not idx:
        continue
    good = set()
    for v in o.data.vertices:
        w = sum(g.weight for g in v.groups if g.group in idx); tot = sum(g.weight for g in v.groups) or 1
        if w / tot > 0.5:
            good.add(v.index)
    if not good:
        continue
    e = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg)
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    drop = [f for f in bm.faces if not all(v.index in good for v in f.verts)]
    bmesh.ops.delete(bm, geom=drop, context="FACES"); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(me); bm.free()
    if not me.polygons:
        continue
    n = bpy.data.objects.new(o.name + "_hand", me); n.matrix_world = o.matrix_world.copy()
    bpy.context.scene.collection.objects.link(n); keep_objs.append(n)
P = arm.pose.bones; M = arm.matrix_world
g = lambda v: [v.x, v.z, -v.y]
pts = dict(elbow=g(M @ P["lowerarm01.R"].head), wrist=g(M @ P["wrist.R"].head),
           tip=g(M @ P["finger3-2.R"].tail), thumb=g(M @ P["finger1-2.R"].tail))
for o in list(bpy.data.objects):
    if o not in keep_objs:
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True)
json.dump(pts, open(out.replace(".glb", ".json"), "w"), indent=1)
print("HAND", out, len(keep_objs), "meshes", sum(len(o.data.polygons) for o in keep_objs), "faces", pts)
