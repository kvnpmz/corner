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
for th in (90, 100, 110, 120, 130):
    k = A.sit_key(0, 0, 0)
    for s in ('L', 'R'):
        k['thigh.' + s] = (th, 0.0, 0.0)
        k['shin.' + s] = (-th, 0.0, 0.0)
        k['foot.' + s] = (0.0, 0.0, 0.0)
    W = A.seated_world(k)
    V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
    hi = V[:, 1].argmax()
    print('thigh %d: hip %.3f soles %.3f top %.3f (joint %d) knee y %.3f, knee-hip %.3f'
          % (th, W[1][1, 3], V[:, 1].min(), V[:, 1].max(), am[hi], W[15][1, 3], W[15][1, 3] - W[1][1, 3]))
