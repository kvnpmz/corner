import sys
import numpy as np
sys.path.insert(0, 'kit')
import animate as A
import cast_rig as R

idx = {n: i for i, n in enumerate(R.NAMES)}
PAN = 0.69


def tryit(th, kn):
    key = A.sit_key(0, 0, 0)
    for s in ('L', 'R'):
        key['thigh.' + s] = (th, 0, 0)
        key['shin.' + s] = (-kn, 0, 0)
        key['foot.' + s] = (kn - th, 0, 0)
    w = A.seated_world(key)
    hip = w[idx['hips']][:3, 3]
    f = w[idx['foot.L']]
    sole = (f @ [0, R.SOLE_Y, 0, 1])[:3]
    toe = (f @ [0, R.SOLE_Y, R.TOE_Z, 1])[:3]
    heel = (f @ [0, R.SOLE_Y, R.HEEL_Z, 1])[:3]
    # raise the body by (pan - sole y) so the sole lies on the pan
    dy = PAN - sole[1]
    crown = w[idx['head']][1, 3] + R.CROWN + dy
    return 'th %3d kn %3d  hip %.3f crown %.3f  knee (y %.3f fwd %.3f)  ankle (y %.3f fwd %.3f)  sole y %.3f (toe %.3f heel %.3f)' % (
        th, kn, hip[1] + dy, crown, w[idx['shin.L']][1, 3] + dy, -w[idx['shin.L']][2, 3],
        w[idx['foot.L']][1, 3] + dy, -w[idx['foot.L']][2, 3], sole[1] + dy, toe[1] + dy, heel[1] + dy)


print('PAN', PAN, 'hip target 0.27')
for th in (80, 85, 90, 95, 100):
    for kn in (30, 40, 50, 60):
        print(tryit(th, kn))
