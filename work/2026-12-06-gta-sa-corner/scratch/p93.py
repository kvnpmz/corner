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
W = A.seated_world(A.sit_key(0, 0, 0))
V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
am = fig.W.argmax(1)
print('soles', V[:, 1].min(), 'crown', V[:, 1].max(), 'hips joint', W[1][1, 3])
for g in (0, 16, 19):
    m = am == g
    print(g, m.sum(), np.round(V[m].min(0), 3), np.round(V[m].max(0), 3))
print('joints L', np.round(W[14][:3, 3], 2), np.round(W[15][:3, 3], 2), np.round(W[16][:3, 3], 2))
print('shoe L fwd of hip?', -(W[16][2, 3]))
