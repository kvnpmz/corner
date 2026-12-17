import sys; sys.path.insert(0, 'src')
import numpy as np
import body as bodymod, wardrobe as wardmod
B = bodymod.Body(); W = wardmod.Wardrobe(B)
lab = W.vlabel if hasattr(W, 'vlabel') else None
p = B.unscaled * 1000
body_v = np.unique(B.faces)
q = p[body_v]
# slices below the jaw
for y0 in range(-200, -60, 10):
    s = q[(q[:, 1] > y0 - 3) & (q[:, 1] < y0 + 3) & (np.abs(q[:, 0]) < 90) & (q[:, 2] > -140) & (q[:, 2] < 140)]
    if len(s) == 0: continue
    mid = s[np.abs(s[:, 0]) < 6]
    side = s[np.abs(s[:, 2] - np.median(s[:, 2])) < 15]
    print(f"y={y0:5d} n={len(s):4d} z[min,max]={s[:,2].min():6.1f},{s[:,2].max():6.1f}  mid z={np.sort(mid[:,2]).round(0) if len(mid) else '-'}  x max={np.abs(s[:,0]).max():5.1f}")
