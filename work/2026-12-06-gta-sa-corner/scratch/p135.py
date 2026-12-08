import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast, cast_export as CE, cast_rig as R
k = A.sit_key(0, 0, 0)
W = A.seated_world(k)
for j in ('hips', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'foot.L', 'foot.R', 'head'):
    print(j, k.get(j), '->', np.round(W[R.NAMES.index(j)][:3, 3], 3))
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
V = CE.skin_world(prim, W)
am = fig.W.argmax(1)
torso = np.unique(fig.F[np.isin(fig.FM, [0, 1, 2, 3])])
for g in (0, 5, 15, 16, 18, 19):
    m = am == g
    if m.any():
        print('verts of joint', g, 'y %.2f..%.2f' % (V[m, 1].min(), V[m, 1].max()))
print('crown (torso+head)', V[torso, 1].max())
