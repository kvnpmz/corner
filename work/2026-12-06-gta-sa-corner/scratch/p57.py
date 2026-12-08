import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R
import cast

fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
k = A.sit_key(0, 0, 0)
w = R.fk(k)
MR = np.array(R.fk({}, hip_y=0.0))
for side in ('L', 'R'):
    for j in ('thigh.', 'shin.', 'foot.'):
        g = R.NAMES.index(j + side)
        D = w[g] @ np.linalg.inv(MR[g])
        for nm, p in (('joint', [0, 0, 0]), ('sole', [0, R.SOLE_Y, 0]), ('toe', [0, R.SOLE_Y, R.TOE_Z])):
            q = (D @ (list(p) + [1.0]))[:3]
            print(j + side, nm, 'posed', np.round(q, 3))
        break
# where the shoe verts are (joint ids 16 and 19)
am = fig.W.argmax(1)
for g in (16, 19):
    m = am == g
    if m.any():
        print('joint', g, 'verts', m.sum(), 'y', fig.V[m, 1].min().round(3), fig.V[m, 1].max().round(3),
              'z', fig.V[m, 2].min().round(3), fig.V[m, 2].max().round(3))
