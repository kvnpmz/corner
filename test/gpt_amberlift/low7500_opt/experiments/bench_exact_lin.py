import sys
import time

import numpy as np

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500_opt/src")
import cv2 as cv
import fx

D = np.load("/workspace/test/gpt_amberlift/low7500_opt/experiments/grade_input.npz")
a0 = D["a"]
t = float(D["t"])
m = D["m"]
info = dict(cup=D["cup"], cr=D["cr"], up=float(D["up"]))


def project(m, p):
    a = p @ m[:, :3].T + m[:, 3]
    return a[..., :2] / a[..., 3:] * [0.5, -0.5] + 0.5


A = np.asarray
proj = lambda p: project(m, A(p))
# capture stage before linear by reproducing through falloff
a = a0.copy()
st = fx.steam(a, t, proj, info)
ys, xs = np.nonzero(st[..., 0])
y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
sub = a[y0:y1, x0:x1]
s = st[y0:y1, x0:x1]
sub[...] = sub * (1 - s) + fx._STEAM_COLOR * s
glow = cv.resize(np.maximum(0, a - 0.62), (180, 320), interpolation=cv.INTER_AREA)
emission = cv.GaussianBlur(glow, (0, 0), 4.4) * 0.41 + cv.GaussianBlur(glow, (0, 0), 15) * 0.68
a += cv.resize(emission, (a.shape[1], a.shape[0]))
a *= fx.falloff(a.shape[0], a.shape[1])

orig = a.copy()
lum = cv.cvtColor(orig, cv.COLOR_RGB2GRAY)
orig = 0.906 * orig + 0.094 * lum[:, :, None]
orig = (orig - 0.35) * 1.043 + 0.338 + np.float32([0.001, -0.002, 0.012])
print("orig dtype", orig.dtype)
tr = cv.transform(a.copy(), fx._MAT)
print("transform vs orig", np.abs(tr - orig).max(), np.count_nonzero(tr != orig))


def exact_inplace(x):
    lum = cv.cvtColor(x, cv.COLOR_RGB2GRAY)
    b = x * 0.906
    lum *= np.float32(0.094)
    b += lum[:, :, None]
    b -= np.float32(0.35)
    b *= np.float32(1.043)
    b += np.float32(0.338)
    b += np.float32([0.001, -0.002, 0.012])
    return b


def exact_numpy(x):
    lum = cv.cvtColor(x, cv.COLOR_RGB2GRAY)
    b = 0.906 * x + 0.094 * lum[:, :, None]
    b = (b - 0.35) * 1.043 + 0.338 + np.float32([0.001, -0.002, 0.012])
    return b


e1 = exact_inplace(a.copy())
e2 = exact_numpy(a.copy())
print("inplace exact", np.array_equal(e1, orig), np.abs(e1 - orig).max())
print("numpy exact", np.array_equal(e2, orig))
for name, fn in [
    ("orig expr", lambda x: (lambda lum: (0.906 * x + 0.094 * lum[:, :, None] - 0.35) * 1.043 + 0.338 + np.float32([0.001, -0.002, 0.012]))(cv.cvtColor(x, cv.COLOR_RGB2GRAY))),
    ("exact inplace", exact_inplace),
    ("transform", lambda x: cv.transform(x, fx._MAT)),
]:
    for i in range(2):
        fn(a.copy())
    n = 5
    t0 = time.perf_counter()
    for i in range(n):
        fn(a.copy())
    print(name, (time.perf_counter() - t0) / n * 1000)
for th in [1, 6]:
    cv.setNumThreads(th)
    for i in range(2):
        exact_inplace(a.copy())
    t0 = time.perf_counter()
    for i in range(5):
        exact_inplace(a.copy())
    print("thread", th, "exact_inplace", (time.perf_counter() - t0) / 5 * 1000)
