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
base = A.seated_world(A.sit_key(0, 0, 0))
P0 = np.asarray(CE.skin_world(prim, base), np.float64).reshape(-1, 3)
print('base soles', P0[:, 1].min(), 'lowest vert', P0[P0[:, 1].argmin()].round(3))
am = fig.W.argmax(1)
print('lowest vert joint', am[P0[:, 1].argmin()], 'next 5', [(am[i], P0[i].round(2).tolist()) for i in np.argsort(P0[:, 1])[:5]])
# a copy with the mesh moved: what is at y 0.218 in rest?
print('rest verts y < 0.30, x near 0:', fig.V[(fig.V[:, 1] < 0.30) & (np.abs(fig.V[:, 0]) < 0.06)][:5])
