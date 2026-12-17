"""Check the UV orientation of renzo.npz against afterrain/data/base.png."""
from pathlib import Path
import numpy as np
import cv2 as cv
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
d = np.load(ROOT / "test/afterrain/data/renzo.npz")
p, f, uv = d["base"], d["faces"], d["uv"]
base = np.array(Image.open(ROOT / "test/afterrain/data/base.png").convert("RGB"))


def raster(flip):
    S = 416
    xyz = np.zeros((S, S, 3), np.float32)
    mask = np.zeros((S, S), np.uint8)
    for fi in range(len(f)):
        tri = f[fi]
        q = p[tri] * 1000
        t = uv[fi] * ([S, -S] if flip else [S, S])
        pts = np.round(t).astype(np.int32)
        lp = pts if flip else np.stack([pts[:, 0], S - 1 - pts[:, 1]], 1)
        cv.fillConvexPoly(mask, lp, 1)
    return mask


for flip in (False, True):
    m = raster(flip)
    print("flip", flip, "mask frac", m.mean())
    vis = base.copy()
    vis = (vis * 0.5).astype(np.uint8)
    vis[m > 0] = (vis[m > 0].astype(int) + np.array([0, 90, 0])).clip(0, 255).astype(np.uint8)
    Image.fromarray(vis).save(ROOT / f"test/gouache/study/uvcheck_{int(flip)}.png")
