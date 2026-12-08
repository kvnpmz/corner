import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast, cast_export as CE, cast_rig as R
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
W = A.seated_world(A.sit_key(0, 0, 0))
print('hips', W[1][1, 3], 'head', W[5][:3, 3].round(3))
V0 = CE.skin_world(prim, W)
print('V0 soles', V0[:, 1].min(), 'crownall', V0[:, 1].max())
lift = 0.69 - V0[:, 1].min()
WL = []
for m in W:
    m = np.array(m, np.float64); m[1, 3] += lift; WL.append(m)
V = CE.skin_world(prim, WL)
print('lift', lift, 'V soles', V[:, 1].min(), 'crownall', V[:, 1].max(), 'hips', WL[1][1, 3])
# and the head verts specifically
am = fig.W.argmax(1)
head = am == 5
print('head verts V0 y %.2f..%.2f, lifted y %.2f..%.2f' % (V0[head, 1].min(), V0[head, 1].max(), V[head, 1].min(), V[head, 1].max()))
