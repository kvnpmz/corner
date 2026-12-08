import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R

k = {'hips': (2.0, 0.0, 0.0), 'spine': (2.0, 0.0, 0.0), 'chest': (14.0, 0.0, 0.0),
     'neck': (-2.0, 0.0, 0.0), 'head': (-11.2, 0.0, 0.0),
     'thigh.L': (90.0, 0.0, 0.0), 'thigh.R': (-90.0, 0.0, 0.0),
     'shin.L': (-90.0, 0.0, 0.0), 'shin.R': (90.0, 0.0, 0.0),
     'foot.L': (0.0, 0.0, 0.0), 'foot.R': (0.0, 0.0, 0.0)}
w = R.fk(k)
for j in ('hips', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'foot.L', 'foot.R', 'head'):
    print(j, np.round(w[R.NAMES.index(j)][:3, 3], 3))
print('foot.L rot Y', np.round(w[16][:3, :3] @ [0, 1, 0], 2))
for j in ('thigh.L', 'thigh.R'):
    print(j, 'rest', np.round(R.REST[R.NAMES.index(j)], 3))
