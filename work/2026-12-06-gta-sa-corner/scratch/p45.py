import sys
import numpy as np
sys.path.insert(0,'kit')
import seat_margin as S, cast, animate as A, cast_export as CE, cast_rig as R
fig = cast.Figure(**S.SPECS['carl']); fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
W0 = A.seated_world(A.sit_key(0,0,0))
P0 = np.asarray(CE.skin_world(prim, W0), np.float64).reshape(-1,3)
lift = S.FLOOR_PAN - float(P0[:,1].min())
W = []
for m in W0:
    m = np.array(m, np.float64).copy(); m[1,3] += lift; W.append(m)
P1 = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1,3)
print('lift', lift, 'hips', W[1][1,3], 'P0 min', P0[:,1].min(), 'P1 min', P1[:,1].min())
d = P1 - P0
print('dy stats', d[:,1].min(), d[:,1].max(), (d[:,1] > 0.5).sum(), len(d))
print('largest dy points', P0[(d[:,1] > 1.0)][:5], d[(d[:,1] > 1.0)][:5,1])
