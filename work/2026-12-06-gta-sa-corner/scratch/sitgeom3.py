import sys
import numpy as np
sys.path.insert(0, 'kit')
import cast_rig as R
import cast

fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D',
                  trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()

def wfun(th, kn, hy):
    key = {'hips': (2, 0, 0)}
    for s in ('L', 'R'):
        key['thigh.' + s] = (th, 0, 0)
        key['shin.' + s] = (kn, 0, 0)
        key['foot.' + s] = (th - kn, 0, 0)
    return R.fk(key, hip_y=hy)

idx = {n: i for i, n in enumerate(R.NAMES)}
for th in range(70, 100, 4):
    for kn in (84, 88, 92):
        w = wfun(th, kn, 0.44)
        hip = w[idx['hips']][:3, 3]
        foot = w[idx['foot.L']][:3, 3]
        planted = np.array([0.10, 0.19, -0.60]) - foot
        lower = np.eye(4)
        lower[:3, 3] = planted
        W = [lower @ m for m in w]
        # skin
        M = np.array([m @ np.linalg.inv(r) for m, r in zip(W, R.fk({}, hip_y=0.0))])
        P = fig.V
        j0 = np.argmax(fig.W, 1)
        w0 = fig.W[np.arange(len(P)), j0]
        out = np.einsum('nij,nj->ni', M[j0][:, :3, :3], P) + M[j0][:, :3, 3]
        head = out[:fig.head_verts]
        trou = out[fig.FM[np.unique(fig.F[fig.FM == 2])]]
        print('th %2d kn %d  crown %.3f  hipy %.3f  soles %.3f  knee_fwd %.3f  ankle_fwd %.3f'
              % (th, kn, head[:, 1].max(), W[idx['hips']][1, 3], out[:, 1].min(),
                 -W[idx['shin.L']][2, 3], -W[idx['foot.L']][2, 3]))
