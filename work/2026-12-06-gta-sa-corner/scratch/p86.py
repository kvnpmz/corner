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
for j in ('foot.L', 'foot.R'):
    print(j, 'rest joint', np.round(R.REST[R.NAMES.index(j)], 3))
for ad, leg in ((0, 'L'), (90, 'R'), (-90, 'L')):
    key = {'hips': (2.0, 0.0, 0.0), 'adduct.L': ad, 'adduct.R': -ad,
           'thigh.' + leg: (98.0, 0.0, 0.0), 'shin.' + leg: (40.0, 0.0, 0.0), 'foot.' + leg: (-138.0, 0.0, 0.0)}
    k = A.sit_key(0, 0, 0)
    k.update(key)
    W = A.seated_world(k)
    f = W[R.NAMES.index('foot.' + leg)]
    P = fig.V[am == (16 if leg == 'L' else 19)]
    Vk = (f[:3, :3] @ P.T).T + f[:3, 3]
    print('adduct L %4d %s: foot y %.3f z %.3f  shoe y %.3f..%.3f z %.3f..%.3f'
          % (ad, leg, f[1, 3], f[2, 3], Vk[:, 1].min(), Vk[:, 1].max(), Vk[:, 2].min(), Vk[:, 2].max()))
