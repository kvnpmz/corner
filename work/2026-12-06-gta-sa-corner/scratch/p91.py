import sys
sys.path.insert(0, 'kit')
import numpy as np
import cast_rig as R
import cast
import cast_export as CE

fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
am = fig.W.argmax(1)
shoeL = fig.V[am == 16]
res = []
for th in range(-20, 121, 2):
    for kn in range(-150, 40, 2):
        key = {'thigh.L': (th, 0.0, 0.0), 'thigh.R': (th, 0.0, 0.0),
               'shin.L': (kn, 0.0, 0.0), 'shin.R': (kn, 0.0, 0.0),
               'foot.L': (0.0, 0.0, 0.0), 'foot.R': (0.0, 0.0, 0.0)}
        W = R.fk(key)
        knee = W[R.NAMES.index('shin.L')]
        ank = W[R.NAMES.index('foot.L')]
        foot = W[R.NAMES.index('foot.L')]
        # the ankle below the knee (a shin hanging down), the knee at hip height and forward
        if not (knee[1, 3] - ank[1, 3] > 0.12 and knee[1, 3] > 0.80):
            continue
        Vk = (foot[:3, :3] @ shoeL.T).T + foot[:3, 3]
        flat = abs(Vk[:, 1].max() - Vk[:, 1].min() - 0.113)
        sole_z = Vk[:, 2].mean()
        if sole_z > -0.15:          # the shoe points forward (a shoe toe at the -z side)
            continue
        res.append((flat, th, kn, round(knee[1, 3], 2), round(-knee[2, 3], 2), round(ank[1, 3], 2),
                    round(-ank[2, 3], 2), round(sole_z, 2)))
res.sort()
for r in res[:10]:
    print('flat %.3f th %4d kn %4d | knee y %.2f fwd %.2f | ankle y %.2f fwd %.2f | shoe z %.2f' % r)
print('n', len(res))
