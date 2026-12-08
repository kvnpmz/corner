import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast, cast_export as CE, cast_rig as R
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
am = fig.W.argmax(1)
for ftl, ftr in ((0, 0), (60, 60), (90, 90), (120, 120), (180, 180), (60, 120)):
    k = A.sit_key(0, 0, 0)
    k['thigh.L'] = (90.0, 0.0, 0.0)
    k['thigh.R'] = (-90.0, 0.0, 0.0)
    k['shin.L'] = (-90.0 if ftl is not None else -90.0, 0.0, 0.0)
    k['shin.R'] = (90.0, 0.0, 0.0)
    k['foot.L'] = (float(ftl), 0.0, 0.0)
    k['foot.R'] = (float(ftr), 0.0, 0.0)
    W = A.seated_world(k)
    V = CE.skin_world(prim, W)
    sl = am == 16
    sr = am == 19
    body = np.unique(fig.F[np.isin(fig.FM, [0, 1, 2, 3])])
    print('foot L/R %3d/%3d: shoe L y %.2f..%.2f z %.2f..%.2f | R y %.2f..%.2f | body crown %.3f | soles-any %.3f'
          % (ftl, ftr, V[sl, 1].min(), V[sl, 1].max(), V[sl, 2].min(), V[sl, 2].max(),
             V[sr, 1].min(), V[sr, 1].max(), V[body, 1].max(), V[:, 1].min()))
