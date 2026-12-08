import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R

best = []
for th in range(40, 120, 2):
    for kn in range(-60, 10, 2):
        key = {'hips': (2.0, 0.0, 0.0),
               'thigh.L': (th, 0.0, 0.0), 'thigh.R': (th, 0.0, 0.0),
               'shin.L': (kn, 0.0, 0.0), 'shin.R': (kn, 0.0, 0.0),
               'foot.L': (0.0, 0.0, 0.0), 'foot.R': (0.0, 0.0, 0.0)}
        w = R.fk(key)
        f = R.pt(w, 'foot.L', (0, R.ANKLE_Y, 0))          # the ankle point above the sole
        k = w[R.NAMES.index('shin.L')][:3, 3]
        # want: ankle 0.236 below the hip joint (y 0.92-0.236) and 0.55 ahead; knee above it
        e = ((f[1] - (0.92 - 0.236)) ** 2 + (f[2] + 0.55) ** 2) ** 0.5 + max(0.0, f[1] - k[1]) * 0.5
        best.append((e, th, kn, round(f[1], 3), round(-f[2], 3), round(k[1], 3), round(-k[2], 3)))
best.sort()
for b in best[:5]:
    print('err %.3f th %d kn %d ankle(y %.3f fwd %.3f) knee(y %.3f fwd %.3f)' % b)
