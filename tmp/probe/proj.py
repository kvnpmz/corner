import sys
sys.path.insert(0,'/root/.agentcraft/goose/worktrees/workspace/kit-t6/shorts/kit3d')
import bpy
from bpy_extras.object_utils import world_to_camera_view
import common,plate
common.reset(); cam=common.camera((0,-10,3.0),(0,6,2.0),lens=35)
bpy.context.scene.render.resolution_x=720; bpy.context.scene.render.resolution_y=1280
W,H=720,1280
for u,v in [(360,640),(100,200),(700,1200),(0,0)]:
    p=plate.backproject(cam,u,v,'y',10.0,W,H)
    q=world_to_camera_view(bpy.context.scene,cam,p)
    print((u,v),'->',tuple(round(x,1) for x in p),'->',(round(q.x*W,1),round((1-q.y)*H,1)))
