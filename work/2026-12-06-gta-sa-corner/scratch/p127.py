import sys
sys.path.insert(0, 'kit')
import numpy as np
import cast, cast_export as CE
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
am = fig.W.argmax(1)
# the local frame of the shoe under its joint: printed by binding each foot joint to a 45 deg pitch
import animate as A
k = A.sit_key(0, 0, 0)
k['thigh.L'] = (90.0, 0.0, 0.0)
k['shin.L'] = (-90.0, 0.0, 0.0)
k['foot.L'] = (45.0, 0.0, 0.0)
W = A.seated_world(k)
V = CE.skin_world(prim, W)
m = am == 16
# which part of the shoe rises as the foot pitches +45?
base = A.sit_key(0, 0, 0)
base['thigh.L'] = (90.0, 0.0, 0.0)
base['shin.L'] = (-90.0, 0.0, 0.0)
base['foot.L'] = (0.0, 0.0, 0.0)
V0 = CE.skin_world(prim, A.seated_world(base))
d = V[m, 1] - V0[m, 1]
toe = fig.V[m][:, 2].argmin()
heel = fig.V[m][:, 2].argmax()
print('rest toe z', fig.V[m][toe, 2], 'rose by', round(d[toe], 3), '| heel z', fig.V[m][heel, 2], 'rose by', round(d[heel], 3))
print('mean dy', d.mean())
