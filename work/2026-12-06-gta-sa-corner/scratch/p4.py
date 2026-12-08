
import sys, collections
import numpy as np
sys.path.insert(0,'kit')
import cast, cast_rig as R
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D', trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
am = fig.W.argmax(1); J = fig.J[np.arange(len(am)), am]
print(collections.Counter(J.tolist()))
for j in (16,19):
    V = fig.V[J==j]; print(j, len(V), V.min(0).round(3) if len(V) else None, V.max(0).round(3) if len(V) else None)
print('min y at', fig.V[fig.V[:,1].argmin()])
