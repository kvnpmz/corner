"""Render alpha silhouettes of a soldier GLB from fixed ortho views + report bounds.

usage: blender -b --factory-startup --python render_silhouettes.py -- --glb X.glb --out DIR
"""
import bpy, sys, os, math, json
from mathutils import Vector

def arg(name, default=None):
    a = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if name in a:
        return a[a.index(name)+1]
    return default

glb = arg("--glb")
out = arg("--out")
os.makedirs(out, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
roots = [o for o in bpy.context.scene.objects if o.parent is None]
print("ROOTS", [(o.name, tuple(round(v,6) for v in o.location), tuple(round(v,6) for v in o.rotation_euler), tuple(round(v,6) for v in o.scale)) for o in roots])

# world-space vertex bounds of all mesh objects
mn = Vector((1e9,)*3); mx = Vector((-1e9,)*3)
for o in bpy.context.scene.objects:
    if o.type != "MESH":
        continue
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        for i in range(3):
            mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
print("WORLD_BBOX min", [round(v,6) for v in mn], "max", [round(v,6) for v in mx])

# scene setup: transparent film, cycles 1 sample, flat emission-ish via workbench-safe cycles
scn = bpy.context.scene
scn.render.engine = "CYCLES"
scn.cycles.samples = 1
scn.cycles.use_denoising = False
scn.render.resolution_x = 320
scn.render.resolution_y = 320
scn.render.resolution_percentage = 100
scn.render.film_transparent = True
scn.render.image_settings.file_format = "PNG"
scn.render.image_settings.color_mode = "RGBA"
scn.world = bpy.data.worlds.new("w")
scn.world.use_nodes = True
scn.world.node_tree.nodes["Background"].inputs[0].default_value = (0,0,0,1)
scn.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

# flat white emission for every material -> deterministic coverage
for m in bpy.data.materials:
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (1,1,1,1)
    outn = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], outn.inputs[0])

center = (mn + mx) / 2
size = max(mx - mn) * 1.2
cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = size
cam = bpy.data.objects.new("cam", cam_data)
scn.collection.objects.link(cam)
scn.camera = cam

def look_at(obj, target):
    d = (obj.location - target)
    obj.rotation_euler = d.to_track_quat('Z','Y').to_euler()

R = size * 3
views = {
    "front": (0, -R, 0),      # looking from -Y (soldier faces -Y)
    "back":  (0,  R, 0),
    "left":  (-R, 0, 0),
    "right": ( R, 0, 0),
    "top":   (0, 0, R),
    "34":    (R*0.7, -R*0.7, R*0.45),
}
for name, pos in views.items():
    cam.location = center + Vector(pos)
    look_at(cam, center)
    scn.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name)
