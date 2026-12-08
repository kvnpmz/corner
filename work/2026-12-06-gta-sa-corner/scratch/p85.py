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
print('soles', V[:, 1].min(), 'crown', V[:, 1].max())
for g in (0, 16, 19):
    m = am == g
    print(g, m.sum(), np.round(V[m].min(0), 3), np.round(V[m].max(0), 3))
# where does the walk put the shoes? the resting walk pose
Wr = R.fk({}, hip_y=0.0)
Vr = np.asarray(CE.skin_world(prim, Wr), np.float64).reshape(-1, 3)
print('rest: soles', Vr[:, 1].min(), 'shoe L', np.round(Vr[am == 16].mean(0), 3), 'shoe R', np.round(Vr[am == 19].mean(0), 3))
