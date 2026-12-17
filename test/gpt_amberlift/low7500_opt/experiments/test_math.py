import sys
import numpy as np

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500_opt/src")
from model import norm


def cross_fast(a, b):
    out = np.empty(np.broadcast_shapes(a.shape, b.shape), np.float64)
    out[..., 0] = a[..., 1] * b[..., 2] - a[..., 2] * b[..., 1]
    out[..., 1] = a[..., 2] * b[..., 0] - a[..., 0] * b[..., 2]
    out[..., 2] = a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
    return out


rng = np.random.default_rng(0)
for shape in [(3,), (100, 3), (1000, 3, 3)]:
    a = rng.normal(size=shape)
    b = rng.normal(size=shape)
    c1 = np.cross(a, b)
    c2 = cross_fast(a, b)
    print("cross", shape, np.array_equal(c1, c2), np.abs(c1 - c2).max())


def norm_fast1(v):
    return v / (np.sqrt(np.sum(v * v, axis=-1, keepdims=True)) + 1.0e-12)


for shape in [(3,), (100, 3), (1000, 3, 3)]:
    a = rng.normal(size=shape)
    c1 = norm(a)
    c2 = norm_fast1(a)
    print("norm", shape, np.array_equal(c1, c2), np.abs(c1 - c2).max())

# head scatter test
import scene

f = scene._HF
ntri = len(f)
p = scene._HP + rng.normal(scale=0.01, size=scene._HP.shape)
a, b, c = p[f].transpose(1, 0, 2)
face = cross_fast(b - a, c - a)
face = face / (np.linalg.norm(face, axis=1, keepdims=True) + 1.0e-12)
nv1 = np.zeros_like(p)
for i in range(3):
    np.add.at(nv1, f[:, i], face)
# precompute scatter
key = np.concatenate([f[:, 0], f[:, 1], f[:, 2]])
order = np.argsort(key, kind="stable")
ks = key[order]
starts = np.r_[0, np.nonzero(ks[1:] != ks[:-1])[0] + 1]
uniq = ks[starts]
vals = np.tile(face, (3, 1))[order]
sums = np.add.reduceat(vals, starts, axis=0)
nv2 = np.zeros_like(p)
nv2[uniq] = sums
print("scatter head exact", np.array_equal(nv1, nv2), np.abs(nv1 - nv2).max(), "missing", len(p) - len(uniq))
n1 = nv1 / (np.sqrt(np.sum(nv1 * nv1, axis=1, keepdims=True)) + 1.0e-12)
n2 = nv2 / (np.sqrt(np.sum(nv2 * nv2, axis=1, keepdims=True)) + 1.0e-12)
nn1 = face[:, None, :] * 0.15 + n1[f] * 0.85
nn2 = face[:, None, :] * 0.15 + n2[f] * 0.85
print("scatter norm f32 exact", np.array_equal(n1.astype(np.float32), n2.astype(np.float32)), np.array_equal(nn1.astype(np.float32), nn2.astype(np.float32)), "uniq full", np.array_equal(uniq, np.arange(len(p))))
