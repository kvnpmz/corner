import sys
sys.path.insert(0, 'kit')
import numpy as np
import cast_rig as R
k = A = None
import animate
A = animate
import cast
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
am = fig.W.argmax(1)
res = []
for th in range(70, 121, 2):
    for sh in range(40, 140, 5):
        key = {'hips': (2.0, 0.0, 0.0),
               'thigh.L': (th, 0.0, 0.0), 'thigh.R': (th, 0.0, 0.0),
               'shin.L': (sh, 0.0, 0.0), 'shin.R': (sh, 0.0, 0.0),
               'foot.L': (th - sh, 0.0, 0.0), 'foot.R': (th - sh, 0.0, 0.0)}
        w = R.fk(key)
        foot = w[R.NAMES.index('foot.L')]
        # the shoe: rest verts of joint 16
        P = fig.V[am == 16]
        Vk = (foot[:3, :3] @ P.T).T + foot[:3, 3]
        sole_y = Vk[:, 1].min()
        # lowest only counts if the sole is flat: the foot's Y weight on a rest sole point
        flat = abs(float(foot[1, 1]))
        hd = w[R.NAMES.index('head')][1, 3] + R.CROWN
        # hip over the soles when the soles sit on 0 (drop the body by sole_y) at rest hip 0.92
        res.append((abs(flat - 1.0) + abs(Vk[:, 1].max() - 0.113 - Vk[:, 1].min()) * 0.5, th, sh,
                    round(sole_y, 3), round(-foot[2, 3], 3), round(-w[R.NAMES.index('shin.L')][2, 3], 3),
                    round(hd - sole_y, 3)))
res.sort()
for r in res[:6]:
    print('score %.3f th %d sh %d sole_y %.3f ankle_fwd %.3f knee_fwd %.3f crown-over-soles %.3f' % r)
