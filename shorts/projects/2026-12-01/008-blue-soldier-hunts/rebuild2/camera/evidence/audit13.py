import importlib.util, json, math
from pathlib import Path
from mathutils import Vector, Quaternion
import bpy
P=Path('/root/.agentcraft/bunker-rebuild/worktrees/workspace/juniper-t11/shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2')
spec=importlib.util.spec_from_file_location('b',P/'scene/build_real_set.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
bundle,layout=b.load_inputs();ev={'manifest_sha256':bundle['manifest_sha256'],'manifest_assets':bundle['manifest']['assets'],'layout_sha256':b.sha256(b.LAYOUT_PATH)}
b.build_world(bundle['by_id'],json.loads(b.LAYOUT_PATH.read_text()),ev)
points=[ob.matrix_world @ v.co for ob in bpy.data.objects if ob.type=='MESH' for v in ob.data.vertices]
cam_data=bpy.data.cameras.new('A');cam_data.sensor_width=36;cam=bpy.data.objects.new('A',cam_data);bpy.context.scene.collection.objects.link(cam)
out={}
for path in sorted((P/'camera/evidence/cand13').glob('*.json')):
 shot=next(s for s in json.loads(path.read_text())['shots'] if s['shot']==13)
 cam.location=Vector(shot['position']);f=Vector(shot['look_at'])-cam.location
 q=f.to_track_quat('-Z','Y')
 if abs(shot['roll'])>1e-9:q=q@Quaternion((0,0,1),math.radians(shot['roll']))
 cam.rotation_mode='QUATERNION';cam.rotation_quaternion=q;cam.data.lens=shot['lens_mm'];bpy.context.view_layer.update()
 proj=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=720,y=1280,scale_x=1,scale_y=1)@cam.matrix_world.inverted()
 xs=[];ys=[]
 for p in points:
  c=proj@p.to_4d()
  if abs(c.w)<1e-9 or c.w<=0:continue
  ux=(c.x/c.w+1)/2;uy=(c.y/c.w+1)/2
  if -0.02<=ux<=1.02 and -0.02<=uy<=1.02:
   g=p  # group from object not retained; count only vertices here
   xs.append(ux);ys.append(uy)
 out[path.stem]={'visible':len(xs),'bbox':[round(min(xs),3),round(min(ys),3),round(max(xs),3),round(max(ys),3)] if xs else None}
print('AUDIT13',json.dumps(out,sort_keys=True),flush=True)
