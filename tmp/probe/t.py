import bpy, time
bpy.ops.mesh.primitive_cube_add()
bpy.ops.object.camera_add(location=(4,-4,3))
bpy.context.scene.camera=bpy.context.object
bpy.ops.object.light_add(type='SUN', location=(3,3,5))
s=bpy.context.scene
s.render.resolution_x=360; s.render.resolution_y=640
s.render.engine='BLENDER_EEVEE'
s.render.filepath='/root/.agentcraft/goose/worktrees/workspace/kit-t6/tmp/probe/t.png'
t=time.time(); bpy.ops.render.render(write_still=True); print('EEVEE ok %.1fs'%(time.time()-t))
