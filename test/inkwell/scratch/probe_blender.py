import bpy, time, sys
print("BLENDER", bpy.app.version_string)
scn = bpy.context.scene
pass
# Quick EEVEE test
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
bpy.ops.mesh.primitive_monkey_add()
bpy.ops.object.camera_add(location=(0,-4,0), rotation=(1.5708,0,0))
scn.camera = bpy.context.object
bpy.ops.object.light_add(type='SUN', location=(2,-2,3))
scn.render.resolution_x = 320; scn.render.resolution_y = 240
for eng in ['BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT', 'CYCLES', 'BLENDER_WORKBENCH']:
    try:
        scn.render.engine = eng
    except Exception as e:
        print(eng, 'not available', e); continue
    if eng == 'CYCLES':
        scn.cycles.samples = 8
        scn.cycles.device = 'CPU'
    scn.render.filepath = f'/workspace/test/inkwell/scratch/probe_{eng}.png'
    t = time.time()
    try:
        bpy.ops.render.render(write_still=True)
        print(eng, 'OK', round(time.time()-t,2))
    except Exception as e:
        print(eng, 'FAILED', e)
