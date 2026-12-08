import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R
key = {'hips': (2.0, 0.0, 0.0),
       'thigh.L': (98.0, 0.0, 0.0), 'shin.L': (40.0, 0.0, 0.0), 'foot.L': (-138.0, 0.0, 0.0),
       'thigh.R': (98.0, 0.0, 0.0), 'shin.R': (40.0, 0.0, 0.0), 'foot.R': (-138.0, 0.0, 0.0)}
w = R.fk(key)
for j in ('shin.L', 'foot.L', 'shin.R', 'foot.R'):
    g = R.NAMES.index(j)
    fwd = w[g][:3, :3] @ [0, 0, -1.0]
    print(j, 'local forward in body', np.round(fwd, 2), 'world pos', np.round(w[g][:3, 3], 3))
print()
mr = R.fk({}, hip_y=0.0)
for j in ('shin.L', 'foot.L', 'shin.R', 'foot.R', 'thigh.L', 'thigh.R'):
    g = R.NAMES.index(j)
    print(j, 'REST', np.round(mr[g][:3, 3], 3), 'fwd', np.round(mr[g][:3, :3] @ [0, 0, -1.0], 2), 'parent', R.NAMES[R.PARENT[g]])
