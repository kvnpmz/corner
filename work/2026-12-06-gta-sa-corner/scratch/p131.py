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
for g in (0, 1, 5, 15, 16, 19, 18):
    m = am == g
    if m.any():
        print('joint', R.NAMES[g], m.sum(), 'rest y %.2f..%.2f z %.2f..%.2f' % (fig.V[m, 1].min(), fig.V[m, 1].max(), fig.V[m, 2].min(), fig.V[m, 2].max()))
for t in (0, 90, 180):
    k = A.sit_key(0, 0, 0)
    k['thigh.L'] = (90.0, 0.0, 0.0); k['thigh.R'] = (-90.0, 0.0, 0.0)
    k['shin.L'] = (-90.0, 0.0, 0.0); k['shin.R'] = (90.0, 0.0, 0.0)
    k['foot.L'] = (float(t), 0.0, 0.0); k['foot.R'] = (float(t), 0.0, 0.0)
    W = A.seated_world(k)
    V = CE.skin_world(prim, W)
    print('foot %d: joints head %.3f chest %.3f L(knee %.3f foot %.3f) R(knee %.3f foot %.3f) | soles %.3f crown %.3f'
          % (t, W[5][1, 3], W[3][1, 3], W[15][1, 3], W[16][1, 3], W[18][1, 3], W[19][1, 3], V[:, 1].min(), V[:, 1].max()))
