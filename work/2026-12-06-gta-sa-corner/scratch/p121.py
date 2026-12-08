import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast, cast_export as CE, cast_rig as R
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
k = A.sit_key(0, 0, 0)
W = A.seated_world(k)
MR = np.array(R.fk({}, hip_y=0.0))
MR2 = np.array(R.fk({}, hip_y=0.92))
for name, Mr in (('rest hip0', MR), ('rest hip0.92', MR2)):
    D = np.array([w @ np.linalg.inv(r) for w, r in zip(W, Mr)])
    print(name, 'D head', np.round(D[5][:3, 3], 3), 'D foot', np.round(D[16][:3, 3], 3))
    # a vertex under the head joint (rest 1.75) and one under the foot (rest 0.05)
    for g, P in ((5, np.array([0.0, 1.75, 0.0])), (16, np.array([0.09, 0.05, 0.0]))):
        print('   joint', g, 'rest', P, '-> D applied', np.round(D[g][:3, :3] @ P + D[g][:3, 3], 3),
              ' W applied', np.round(W[g][:3, :3] @ P + W[g][:3, 3], 3))
