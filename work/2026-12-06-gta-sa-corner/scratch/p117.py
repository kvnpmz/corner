import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast, cast_export as CE, cast_rig as R
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
am = fig.W.argmax(1)
k = A.sit_key(0, 0, 0)
W = A.seated_world(k)
print('foot.L joint', np.round(W[16][:3, 3], 3), 'rot Y', np.round(W[16][:3, :3] @ [0, 1, 0], 2))
print('foot.R joint', np.round(W[19][:3, 3], 3), 'rot Y', np.round(W[19][:3, :3] @ [0, 1, 0], 2))
print('knee.L', np.round(W[15][:3, 3], 3), 'knee.R', np.round(W[18][:3, 3], 3))
print('thigh.L key', k['thigh.L'], 'shin.L', k['shin.L'], 'foot.L', k['foot.L'])
print('thigh.R key', k['thigh.R'], 'shin.R', k['shin.R'], 'foot.R', k['foot.R'])
V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
f = W[16]
print('shoe.L (27 verts) rest z -0.118..0.075 -> posed y', (f[1, :3] @ [0, 0.0, -0.118]) + f[1, 3], (f[1, :3] @ [0, 0.0, 0.075]) + f[1, 3])
