import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R
import cast

fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
k = A.sit_key(0, 0, 1.0)
k['hips_y'] = 0.92
w = R.fk(k)
for j in ('thigh.L', 'shin.L', 'foot.L', 'head'):
    g = R.NAMES.index(j)
    print(j, np.round(w[g][:3, 3], 3))
am = fig.W.argmax(1)
print('joints of lowest verts:', sorted(set(np.unique(am).tolist()))[:22])
import collections
cnt = collections.Counter(am.tolist())
print('counts', dict(sorted(cnt.items())))
for v in np.argsort(fig.V[:, 1])[:5]:
    print('low vert', fig.V[v].round(3), 'joint', am[v])
