import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, "/root/.agentcraft/goose/worktrees/workspace/wren-t54/shorts/kit3d")
import soldier, common

common.reset()
body = soldier._import_base(soldier.BASE_OBJ)
body.name = "base_only"

scn = bpy.context.scene
scn.render.engine = "CYCLES"; scn.cycles.samples = 1; scn.cycles.use_denoising = False
scn.render.resolution_x = 300; scn.render.resolution_y = 300
scn.render.film_transparent = True
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_mode = "RGBA"
w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0,0,0,1)
for m in list(bpy.data.materials):
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1,1,1,1)
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0])

cd = bpy.data.cameras.new("c"); cd.type="ORTHO"; cd.ortho_scale=2.2
cam = bpy.data.objects.new("c", cd); scn.collection.objects.link(cam); scn.camera=cam
center = Vector((0,0,0.9))
R = 6
for name,pos in [("front",(0,-R,0)),("side",(R,0,0)),("34",(R*.6,-R*.7,R*.5))]:
    cam.location = Vector(pos)+center
    cam.rotation_euler = (cam.location-center).to_track_quat('Z','Y').to_euler()
    scn.render.filepath = "/root/.agentcraft/goose/worktrees/workspace/wren-t54/tmp/t54/base_%s.png"%name
    bpy.ops.render.render(write_still=True)
    print("R", name, scn.render.filepath)
