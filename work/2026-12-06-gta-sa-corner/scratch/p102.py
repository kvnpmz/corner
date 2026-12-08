import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R
import cast
import cast_export as CE
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
am = fig.W.argmax(1)
best = None
for th in range(95, 141, 2):
    for sh in range(-110, -40, 2):
        for ft in range(40, 130, 5):
            k = A.sit_key(0, 0, 0)
            for s in ('L', 'R'):
                k['thigh.' + s] = (th, 0.0, 0.0)
                k['shin.' + s] = (sh, 0.0, 0.0)
                k['foot.' + s] = (ft, 0.0, 0.0)
            W = A.seated_world(k)
            knee = W[R.NAMES.index('shin.L')]
            ank = W[R.NAMES.index('foot.L')]
            # the knee forward and at or above the hip, the ankle 0.15..0.30 below the knee and
            # 0.30..0.55 ahead of the hip (the shin hangs over the pan, a bit ahead)
            if not (-knee[2, 3] > 0.30 and knee[1, 3] > 0.92 - 0.02):
                continue
            drop = knee[1, 3] - ank[1, 3]
            if not (0.15 < drop < 0.32):
                continue
            f = W[R.NAMES.index('foot.L')]
            P = fig.V[am == 16]
            Vk = (f[:3, :3] @ P.T).T + f[:3, 3]
            flat = abs(float(f[1, 1]) - 1.0) + abs(float(Vk[:, 1].max() - Vk[:, 1].min()) - 0.113) * 0.3
            toe = Vk[Vk[:, 2].argmin()]
            if flat > 0.02 or toe[1] > Vk[:, 1].min() + 0.02:
                continue
            soles = Vk[:, 1].min()
            top = None
            score = abs(drop - 0.24) + abs(-ank[2, 3] - 0.43) + flat
            if best is None or score < best[0]:
                best = (score, th, sh, ft, round(-knee[2, 3], 2), round(knee[1, 3], 2),
                        round(-ank[2, 3], 2), round(ank[1, 3], 2), round(flat, 3), round(soles, 3))
print(best)
if best:
    _, th, sh, ft = best[:4]
    k = A.sit_key(0, 0, 0)
    for s in ('L', 'R'):
        k['thigh.' + s] = (th, 0.0, 0.0)
        k['shin.' + s] = (sh, 0.0, 0.0)
        k['foot.' + s] = (ft, 0.0, 0.0)
    W = A.seated_world(k)
    V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
    body = np.unique(fig.F[np.isin(fig.FM, [0, 1, 2, 3])])
    print('posed: soles %.3f body crown %.3f (over hip %.3f)' % (V[:, 1].min(), V[body, 1].max(),
          V[body, 1].max() - W[1][1, 3]))
