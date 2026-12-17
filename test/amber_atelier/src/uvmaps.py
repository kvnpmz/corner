"""Rasterise rest-pose 3D coordinates into UV space for hand painting on the MakeHuman base mesh."""
import os
from pathlib import Path
import numpy as np, cv2
from rig import Cast

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "assets"
CACHE.mkdir(exist_ok=True)


def uvmap(base, size=1024):
    path = CACHE / f"uvmap_{base}_{size}.npz"
    if path.exists():
        d = np.load(path)
        return d["xyz"], d["nmap"], d["mask"]
    c = Cast(base)
    p, n, uv, j, wt, f = c.geo[0]
    xyz = np.zeros((size, size, 3), np.float32)
    nmap = np.zeros((size, size, 3), np.float32)
    mask = np.zeros((size, size), np.uint8)
    for tri in f:
        q = p[tri] * 1000
        qn = n[tri]
        t = uv[tri] * size
        pts = np.round(t).astype(np.int32)
        cv2.fillConvexPoly(mask, pts, 1)
        x0, y0 = pts.min(0); x1, y1 = pts.max(0)
        if x1 - x0 < 1 or y1 - y0 < 1:
            continue
        yy, xx = np.mgrid[max(0, y0):min(size, y1 + 1), max(0, x0):min(size, x1 + 1)]
        a, b, cc = t[0], t[1], t[2]
        den = (b[1] - cc[1]) * (a[0] - cc[0]) + (cc[0] - b[0]) * (a[1] - cc[1])
        if abs(den) < 1e-6:
            continue
        w0 = ((b[1] - cc[1]) * (xx - cc[0]) + (cc[0] - b[0]) * (yy - cc[1])) / den
        w1 = ((cc[1] - a[1]) * (xx - cc[0]) + (a[0] - cc[0]) * (yy - cc[1])) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= -0.01) & (w1 >= -0.01) & (w2 >= -0.01)
        vals = w0[..., None] * q[0] + w1[..., None] * q[1] + w2[..., None] * q[2]
        valsn = w0[..., None] * qn[0] + w1[..., None] * qn[1] + w2[..., None] * qn[2]
        sl = (slice(max(0, y0), min(size, y1 + 1)), slice(max(0, x0), min(size, x1 + 1)))
        sub = xyz[sl]; subn = nmap[sl]
        sub[inside] = vals[inside]; subn[inside] = valsn[inside]
    np.savez(path, xyz=xyz, nmap=nmap, mask=mask)
    return xyz, nmap, mask


def dilate_rgb(img, mask, iters=12):
    """Extend painted colour outside islands so mipmaps never pick up background."""
    a = img.astype(np.float32).copy()
    m = mask.astype(np.float32)
    k = np.ones((3, 3), np.float32)
    for _ in range(iters):
        s = cv2.filter2D(a * m[..., None], -1, k, borderType=cv2.BORDER_REFLECT)
        c = cv2.filter2D(m, -1, k, borderType=cv2.BORDER_REFLECT)
        fill = (m < 0.5) & (c > 0.5)
        a[fill] = (s[fill] / c[fill][:, None])
        m[fill] = 1.0
    return a, m
