import os, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path[:0] = [str(root / 'engine'), str(root / 'src')]
import numpy as np
from rig import Cast
for w in ['M', 'D']:
    c = Cast(w)
    p, n, uv, j, wt, f = c.geo[0]
    # head vertices
    hp = p[(p[:, 1] > 0.65) & (p[:, 2] > -0.05)]
    print('===', w, 'head verts', len(hp), 'bbox', hp.min(0).round(3), hp.max(0).round(3))
    # front-facing central verts
    front = hp[(hp[:, 2] > 0.08)]
    for y0, y1, label in [(0.86, 0.95, 'top'), (0.825, 0.86, 'brow'), (0.79, 0.825, 'eyes'), (0.765, 0.79, 'nose'), (0.735, 0.765, 'mouth'), (0.70, 0.735, 'chin'), (0.66, 0.70, 'jaw')]:
        sel = front[(front[:, 1] >= y0) & (front[:, 1] < y1)]
        if len(sel):
            print(f'{label:6s} n={len(sel):3d} zmax={sel[:,2].max():.3f} at x={sel[np.argmax(sel[:,2]),0]:.3f} y={sel[np.argmax(sel[:,2]),1]:.3f} xrange=({sel[:,0].min():.3f},{sel[:,0].max():.3f})')
    # widest head x
    print('max |x| head:', np.abs(hp[:,0]).max(), 'at', hp[np.argmax(np.abs(hp[:,0]))])
    # eye centers and mouth center z
    for k in (2,3):
        e=c.geo[k][0]; print('eye', k, e.mean(0).round(4), 'radius', (e.max(0)-e.min(0)).round(4))
    # find surface z near mouth center x=0.005,y=0.745
    d = np.abs(hp[:,0]-0.005) + np.abs(hp[:,1]-0.745)
    print('near mouth pt', hp[np.argmin(d)].round(3))
    d = np.abs(hp[:,0]-0.005) + np.abs(hp[:,1]-0.785)
    print('near nose pt', hp[np.argmin(d)].round(3))
