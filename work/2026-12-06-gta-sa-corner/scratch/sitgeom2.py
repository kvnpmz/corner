import sys
import numpy as np
sys.path.insert(0, 'kit')
import cast_rig as R

kn = 88.0
key = {}
w = R.fk({}, hip_y=0.0)
print('rest hips', w[R.NAMES.index('hips')][:3, 3], 'hips joint at -0.10?')
# derive: hips at 0.44 -> hip_y; then thigh pitch th to bring foot joint to y 0.19 and z -0.60
for th in (60, 70, 80, 90, 100):
    for s in ('L', 'R'):
        key['thigh.' + s] = (th, 0, 0)
        key['shin.' + s] = (kn, 0, 0)
        key['foot.' + s] = (th - kn, 0, 0)
    key['hips'] = (2, 0, 0)
    w = R.fk(key, hip_y=0.44)
    f = w[R.NAMES.index('foot.L')]
    print('th %d knee(rel hip) %s foot %s' % (th, np.round(f[:3, 3], 3), np.round(w[R.NAMES.index('shin.L')][:3, 3], 3)))
