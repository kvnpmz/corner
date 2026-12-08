import sys
sys.path.insert(0, 'kit')
import numpy as np
import cast_rig as R
import cast
import cast_export as CE

fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
am = fig.W.argmax(1)
for th, sh in ((0, -90), (0, 90), (90, -66), (-90, -66)):
    key = {'hips': (0.0, 0.0, 0.0),
           'thigh.L': (th, 0.0, 0.0), 'thigh.R': (th, 0.0, 0.0),
           'shin.L': (sh, 0.0, 0.0), 'shin.R': (sh, 0.0, 0.0),
           'foot.L': (0.0, 0.0, 0.0), 'foot.R': (0.0, 0.0, 0.0)}
    W = R.fk(key)
    V = CE.skin_world(dict(P=fig.V, JJ=fig.J, WW=fig.W), W)
    print('th %4d sh %4d: lowest joint %d at z %.3f y %.3f | foot.L z %.3f, foot.R z %.3f'
          % (th, sh, am[V[:, 1].argmin()], V[V[:, 1].argmin(), 2], V[:, 1].min(),
             W[16][2, 3], W[19][2, 3]))
