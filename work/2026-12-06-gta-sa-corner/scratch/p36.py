import sys
import numpy as np
sys.path.insert(0,'kit')
import seat_margin as S
orig = S.measure_inmemory
def wrap(who):
    if who == 'carl':
        import cast, animate as A, cast_export as CE
        fig = cast.Figure(**S.SPECS[who]); fig.assemble()
        prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
        W0 = A.seated_world(A.sit_key(0,0,0))
        P0 = CE.skin_world(prim, W0)
        print('  P0 min', float(P0[:,1].min()), 'hips', W0[1][1,3])
        out = orig(who)
        return out
    return orig(who)
S.measure_inmemory = wrap
S.main.__globals__['measure_inmemory'] = wrap
sys.argv=['x']
S.main()
