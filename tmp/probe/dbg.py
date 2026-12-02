import sys,os,json
sys.path.insert(0,'/root/.agentcraft/goose/worktrees/workspace/kit-t6/shorts/kit3d')
import bpy
import bunker,common,plate
w,h=720,1280
bunker.build_matched('shorts/kit3d/out/layout_bunker.json',w,h,(0,-10,3.0),(0,6,2.0),35.0)
for o in bpy.data.objects:
    if o.type!='MESH': continue
    import mathutils
    bb=[o.matrix_world@mathutils.Vector(c) for c in o.bound_box]
    print(o.name, [round(min(v[i] for v in bb),1) for i in range(3)], [round(max(v[i] for v in bb),1) for i in range(3)])
