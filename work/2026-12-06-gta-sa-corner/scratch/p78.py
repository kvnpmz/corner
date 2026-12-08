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
W = A.seated_world(A.sit_key(0, 0, 0))
V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
am = fig.W.argmax(1)
for name, g in (('foot.L', 16), ('foot.R', 19)):
    m = am == g
    print(name, 'rest x range', fig.V[m, 0].min().round(3), fig.V[m, 0].max().round(3),
          'posed', np.round(V[m].mean(0), 3))
print('foot joint L', np.round(W[16][:3, 3], 3), 'R', np.round(W[19][:3, 3], 3))
print('hips', np.round(W[1][:3, 3], 3))
