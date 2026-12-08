import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast, cast_export as CE
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
am = fig.W.argmax(1)
k = A.sit_key(0, 0, 0)
k['thigh.L'] = (90.0, 0.0, 0.0); k['thigh.R'] = (-90.0, 0.0, 0.0)
k['shin.L'] = (-90.0, 0.0, 0.0); k['shin.R'] = (90.0, 0.0, 0.0)
k['foot.L'] = (180.0, 0.0, 0.0); k['foot.R'] = (180.0, 0.0, 0.0)
W = A.seated_world(k)
V = CE.skin_world(prim, W)
for g in (16, 19):
    m = am == g
    print('shoe', g, 'y %.3f..%.3f z %.3f..%.3f x %.3f..%.3f' % (V[m, 1].min(), V[m, 1].max(), V[m, 2].min(), V[m, 2].max(), V[m, 0].min(), V[m, 0].max()))
print('lowest joint', am[V[:, 1].argmin()], V[V[:, 1].argmin()].round(3))
