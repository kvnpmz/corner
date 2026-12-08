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
am = fig.W.argmax(1)
for torso in (14, 26):
    k = A.sit_key(0, 0, 0)
    k['spine'] = (torso * 0.4, 0, 0)
    k['chest'] = (torso * 0.6, 0, 0)
    k['head'] = (-torso * 0.8 + 6.0, 0, 0)
    W = A.seated_world(k)
    V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
    hi = V[body, 1].argmax()
    idx = body[hi]
    print('torso %d: top rest %s joint %d posed %s' % (torso, fig.V[idx].round(3), am[idx], V[idx].round(3)))
