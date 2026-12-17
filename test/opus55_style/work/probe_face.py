"""Probe Marv's face: list shape keys / bones, render a warm-lit close-up.
blender -b -P probe_face.py -- CLIP FRAME OUT.png
"""
import sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
clip, frame, out = argv[0], int(argv[1]), argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/workspace/films/ps2/corner/media/cast_sh2/marv.glb")
for ob in bpy.data.objects:
    if ob.type == "MESH":
        sk = ob.data.shape_keys
        print("MESH", ob.name, len(ob.data.polygons), "shapekeys",
              [k.name for k in sk.key_blocks] if sk else None,
              "mats", [m.name for m in ob.data.materials])
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
print("BONES", [b.name for b in arm.data.bones])
act = bpy.data.actions.get(clip)
arm.animation_data_create()
arm.animation_data.action = act
arm.animation_data.action_slot = act.slots[0]
sc = bpy.context.scene
sc.frame_set(frame)
hb = arm.pose.bones.get("head") or arm.pose.bones.get("Head")
head = arm.matrix_world @ hb.head if hb else Vector((0, 0, 1.6))
print("HEADPOS", tuple(head))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
cam.data.lens = 85
cam.location = head + Vector((0.25, -1.1, 0.05))
cam.rotation_euler = (head + Vector((0, 0, 0.05)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam
key = bpy.data.objects.new("key", bpy.data.lights.new("key", "AREA"))
key.data.energy = 60; key.data.size = 0.6; key.data.color = (1.0, 0.7, 0.42)
key.location = head + Vector((0.9, -0.7, 0.4))
key.rotation_euler = (head - key.location).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(key)
fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "AREA"))
fill.data.energy = 15; fill.data.size = 1.0; fill.data.color = (0.5, 0.62, 1.0)
fill.location = head + Vector((-1.0, -0.6, 0.2))
fill.rotation_euler = (head - fill.location).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(fill)
w = bpy.data.worlds.new("w"); sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.03, 0.035, 1)
sc.render.engine = "CYCLES"
sc.cycles.samples = 48
sc.render.resolution_x = 540; sc.render.resolution_y = 720
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
