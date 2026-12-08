import sys
import numpy as np
sys.path.insert(0,'kit')
import cast
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D', trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
V = fig.V
seg = fig.segments
print('n seg', len(seg), 'seg0', seg[0][0], seg[0][1])
for vi in range(3):
    p = V[vi]
    d = []
    for (a, b, nm) in seg:
        ab = b - a
        t = np.clip(np.dot(p - a, ab) / max(1e-9, np.dot(ab, ab)), 0.0, 1.0)
        d.append(np.linalg.norm(p - (a + ab * t)))
    print(vi, p.round(2), np.round(d, 2))
