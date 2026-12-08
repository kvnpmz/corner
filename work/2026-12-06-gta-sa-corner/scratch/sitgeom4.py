import sys
import numpy as np
sys.path.insert(0, 'kit')
import cast_rig as R

idx = {n: i for i, n in enumerate(R.NAMES)}
for th, kn in ((84, 88), (84, 78), (84, 70)):
    key = {'hips': (2, 0, 0)}
    for s in ('L', 'R'):
        key['thigh.' + s] = (th, 0, 0)
        key['shin.' + s] = (kn, 0, 0)
        key['foot.' + s] = (th - kn, 0, 0)
    w = R.fk(key, hip_y=0.44)
    hip = w[idx['hips']]
    posed = w[idx['foot.L']]
    rest = R.fk({}, hip_y=0.0)[idx['foot.L']]
    D = posed @ np.linalg.inv(rest)
    for nm, p in (('joint', [0, 0, 0]), ('sole', [0, R.SOLE_Y, 0]), ('toe', [0, R.SOLE_Y, R.TOE_Z])):
        q = (D @ (list(p) + [1]))[:3]
        q2 = w[idx['foot.L']] @ (list(p) + [1])
        print('th %d kn %d %s  D-> %s  world-> %s' % (th, kn, nm, np.round(q, 3), np.round(q2[:3], 3)))
    print('  knee', np.round(w[idx['shin.L']][:3, 3], 3), 'ankle', np.round(posed[:3, 3], 3))
