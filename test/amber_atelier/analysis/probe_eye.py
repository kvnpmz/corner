import os, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path[:0] = [str(root / 'engine'), str(root / 'src')]
import numpy as np
from rig import Cast
c = Cast('M')
p, n, uv, j, wt, f = c.geo[0]
# boundary edges in face region (head)
from collections import defaultdict
edges = defaultdict(int)
for tri in f:
    for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
        k = (min(a, b), max(a, b)); edges[k] += 1
bnd = [k for k, v in edges.items() if v == 1]
bp = np.array([[p[a] + p[b]] for a, b in []] ) if False else None
# group boundary verts near face front
head_b = set()
for a, b in bnd:
    for i in (a, b):
        if p[i,1] > 0.68 and p[i,2] > 0.05:
            head_b.add(i)
print('head boundary verts:', len(head_b))
for i in sorted(head_b, key=lambda i: (round(p[i,0],2), round(p[i,1],2))):
    print(i, np.round(p[i]*1000, 1), 'n', np.round(n[i],2))
# eyeball geometry details
for k in (2,3):
    pp = c.geo[k][0]; print('eye', k, 'verts', len(pp), 'bbox', np.round(pp.min(0)*1000,1), np.round(pp.max(0)*1000,1))
