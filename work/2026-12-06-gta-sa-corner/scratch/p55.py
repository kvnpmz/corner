import sys
sys.path.insert(0, 'kit')
import numpy as np
import seat_margin as S
import cast
import animate as A
import cast_export as CE
fig = cast.Figure(**S.SPECS['carl'])
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
W = A.seated_world(A.sit_key(0, 0, 0))
print('hips', W[1][1, 3], 'foot joint', np.round(W[16][:3, 3], 3), 'head', np.round(W[5][:3, 3], 3))
V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
print('soles', round(float(V[:, 1].min()), 3), 'max', round(float(V[:, 1].max()), 3))
print('lowest vert', V[V[:, 1].argmin()].round(3), 'highest', V[V[:, 1].argmax()].round(3))
own = fig.W.argmax(1)
lo = own[V[:, 1].argmin()]
print('lowest vert joint', lo, 'highest joint', own[V[:, 1].argmax()])
