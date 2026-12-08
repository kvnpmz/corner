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
for ft in (40, 60, 80, 90, 100, 120, 140):
    k = A.sit_key(0, 0, 0)
    k['foot.L'] = (ft, 0.0, 0.0)
    k['foot.R'] = (ft, 0.0, 0.0)
    W = A.seated_world(k)
    f = W[R.NAMES.index('foot.L')]
    P = fig.V[am == 16]
    Vk = (f[:3, :3] @ P.T).T + f[:3, 3]
    print('foot %3d: sole y span %.3f (min %.3f max %.3f) toe y %.3f heel y %.3f  fwd(rot) %s'
          % (ft, Vk[:, 1].max() - Vk[:, 1].min(), Vk[:, 1].min(), Vk[:, 1].max(),
             Vk[Vk[:, 2].argmin(), 1], Vk[Vk[:, 2].argmax(), 1], np.round(-(f[:3, :3] @ [0, 0, -1.0])[2], 2)))
