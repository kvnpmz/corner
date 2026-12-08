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
for lean, torso in ((2, 14), (20, 30), (26, 36), (30, 40)):
    k = A.sit_key(0, 0, 0)
    k['hips'] = (lean, 0, 0)
    k['spine'] = (torso * 0.4, 0, 0)
    k['chest'] = (torso * 0.6, 0, 0)
    k['head'] = (-torso * 0.8, 0, 0)
    W = A.seated_world(k)
    V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
    print('lean %d torso %d: crown %.3f crotch-guess sole %.3f' % (lean, torso, V[body, 1].max(), V[:, 1].min()))
