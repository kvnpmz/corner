import sys
import numpy as np
sys.path.insert(0,'kit')
import animate as A, cast, cast_export as CE, cast_rig as R
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D', trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
V = fig.V
fm = fig.FM
skin = np.unique(fig.F[fm==0]).reshape(-1)
prim = dict(P=V, JJ=fig.J, WW=fig.W)
W = A.seated_world(A.sit_key(0,0,0))
S = CE.skin_world(prim, W)
print('soles', S[:,1].min(), 'hips', W[1][1,3])
print('skin max y', S[skin,1].max(), 'all max', S[:,1].max())
# head part max y in rest
print('rest head max', V[:fig.head_verts,1].max())
for nm in ('feet','world feet'):
    print('foot joint', W[16][:3,3].round(3), 'rest foot', R.REST[16])
