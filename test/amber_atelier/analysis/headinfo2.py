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
    S = 1024
    xyz = np.zeros((S, S, 3), np.float32)
    nmap = np.zeros((S, S, 3), np.float32)
    mask = np.zeros((S, S), np.uint8)
    for tri in f:
        q = p[tri] * 1000
        qn = n[tri]
        t = uv[tri] * S  # engine/glTF convention: row=v*S
        pts = np.round(t).astype(np.int32)
        cv2.fillConvexPoly(mask, pts, 1)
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
        valsn = w0[..., None]*qn[0] + w1[..., None]*qn[1] + w2[..., None]*qn[2]
        sub = xyz[y0:y1+1, x0:x1+1]; subn = nmap[y0:y1+1, x0:x1+1]
        sub[inside] = vals[inside]; subn[inside] = valsn[inside]
    np.savez(root / f'analysis/{w}_uvxyz_gl.npz', xyz=xyz, mask=mask, nmap=nmap)
    # head region only: y in [650, 950] in mm
    head = (mask > 0) & (xyz[..., 1] > 650) & (xyz[..., 2] > 0) & (np.abs(xyz[..., 0]) < 150)
    ys, xs = np.where(head)
    print(w, 'head uv bbox px x', xs.min(), xs.max(), 'y', ys.min(), ys.max())
    # debug image: color = f(x,y,z) for front-facing head pixels
    vis = np.zeros((S, S, 3), np.uint8)
    vis[mask > 0] = [40, 40, 40]
    front = head & (nmap[..., 2] > 0)
    vis[front] = np.clip((xyz[front] * [1, 0.9, 1]) % 255, 0, 255).astype(np.uint8)
    Image.fromarray(vis).save(root / f'analysis/{w}_uvgl.png')
