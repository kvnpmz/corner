import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R
import cast

fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
k = A.sit_key(0, 0, 1.0)
k['hips_y'] = 0.92
w = R.fk(k)
g = R.NAMES.index('foot.L')
print('fk with hips_y 0.92: hips', np.round(w[1][:3, 3], 3), 'foot', np.round(w[g][:3, 3], 3))
am = fig.W.argmax(1)
m = am == g
P = fig.V[m]
q = (w[g][:3, :3] @ P.T).T + w[g][:3, 3]
print('shoe verts after foot matrix: y', q[:, 1].min().round(3), q[:, 1].max().round(3))
q0 = (w[16][:3, :3] @ fig.V[am == 16].T).T + w[16][:3, 3]
print('joint16 verts y', q0[:, 1].min().round(3), q0[:, 1].max().round(3))
