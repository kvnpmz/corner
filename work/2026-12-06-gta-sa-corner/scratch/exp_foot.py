import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'kit'))
import numpy as np
from PIL import Image
import cast, preview
fig = cast.Figure(name='probe', height=1.82, build='average', skin='dark', shirt='#C8C4B8', trousers='#38495E', hair='#1E1611', shoe='#241F1A', seed=3, v2=None)
fig.assemble()
prims = []
for (pv, pf, uv, key) in fig.parts:
    if key not in ('shoe', 'trousers'):
        continue
    c = {'shoe': (0.9, 0.25, 0.15), 'trousers': (0.45, 0.55, 0.85)}[key]
    prims.append({'P': pv.astype(np.float64), 'F': pf, 'UV': None, 'C': c})
tiles = []
for yaw in (90, 0):
    img = preview.render(prims, None, 360, 300, yaw, 4, 900, 180, 150, target=(0.09, 0.08, 0), dist=0.9, shade=False, ymin=0.0, ymax=0.5)
    tiles.append((img * 255).astype(np.uint8))
Image.fromarray(np.concatenate(tiles, 1)).save('scratch/fix/anim/foot_new.png')
V = fig.V
m = (V[:, 1] < 0.02) & (V[:, 0] > 0.03)
print('sole L z', V[m, 2].min(), V[m, 2].max(), 'foot low y', V[m, 1].min())
