import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R
k = A.sit_key(0, 0, 0)
print({x: k[x] for x in ('hips', 'thigh.L', 'shin.L', 'foot.L', 'thigh.R', 'shin.R', 'foot.R')})
w = R.fk(k)
for j in ('hips', 'thigh.L', 'shin.L', 'foot.L', 'thigh.R', 'shin.R', 'foot.R'):
    print(j, np.round(w[R.NAMES.index(j)][:3, 3], 3), 'rot Y', np.round(w[R.NAMES.index(j)][:3, :3] @ [0, 1.0, 0], 2))
