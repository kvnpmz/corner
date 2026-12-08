import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R

k = A.sit_key(0, 0, 0)
w = R.fk(k)
h = R.NAMES.index('hips')
print('fk hips y', w[h][1, 3], 'REST', R.REST[h][1], 'SIT hip_y', A.SIT['hip_y'])
print('arg names', R.NAMES[:8])
print('k hips', k.get('hips'), 'thigh.L', k.get('thigh.L'), 'foot.L', k.get('foot.L'))
for j in ('root', 'hips', 'thigh.L', 'shin.L', 'foot.L', 'head'):
    print(j, np.round(w[R.NAMES.index(j)][:3, 3], 3))
