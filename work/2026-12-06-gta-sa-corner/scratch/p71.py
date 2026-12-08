import sys
sys.path.insert(0, 'kit')
import numpy as np
import cast, cast_rig as R, animate as A
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
am = fig.W.argmax(1)
for th, sh in ((90, 60), (90, 75), (84, 60), (90, 90)):
    key = {'hips': (2.0, 0.0, 0.0),
           'thigh.L': (th, 0.0, 0.0), 'thigh.R': (th, 0.0, 0.0),
           'shin.L': (-sh, 0.0, 0.0), 'shin.R': (-sh, 0.0, 0.0),
           'foot.L': (th - sh, 0.0, 0.0), 'foot.R': (th - sh, 0.0, 0.0)}
    w = R.fk(key)
    f = w[R.NAMES.index('foot.L')]
    P = fig.V[am == 16]
    Vk = (f[:3, :3] @ P.T).T + f[:3, 3]
    knee = w[R.NAMES.index('shin.L')][:3, 3]
    print('th %d sh %d: knee y %.3f fwd %.3f | ankle y %.3f fwd %.3f | shoe y %.3f..%.3f  rot row y %s'
          % (th, sh, knee[1], -knee[2], f[1, 3], -f[2, 3], Vk[:, 1].min(), Vk[:, 1].max(), np.round(f[1, :3], 2)))
