import sys
import numpy as np
sys.path.insert(0,'kit')
import animate as A, cast, cast_export as CE, cast_rig as R
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D', trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
for hy in (0.0, 0.92, 1.61):
    W = A.seated_world(A.sit_key(0,0,0), hip_y=hy)
    V = CE.skin_world(prim, W)
    print('hip_y', hy, 'hip', W[R.NAMES.index('hips')][:3,3].round(3), 'soles', round(float(V[:,1].min()),3), 'crown', round(float(V[:fig.head_verts,1].max()),3))
