import sys
import numpy as np
sys.path.insert(0, 'kit')
import animate as A
import cast_rig as R

idx = {n: i for i, n in enumerate(R.NAMES)}
for label, W in (('sit', A.seated_world(A.sit_key(0, 0, 0))),):
    print(label, 'hips', np.round(W[idx['hips']][:3, 3], 3), 'footL', np.round(W[idx['foot.L']][:3, 3], 3),
          'head', np.round(W[idx['head']][:3, 3], 3), 'chest', np.round(W[idx['chest']][:3, 3], 3))
    key = A.sit_key(0, 0, 0)
    print('  key', {k: (np.round(v, 1) if isinstance(v, (tuple, list)) else v) for k, v in key.items()})
    w0 = R.fk(key)
    print('  fk (no lower) hips', np.round(w0[idx['hips']][:3, 3], 3))
