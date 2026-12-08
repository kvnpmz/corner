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
for th in (78, 80, 84, 88):
    k = A.sit_key(0, 0, 0)
    for s in ('L', 'R'):
        k['thigh.' + s] = (th, 0.0, 0.0)
        k['shin.' + s] = (-th, 0.0, 0.0)
        k['foot.' + s] = (0.0, 0.0, 0.0)
    W = A.seated_world(k)
    V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
    print('thigh %d: soles %.3f top %.3f knee(y %.3f) ankle(y %.3f)' % (th, V[:, 1].min(), V[:, 1].max(),
          W[15][1, 3], W[16][1, 3]))
