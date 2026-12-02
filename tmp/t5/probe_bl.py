import bpy
print("ENGINES", [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
    try:
        sc.render.engine = eng
        print("SET", eng)
        break
    except Exception as e:
        print("NOSET", eng, e)
bpy.ops.mesh.primitive_cube_add(size=1)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
cam.location = (4, -4, 3)
cam.rotation_euler = (1.0, 0.0, 0.8)
sc.camera = cam
sc.render.resolution_x = 360
sc.render.resolution_y = 640
sc.render.filepath = "/root/.agentcraft/goose/worktrees/workspace/wren-t5/tmp/t5/probe_bl.png"
bpy.ops.render.render(write_still=True)
print("DONE")
