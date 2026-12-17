import sys; sys.path.insert(0, '/workspace/test/inkwell/src')
import numpy as np
import character as C
ch = C.Character()
p = ch.rest
body = np.unique(ch.fv.ravel())
q = p[body]
mid = q[(np.abs(q[:, 0]) < 0.04) & (q[:, 2] > 0.6) & (q[:, 1] > 6.5) & (q[:, 1] < 8.6)]
mid = mid[np.argsort(-mid[:, 1])]
for y, z in mid[:, 1:3]:
    print(f"{y:.3f} {z:.3f}")
print('eye', ch.eye_l, ch.eye_r)
