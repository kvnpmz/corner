import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast, cast_export as CE, cast_rig as R
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
body = np.unique(fig.F[np.isin(fig.FM, [0, 1, 2, 3])])
for torso in (14, 20, 26, 30):
    k = A.sit_key(0, 0, 0)
    k['spine'] = (torso * 0.4, 0, 0)
    k['chest'] = (torso * 0.6, 0, 0)
    k['head'] = (-torso * 0.8 + 6.0, 0, 0)
    W = A.seated_world(k)
    V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
    print('hips 30, torso %d: body crown %.3f (over hip %.3f) head joint %.3f'
          % (torso, V[body, 1].max(), V[body, 1].max() - W[1][1, 3], W[5][1, 3]))
