import sys
sys.path.insert(0, 'kit')
import numpy as np
import cast_rig as R
import animate as A

key = {'hips': (2.0, 0.0, 0.0),
       'thigh.L': (90.0, 0.0, 0.0), 'thigh.R': (90.0, 0.0, 0.0),
       'shin.L': (60.0, 0.0, 0.0), 'shin.R': (60.0, 0.0, 0.0),
       'foot.L': (30.0, 0.0, 0.0), 'foot.R': (30.0, 0.0, 0.0)}
w = R.fk(key)
for j in ('hips', 'thigh.L', 'shin.L', 'foot.L'):
    print(j, np.round(w[R.NAMES.index(j)][:3, 3], 3))
f = w[R.NAMES.index('foot.L')]
print('sole', np.round((f @ [0, R.SOLE_Y, 0, 1.0])[:3], 3), 'toe', np.round((f @ [0, R.SOLE_Y, R.TOE_Z, 1.0])[:3], 3))
# the thigh joint displacement vs rest
MR = R.fk({}, hip_y=0.0)
g = R.NAMES.index('shin.L')
Q = MR[g] @ [0, 0, 0, 1.0]
P = w[g] @ [0, 0, 0, 1.0]
print('knee joint rest', np.round(Q[:3], 3), 'posed', np.round(P[:3], 3))
