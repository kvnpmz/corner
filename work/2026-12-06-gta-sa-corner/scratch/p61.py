import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R

key = {'hips': (2.0, 0.0, 0.0), 'spine': (2.0, 0.0, 0.0), 'chest': (8.0, 0.0, 0.0),
       'neck': (-2.0, 0.0, 0.0), 'head': (-6.0, 0.0, 0.0),
       'thigh.L': (100.0, 0.0, 0.0), 'thigh.R': (100.0, 0.0, 0.0),
       'shin.L': (-30.0, 0.0, 0.0), 'shin.R': (-30.0, 0.0, 0.0),
       'foot.L': (-70.0, 0.0, 0.0), 'foot.R': (-70.0, 0.0, 0.0)}
w = R.fk(key)
for j in ('hips', 'thigh.L', 'shin.L', 'foot.L'):
    print(j, np.round(w[R.NAMES.index(j)][:3, 3], 3))
k2 = A.sit_key(0, 0, 1.0)
print({k: k2[k] for k in ('thigh.L', 'shin.L', 'foot.L', 'hips')})
