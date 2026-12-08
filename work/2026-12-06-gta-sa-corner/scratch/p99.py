import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R
import cast
import cast_export as CE
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
am = fig.W.argmax(1)
W = A.seated_world(A.sit_key(0, 0, 0))
V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
print('ratio', (V[:, 1].max() - V[:, 1].min()) / 1.82)
hi = V[:, 1].argmax()
print('top vert rest', fig.V[hi].round(3), 'joint', am[hi], 'posed', V[hi].round(3))
print('head joint posed', W[5][:3, 3].round(3), 'hips', W[1][:3, 3])
print('foot joint L', W[16][:3, 3].round(3), 'foot rot', np.round(W[16][:3, :3], 2).tolist())
