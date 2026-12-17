import sys; sys.path.insert(0, 'src')
import numpy as np
import body as bodymod, wardrobe as wardmod
B = bodymod.Body(); W = wardmod.Wardrobe(B)
vi = np.unique(W.parts[wardmod.HEAD])
p = B.unscaled[vi] * 1000
ix = B.index
cols = ['jaw', 'head', 'neck03', 'neck02', 'neck01']
sel = (np.abs(p[:, 0]) < 8)
order = np.argsort(-p[sel, 1])
for k in order:
    i = vi[sel][k]
    x, y, z = B.unscaled[i] * 1000
    if y > -60: continue
    print(f"y={y:7.1f} z={z:6.1f} x={x:5.1f} " + " ".join(f"{c}={B.W[i, ix[c]]:.2f}" for c in cols))
