import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R
res = []
for th in range(20, 101, 2):
    for sh in range(10, 141, 2):
        key = {'thigh.L': (th, 0.0, 0.0), 'shin.L': (sh, 0.0, 0.0)}
        w = R.fk(key)
        knee = w[R.NAMES.index('shin.L')][:3, 3]
        ank = w[R.NAMES.index('foot.L')][:3, 3]
        # the seat that reads: knee forward of the hip by 0.25-0.45 at hip height - 0.10..0;
        # ankle 0.20-0.32 below the knee (a shin hanging down to the pan), forward of the hip
        if not (0.15 < -knee[2] < 0.45 and 0.80 < knee[1] < 0.95):
            continue
        drop = knee[1] - ank[1]
        ahead = knee[2] - ank[2]
        if not (0.15 < drop < 0.35 and -0.10 < ahead < 0.35):
            continue
        res.append((abs(drop - 0.25) + abs(-knee[2] - 0.33), th, sh, round(knee[1], 3), round(-knee[2], 3),
                    round(ank[1], 3), round(-ank[2], 3)))
res.sort()
for r in res[:10]:
    print('s %.3f th %d sh %d | knee y %.3f fwd %.3f | ankle y %.3f fwd %.3f' % r)
print('n', len(res))
