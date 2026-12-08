import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R
for th in (60, 70, 80, 90):
    for sh in (20, 40, 60, 80):
        for ft in (0, 30, 60):
            key = {'thigh.L': (th, 0.0, 0.0), 'shin.L': (sh, 0.0, 0.0), 'foot.L': (ft, 0.0, 0.0)}
            w = R.fk(key)
            p = w[R.NAMES.index('foot.L')][:3, 3]
            print('th %3d sh %3d ft %3d  ankle y %.3f fwd %.3f' % (th, sh, ft, p[1], -p[2]))
