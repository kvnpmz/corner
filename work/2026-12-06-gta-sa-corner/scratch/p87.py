import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R
key = {'hips': (2.0, 0.0, 0.0),
       'thigh.L': (98.0, 0.0, 0.0), 'shin.L': (40.0, 0.0, 0.0), 'foot.L': (-138.0, 0.0, 0.0),
       'thigh.R': (98.0, 0.0, 0.0), 'shin.R': (40.0, 0.0, 0.0), 'foot.R': (-138.0, 0.0, 0.0)}
w = R.fk(key)
w2 = A.seated_world(A.sit_key(0, 0, 0))
for j in ('hips', 'thigh.L', 'shin.L', 'foot.L', 'foot.R'):
    g = R.NAMES.index(j)
    print(j, 'fk', np.round(w[g][:3, 3], 3), 'seated_world', np.round(w2[g][:3, 3], 3))
