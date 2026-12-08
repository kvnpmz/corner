import sys
sys.path.insert(0, 'kit')
import numpy as np
import cast, cast_rig as R
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
am = fig.W.argmax(1)
res = []
for th in range(70, 111, 2):
    for sh in range(60, 131, 2):
        for ft in (th - sh, th + sh, 0.0, th - sh * 0.5):
            key = {'hips': (2.0, 0.0, 0.0),
                   'thigh.L': (th, 0.0, 0.0), 'thigh.R': (th, 0.0, 0.0),
                   'shin.L': (-sh, 0.0, 0.0), 'shin.R': (-sh, 0.0, 0.0),
                   'foot.L': (ft, 0.0, 0.0), 'foot.R': (ft, 0.0, 0.0)}
            w = R.fk(key)
            knee = w[R.NAMES.index('shin.L')][:3, 3]
            if knee[1] > 0.96 or -knee[2] > 0.5:
                continue
            f = w[R.NAMES.index('foot.L')]
            P = fig.V[am == 16]
            Vk = (f[:3, :3] @ P.T).T + f[:3, 3]
            flat = abs(float(f[1, 1]) - 1.0) + abs(float(Vk[:, 1].max() - Vk[:, 1].min()) - 0.113) * 0.3
            if flat > 0.02:
                continue
            # sole on the ground: soles y 0 -> hip 0.92 - sole_y; crown over that hip (crown joint y
            # 1.578 + 0.30 hair, rest); want crown over hip 0.845, knee not above hip
            hy = 0.92 - Vk[:, 1].min()
            crown = 1.578 - Vk[:, 1].min() + 0.30
            res.append((abs(crown - hy - 0.845), th, sh, ft, round(hy, 3), round(crown, 3),
                        round(-f[2, 3], 3), round(-knee[2], 3)))
res.sort()
for r in res[:6]:
    print('err %.3f th %d sh %d ft %.0f | hip %.3f crown %.3f (over hip %.3f) ankle_fwd %.3f knee_fwd %.3f'
          % (r[0], r[1], r[2], r[3], r[4], r[5], r[5] - r[4], r[6], r[7]))
