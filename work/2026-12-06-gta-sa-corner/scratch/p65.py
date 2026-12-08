import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R
k = A.sit_key(0, 0, 0)
w = R.fk(k)
for j in ('hips', 'thigh.L', 'shin.L', 'foot.L', 'head'):
    print(j, np.round(w[R.NAMES.index(j)][:3, 3], 3))
f = w[R.NAMES.index('foot.L')]
sole = (f @ [0, R.SOLE_Y, 0, 1.0])[:3]
print('sole centre', np.round(sole, 3), 'sole rot row y', np.round(f[1, :3], 3))
