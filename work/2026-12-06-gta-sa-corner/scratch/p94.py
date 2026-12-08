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
for ad in (0, 20, 40, 60):
    k = A.sit_key(0, 0, 0)
    k['thigh.L'] = (90.0, ad, 0.0)
    k['thigh.R'] = (90.0, -ad, 0.0)
    W = A.seated_world(k)
    V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
    print('yaw %2d: foot.L z %.2f x %.2f | foot.R z %.2f x %.2f | sole y %.3f, crown %.3f'
          % (ad, W[16][2, 3], W[16][0, 3], W[19][2, 3], W[19][0, 3], V[:, 1].min(), V[:, 1].max()))
