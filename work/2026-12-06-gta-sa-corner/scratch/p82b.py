import sys
sys.path.insert(0, 'kit')
import numpy as np
import cast, cast_rig as R
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
am = fig.W.argmax(1)
res = []
for th in range(60, 101, 2):
    for sh in range(50, 101, 2):
        key = {'hips': (2.0, 0.0, 0.0),
               'thigh.L': (th, 0.0, 0.0), 'thigh.R': (th, 0.0, 0.0),
               'shin.L': (sh, 0.0, 0.0), 'shin.R': (sh, 0.0, 0.0),
               'foot.L': (th + sh, 0.0, 0.0), 'foot.R': (th + sh, 0.0, 0.0)}
        w = R.fk(key)
        knee = w[R.NAMES.index('shin.L')][:3, 3]
        if knee[1] > 0.96 or not (0.30 < -knee[2] < 0.48):
            continue
        f = w[R.NAMES.index('foot.L')]
        P = fig.V[am == 16]
        Vk = (f[:3, :3] @ P.T).T + f[:3, 3]
        flat = abs(float(f[1, 1]) - 1.0) + abs(float(Vk[:, 1].max() - Vk[:, 1].min()) - 0.113) * 0.3
        if flat > 0.02:
            continue
        soles = Vk[:, 1].min()
        hy = 0.92 - soles
        crown = 1.578 - soles + 0.30
        res.append((abs((crown - hy) - 0.845), th, sh, round(hy, 3), round(crown, 3),
                    round(-f[2, 3], 3), round(-knee[2], 3), round(flat, 3)))
res.sort()
for r in res[:6]:
    e, th, sh, hy, cr, af, kf, fl = r
    print('err %.3f th %d sh %d | hip %.3f crown %.3f (over hip %.3f) ankle_fwd %.3f knee_fwd %.3f flat %.3f' % (e, th, sh, hy, cr, cr - hy, af, kf, fl))
print('n flat knee fwd', len(res))
