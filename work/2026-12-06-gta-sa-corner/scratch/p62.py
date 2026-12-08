import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R

for th, kn in ((-100, 30), (-100, -30), (-95, -20), (-90, -30), (100, -30), (100, 30)):
    key = {'hips': (2.0, 0.0, 0.0),
           'thigh.L': (th, 0.0, 0.0), 'thigh.R': (th, 0.0, 0.0),
           'shin.L': (kn, 0.0, 0.0), 'shin.R': (kn, 0.0, 0.0),
           'foot.L': (-(th + kn) / 4.0, 0.0, 0.0), 'foot.R': (-(th + kn) / 4.0, 0.0, 0.0)}
    w = R.fk(key)
    f = np.round(w[R.NAMES.index('foot.L')][:3, 3], 3)
    k = np.round(w[R.NAMES.index('shin.L')][:3, 3], 3)
    print('th %4d kn %3d  knee(y %.3f fwd %.3f)  ankle(y %.3f fwd %.3f)' % (th, kn, k[1], -k[2], f[1], -f[2]))
