import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast, cast_export as CE, cast_rig as R
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
am = fig.W.argmax(1)
print('fig.W row sums min', fig.W.sum(1).min(), 'argmax hist', np.bincount(am, minlength=20)[:20])
k = A.sit_key(0, 0, 0)
W = A.seated_world(k)
out = CE.skin_world(prim, W)
p16 = dict(P=fig.V, WW=fig.W, JJ=fig.J)
v16 = out[am == 16]
print('shoe.L out y', v16[:, 1].min(), v16[:, 1].max())
# one vertex by hand: the joint-16 winner, matrix W[16], rest rotation only
i = int(np.where(am == 16)[0][0])
P = fig.V[i]
MR = np.array(R.fk({}, hip_y=0.0))
D = W[16] @ np.linalg.inv(MR[16])
print('by hand (W[16]@MR^-1) y', (D[:3, :3] @ P + D[:3, 3])[1])
# joint positions from fk (world) and from bone_pos
print('fk knee.L', W[15][:3, 3], 'fk foot.L', W[16][:3, 3])
print('bone_pos knee.L', fig.bone_pos[15], 'foot.L', fig.bone_pos[16])
