
import sys
import numpy as np
sys.path.insert(0,'kit')
import animate as A, cast_rig as R, cast_export as CE, cast
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D', trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
W = A.seated_world(A.sit_key(0,0,0), hip_y=0.92)
V = CE.skin_world(prim, W)
print('min y', V[:,1].min(), 'at', V[V[:,1].argmin()].round(3))
low = V[:,1] < 0.5
print('low pts', V[low].round(3)[:10])
print('desired dy', 0.69 - V[:,1].min())
