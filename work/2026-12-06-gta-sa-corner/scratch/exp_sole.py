import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'kit'))
import numpy as np
import cast
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#C8C4B8', trousers='#38495E', hair='#1E1611', shoe='#241F1A', seed=3, v2=None)
fig.assemble()
for V, F, UV, key in fig.parts:
    if key != 'shoe':
        continue
    print('shoe x', round(float(V[:, 0].min()), 3), round(float(V[:, 0].max()), 3),
          'y', round(float(V[:, 1].min()), 3), round(float(V[:, 1].max()), 3),
          'zmin', round(float(V[:, 2].min()), 3), round(float(V[:, 2].max()), 3), 'n', len(V))
# where is forward for the shoe: the toe (front, -z) should be the low box? check the foot bone
