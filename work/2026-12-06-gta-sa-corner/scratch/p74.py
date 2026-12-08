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
print('soles', V[:, 1].min(), 'crown', V[:, 1].max(), 'hips', W[1][1, 3])
lo = V[:, 1] < V[:, 1].min() + 0.02
print('low verts joints', np.unique(fig.W.argmax(1)[lo]), 'z range', V[lo, 2].min(), V[lo, 2].max())
f = W[R.NAMES.index('foot.L')]
print('foot rot', np.round(f[:3, :3], 2), 'pos', np.round(f[:3, 3], 3))
