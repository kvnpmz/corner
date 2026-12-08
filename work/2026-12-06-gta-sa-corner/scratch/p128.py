import sys
sys.path.insert(0, 'kit')
import numpy as np
import cast, cast_export as CE, animate as A
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
am = fig.W.argmax(1)
m = am == 16
for fv in (0, 44, 46, 90, 134, 136, 180):
    k = A.sit_key(0, 0, 0)
    k['foot.L'] = (float(fv), 0.0, 0.0)
    k['foot.R'] = (float(fv), 0.0, 0.0)
    V = CE.skin_world(prim, A.seated_world(k))
    print('foot %3d: shoeL min y %.3f  dy(toe) %.3f dy(heel) %.3f' % (fv, V[m, 1].min(),
          (V[m, 1] - V[am == 16, 1])[0], 0))
