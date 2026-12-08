import sys
import numpy as np
sys.path.insert(0,'kit')
import seat_margin as S, cast, animate as A, cast_rig as R
fig = cast.Figure(**S.SPECS['carl']); fig.assemble()
key = A.sit_key(0,0,0)
W = R.fk(key)
print('fk hips', W[1][:3,3], 'foot', np.round(W[16][:3,3],3), 'head', np.round(W[5][:3,3],3))
MR = R.fk({}, hip_y=0.92)
print('rest hips', MR[1][:3,3], 'foot', np.round(MR[16][:3,3],3), 'head', np.round(MR[5][:3,3],3))
print('V head verts y', fig.V[:fig.head_verts,1].min(), fig.V[:fig.head_verts,1].max())
