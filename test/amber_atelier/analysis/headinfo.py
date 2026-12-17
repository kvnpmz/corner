import os, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path[:0] = [str(root / 'engine'), str(root / 'src')]
import numpy as np, cv2
from PIL import Image
from rig import Cast

for w in ['M', 'D']:
    c = Cast(w)
    p, n, uv, j, wt, f = c.geo[0]
    print('===', w, 'verts', len(p), 'tris', len(f))
    for name, k in [('head', 0), ('eyeR', 2), ('eyeL', 3)]:
        q = c.geo[k][0]
        print(name, 'bbox', q.min(0).round(4), q.max(0).round(4), 'mean', q.mean(0).round(4))
    # rasterize coordinates to UV space
    S = 1024
    xyz = np.zeros((S, S, 3), np.float32)
    mask = np.zeros((S, S), np.uint8)
    # PIL fill uses y down; UVs' v axis: determine orientation later. Use image coords (u*S, (1-v)*S) is standard if texture v=0 at bottom, but engine may flip.
    for tri in f:
        q = p[tri] * 1000
        t = uv[tri] * [S, -S] + [0, S]
        pts = np.round(t).astype(np.int32)
        cv2.fillConvexPoly(mask, pts, 1)
        # fill xyz via simple barycentric per pixel bounding box
        x0, y0 = pts.min(0); x1, y1 = pts.max(0)
        if x1 - x0 < 1 or y1 - y0 < 1: continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
        a, b, cc = t[0], t[1], t[2]
        den = (b[1]-cc[1])*(a[0]-cc[0]) + (cc[0]-b[0])*(a[1]-cc[1])
        if abs(den) < 1e-6: continue
        w0 = ((b[1]-cc[1])*(xx-cc[0]) + (cc[0]-b[0])*(yy-cc[1])) / den
        w1 = ((cc[1]-a[1])*(xx-cc[0]) + (a[0]-cc[0])*(yy-cc[1])) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= -0.01) & (w1 >= -0.01) & (w2 >= -0.01)
        vals = w0[..., None]*q[0] + w1[..., None]*q[1] + w2[..., None]*q[2]
        sub = xyz[y0:y1+1, x0:x1+1]
        sub[inside] = vals[inside]
    np.savez(root / f'analysis/{w}_uvxyz.npz', xyz=xyz, mask=mask)
    vis = np.zeros((S, S, 3), np.uint8)
    vis[mask > 0] = np.clip((xyz[mask > 0] * [1.0, 0.8, 1.0]) % 255, 0, 255).astype(np.uint8)
    Image.fromarray(vis).save(root / f'analysis/{w}_uvxyz.png')
    print('saved', mask.mean())
