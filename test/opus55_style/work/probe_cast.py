"""Probe: import a Corner cast GLB into Blender, hold a clip, light it softly
and render a quick Cycles still.  Prints mesh/texture stats.

blender -b -P probe_cast.py -- NAME CLIP OUT.png
"""
import sys
import math
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
name, clip, out = argv[0], argv[1], argv[2]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f"/workspace/films/ps2/corner/media/cast_sh2/{name}.glb")

tris = 0
for ob in bpy.data.objects:
    if ob.type == "MESH":
        me = ob.data
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
print("TRIS", tris)
for im in bpy.data.images:
    print("IMG", im.name, im.size[0], im.size[1])

arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
act = bpy.data.actions.get(clip)
print("ACTIONS", [a.name for a in bpy.data.actions][:40])
if act:
    arm.animation_data_create()
    arm.animation_data.action = act
    try:
        slot = act.slots[0]
        arm.animation_data.action_slot = slot
    except Exception as e:
        print("slot", e)
bpy.context.scene.frame_set(10)

# bounds
mins = Vector((1e9, 1e9, 1e9)); maxs = Vector((-1e9, -1e9, -1e9))
dg = bpy.context.evaluated_depsgraph_get()
for ob in bpy.data.objects:
    if ob.type == "MESH":
        e = ob.evaluated_get(dg)
        for v in e.to_mesh().vertices:
            w = e.matrix_world @ v.co
            mins = Vector(map(min, mins, w)); maxs = Vector(map(max, maxs, w))
print("BOUNDS", tuple(mins), tuple(maxs))
c = (mins + maxs) / 2
h = maxs.z - mins.z

sc = bpy.context.scene
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
cam.data.lens = 50
cam.location = c + Vector((0.6, -2.6, 0.15 * h))
d = (Vector((c.x, c.y, c.z + 0.25 * h)) - cam.location)
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
sc.camera = cam

key = bpy.data.objects.new("key", bpy.data.lights.new("key", "AREA"))
key.data.energy = 300; key.data.size = 1.2; key.data.color = (1.0, 0.72, 0.45)
key.location = c + Vector((1.6, -1.2, 1.0))
key.rotation_euler = (c - key.location).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(key)
fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "AREA"))
fill.data.energy = 60; fill.data.size = 2.0; fill.data.color = (0.55, 0.65, 1.0)
fill.location = c + Vector((-1.8, -1.0, 0.8))
fill.rotation_euler = (c - fill.location).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(fill)
w = bpy.data.worlds.new("w"); sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.06, 1)

sc.render.engine = "CYCLES"
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.render.resolution_x = 360; sc.render.resolution_y = 640
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
