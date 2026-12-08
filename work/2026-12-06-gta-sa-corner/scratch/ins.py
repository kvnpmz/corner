import sys, collections
import numpy as np
sys.path.insert(0, 'kit')
import cast
import cast_export as E
import cast_rig as R

fig = cast.Figure('carl')
fig.assemble()
prims = []
# rebuild the prims exactly as export() does, without writing
import glb
w = glb.Writer()
for mi, key in enumerate(("skin", "shirt", "trousers", "hair", "shoe")):
    sel = np.where(fig.FM == mi)[0]
    if not len(sel):
        continue
    tri = fig.F[sel]
    corn = tri
    cv = fig.V[corn.reshape(-1)]
    prim = {"key": key, "P": cv, "REST": fig.V[corn.reshape(-1)],
            "J": fig.J[corn.reshape(-1)]}
    Wp = fig.W[corn.reshape(-1)]
    order = np.argsort(-Wp, axis=1, kind="stable")[:, :2]
    j0 = np.take_along_axis(prim["J"], order, 1)
    w0 = np.take_along_axis(Wp, order, 1)
    s = w0.sum(axis=1, keepdims=True)
    w0 = w0 / np.maximum(s, 1e-6)
    n = len(cv)
    prim["J"] = np.stack([j0[:, 0], j0[:, 1], np.zeros(n, np.uint8), np.zeros(n, np.uint8)], 1)
    prim["W"] = np.stack([w0[:, 0], w0[:, 1], np.zeros(n), np.zeros(n)], 1)
    prims.append(prim)

for k, prim in enumerate(prims):
    J = np.asarray(prim['J']).astype(int)
    Wm = np.asarray(prim['W'])
    j0 = Wm.argmax(1)
    print(prim['key'], 'primary joint', dict(collections.Counter(J[np.arange(len(J)), j0].tolist())))

for b in (0, 12, 24, 36):
    wb = R.fk(E.A.bones_of(E.A.walk_at(b / 30.0, E.A.WALK['cycle'] / 30.0)))
    print('frame', b)
    for prim in prims:
        sw = E.skin_world(prim, wb)
        mv = np.linalg.norm(sw - prim['P'], axis=1)
        print('  ', prim['key'], 'moved mean %.3f max %.3f  ymin %.3f' % (mv.mean(), mv.max(), sw[:, 1].min()))
