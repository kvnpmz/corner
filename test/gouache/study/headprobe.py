"""Rasterise rest coordinates to the renzo.npz UV layout and probe landmarks."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "test/gouache/src"))
import cv2 as cv
import numpy as np
from PIL import Image

d = np.load(ROOT / "test/afterrain/data/renzo.npz")
p, f, uv = d["base"], d["faces"], d["uv"]
S = 512
xyz = np.zeros((S, S, 3), np.float32)
mask = np.zeros((S, S), np.float32)

for fi in range(len(f)):
    tri = f[fi]
    q = p[tri] * 1000.0
    t = uv[fi] * S
    x0, y0 = np.floor(t.min(0)).astype(int)
    x1, y1 = np.ceil(t.max(0)).astype(int)
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(S - 1, x1), min(S - 1, y1)
    if x1 < x0 or y1 < y0:
        continue
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1].astype(np.float32)
    a, b, c = t[0], t[1], t[2]
    den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(den) < 1e-7:
        continue
    w0 = ((b[1] - c[1]) * (xx + 0.5 - c[0]) + (c[0] - b[0]) * (yy + 0.5 - c[1])) / den
    w1 = ((c[1] - a[1]) * (xx + 0.5 - c[0]) + (a[0] - c[0]) * (yy + 0.5 - c[1])) / den
    w2 = 1 - w0 - w1
    inside = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
    if not inside.any():
        continue
    vals = w0[..., None] * q[0] + w1[..., None] * q[1] + w2[..., None] * q[2]
    sub = xyz[y0:y1 + 1, x0:x1 + 1]
    sm = mask[y0:y1 + 1, x0:x1 + 1]
    sub[inside] = vals[inside]
    sm[inside] = 1.0

np.savez(ROOT / "test/gouache/study/headprobe.npz", xyz=xyz, mask=mask)

vis = np.zeros((S, S, 3), np.uint8)
m = mask > 0
vis[m] = np.clip(np.stack([
    (xyz[..., 0][m] + 130) / 260 * 255,
    (xyz[..., 2][m] + 110) / 230 * 255,
    (xyz[..., 1][m] + 170) / 280 * 255,
], 1), 0, 255).astype(np.uint8)
Image.fromarray(vis).save(ROOT / "test/gouache/study/headprobe.png")

# landmarks on the front of the face
front = (xyz[..., 2] > 40) & m
ys, xs = np.where(front)
Y, Z = xyz[..., 1][front], xyz[..., 2][front]
print("front y range", Y.min(), Y.max(), "z range", Z.min(), Z.max())
# profile of z vs y at |x|<8mm (centre line)
for yy in range(-150, 100, 10):
    sel = front & (np.abs(xyz[..., 0]) < 8) & (np.abs(xyz[..., 1] - yy) < 3)
    if sel.any():
        print(f"y={yy:4d} z max={xyz[...,2][sel].max():6.1f} z min={xyz[...,2][sel].min():6.1f}")
