import bpy, sys, bmesh, os
from mathutils import Vector
sys.path.insert(0, "/root/.agentcraft/goose/worktrees/workspace/wren-t54/shorts/kit3d")
import soldier, common

def isolate(keep_pred, tag):
    common.reset()
    body = soldier._import_base(soldier.BASE_OBJ)
    # body already has arms deleted; rebuild raw body instead for clarity
    common.reset()
    bpy.ops.wm.obj_import(filepath=soldier.BASE_OBJ)
    obj = bpy.context.object
    obj.rotation_euler = (soldier.math.radians(-90.0), 0.0, 0.0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    s = 0.1055
    obj.scale = (s, s, s)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    low = min((obj.matrix_world @ v.co).z for v in obj.data.vertices)
    obj.location = (0, 0, -low)
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.verts.ensure_lookup_table()
    doomed = [v for v in bm.verts if not keep_pred(v.co)]
    bmesh.ops.delete(bm, geom=doomed, context="VERTS")
    bm.to_mesh(obj.data); bm.free()

    scn = bpy.context.scene
    scn.render.engine = "CYCLES"; scn.cycles.samples = 1; scn.cycles.use_denoising = False
    scn.render.resolution_x = 300; scn.render.resolution_y = 300
    scn.render.film_transparent = True
    scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_mode = "RGBA"
    w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0,0,0,1)
    for m in list(bpy.data.materials):
        m.use_nodes = True; nt = m.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1,1,1,1)
        o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0])
    cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = 2.2
    cam = bpy.data.objects.new("c", cd); scn.collection.objects.link(cam); scn.camera = cam
    c = Vector((0, 0, 0.9))
    for name, pos in [("front", (0, -6, 0)), ("side", (6, 0, 0)), ("top", (0, 0, 6))]:
        cam.location = c + Vector(pos)
        cam.rotation_euler = (cam.location - c).to_track_quat("Z", "Y").to_euler()
        scn.render.filepath = "/root/.agentcraft/goose/worktrees/workspace/wren-t54/tmp/t54/iso_%s_%s.png" % (tag, name)
        bpy.ops.render.render(write_still=True)

isolate(lambda co: co.z > 1.50 and abs(co.x) > 0.18, "high")
isolate(lambda co: 0.25 < co.z < 0.85 and abs(co.x) > 0.30, "low")
