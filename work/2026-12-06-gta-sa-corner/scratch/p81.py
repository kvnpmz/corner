import sys
sys.path.insert(0, 'kit')
import numpy as np
import cast_rig as R
k = {'hips': (0, 0, 0),
     'thigh.L': (90, 0, 0), 'shin.L': (-66, 0, 0), 'foot.L': (0, 0, 0),
     'thigh.R': (-90, 0, 0), 'shin.R': (-66, 0, 0), 'foot.R': (0, 0, 0)}
w = R.fk(k)
for j in ('thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'foot.L', 'foot.R'):
    g = R.NAMES.index(j)
    print(j, 'fwd-point (body -z)', np.round(w[g][:3, :3] @ [0, 0, -1.0], 2), 'pos', np.round(w[g][:3, 3], 2))
print()
print('foot.L rest local +z in body:', np.round(R.REST[R.NAMES.index('foot.L')], 3))
