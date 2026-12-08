
import sys
import numpy as np
sys.path.insert(0,'kit')
import animate as A, cast_rig as R
idx = {n:i for i,n in enumerate(R.NAMES)}
key = A.sit_key(0,0,0)
for s in ('L','R'):
    key['thigh.'+s]=(100,0,0); key['shin.'+s]=(-30,0,0); key['foot.'+s]=(-70,0,0)
w = A.seated_world(key, hip_y=0.92)
f = w[idx['foot.L']]
print('foot rot', np.round(f[:3,:3],2))
print('sole centre', np.round((f @ [0, R.SOLE_Y, 0, 1])[:3],3))
print('toe', np.round((f @ [0, R.SOLE_Y, R.TOE_Z, 1])[:3],3))
print('heel', np.round((f @ [0, R.SOLE_Y, R.HEEL_Z, 1])[:3],3))
print('hip', w[idx['hips']][:3,3], 'chest', np.round(w[idx['chest']][:3,3],3), 'head', np.round(w[idx['head']][:3,3],3))
