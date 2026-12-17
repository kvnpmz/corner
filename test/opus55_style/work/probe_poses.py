"""Render Marv in several held clips (front + side) into one sheet, Cycles low spp.
blender -b -P probe_poses.py -- OUTDIR
"""
import sys
import math
import bpy
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
CLIPS = ["SitBooth", "SitBoothTalk", "SitCarHeld", "SitRearLean", "SitCar", "StandBooth", "Idle", "Reach"]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/workspace/films/ps2/corner/media/cast_sh2/marv.glb")
for ob in list(bpy.data.objects):
    if ob.name.startswith("Icosphere"):
        bpy.data.objects.remove(ob)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
arm.animation_data_create()
sc = bpy.context.scene
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 2.3
sc.camera = cam
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3
sun.rotation_euler = (math.radians(50), 0, math.radians(30))
sc.collection.objects.link(sun)
w = bpy.data.worlds.new("w"); sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.4, 0.4, 0.42, 1)
sc.render.engine = "CYCLES"
sc.cycles.samples = 8
sc.cycles.use_denoising = False
sc.render.resolution_x = 240; sc.render.resolution_y = 300
for clip in CLIPS:
    act = bpy.data.actions[clip]
    arm.animation_data.action = act
    arm.animation_data.action_slot = act.slots[0]
    sc.frame_set(int(act.frame_range[0] + (act.frame_range[1] - act.frame_range[0]) * 0.5))
    for view, loc in (("front", Vector((0, -6, 0.3))), ("side", Vector((6, 0, 0.3)))):
        cam.location = loc
        cam.rotation_euler = (Vector((0, 0, 0.3)) - loc).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{out}/pose_{clip}_{view}.png"
        bpy.ops.render.render(write_still=True)
    print("CLIP", clip, act.frame_range[:])
