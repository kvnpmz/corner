import sys
import numpy as np
sys.path.insert(0,'kit')
import animate as A, cast, cast_export as CE, cast_rig as R
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D', trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
W0 = A.seated_world(A.sit_key(0,0,0))
P0 = CE.skin_world(prim, W0)
lift = 0.69 - P0[:,1].min()
W = [m.copy() for m in W0]
for m in W: m[1,3] += lift
V = CE.skin_world(prim, W)
print('hip', W[R.NAMES.index('hips')][1,3], 'soles', V[:,1].min(), 'crown', V[:fig.head_verts,1].max())
print('head joint', W[R.NAMES.index('head')][:3,3])
