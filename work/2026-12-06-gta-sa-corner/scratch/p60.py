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
fig2 = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                   trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig2.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
print('same V?', np.allclose(fig.V, fig2.V), 'same W?', np.allclose(fig.W, fig2.W))
W = A.seated_world(A.sit_key(0, 0, 0))
V = CE.skin_world(prim, W)
print('from prim fig.V: soles', V[:, 1].min())
prim2 = dict(P=fig2.V, JJ=fig2.J, WW=fig2.W)
V2 = CE.skin_world(prim2, W)
print('from prim fig2: soles', V2[:, 1].min())
V3 = CE.skin_world(dict(P=fig.V, JJ=fig.J, WW=fig.W), W)
print('fresh dict: soles', V3[:, 1].min())
print('hips', W[1][1, 3])
