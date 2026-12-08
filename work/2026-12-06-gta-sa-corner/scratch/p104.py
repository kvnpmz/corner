import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R
for th in (100, 110, 120, 130):
    for sh in (-40, -60, -77, -90, -110):
        k = A.sit_key(0, 0, 0)
        for s in ('L', 'R'):
            k['thigh.' + s] = (th, 0.0, 0.0)
            k['shin.' + s] = (sh, 0.0, 0.0)
            k['foot.' + s] = (0.0, 0.0, 0.0)
        W = A.seated_world(k)
        kn = W[R.NAMES.index('shin.L')][:3, 3]
        an = W[R.NAMES.index('foot.L')][:3, 3]
        print('th %d sh %4d: knee(y %.2f fwd %.2f) ankle(y %.2f fwd %.2f) drop %.2f' % (th, sh, kn[1], -kn[2], an[1], -an[2], kn[1] - an[1]))
