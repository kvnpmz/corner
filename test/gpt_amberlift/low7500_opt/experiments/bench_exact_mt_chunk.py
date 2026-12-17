import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500_opt/src")
import cv2 as cv
import fx

D = np.load("/workspace/test/gpt_amberlift/low7500_opt/experiments/grade_input.npz")
a0 = D["a"]
t = float(D["t"])
m = D["m"]
info = dict(cup=D["cup"], cr=D["cr"], up=float(D["up"]))
A = np.asarray


def project(m, p):
    a = p @ m[:, :3].T + m[:, 3]
    return a[..., :2] / a[..., 3:] * [0.5, -0.5] + 0.5


proj = lambda p: project(m, A(p))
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
TINT = np.float32([0.001, -0.002, 0.012])
C906 = np.float32(0.906)
C094 = np.float32(0.094)
C35 = np.float32(0.35)
C1043 = np.float32(1.043)
C338 = np.float32(0.338)


def mt_lin(x, nthreads, pool, chunk):
    h = x.shape[0]
    lum = cv.cvtColor(x, cv.COLOR_RGB2GRAY)
    bounds = [(h * i // nthreads, h * (i + 1) // nthreads) for i in range(nthreads)]

    def work(b):
        r0, r1 = b
        for q0 in range(r0, r1, chunk):
            q1 = min(q0 + chunk, r1)
            sl = slice(q0, q1)
            xs = x[sl]
            ls = lum[sl]
            ls *= C094
            xs *= C906
            xs += ls[:, :, None]
            xs -= C35
            xs *= C1043
            xs += C338
            xs += TINT

    list(pool.map(work, bounds))
    return x


for nt in [6, 8]:
    for chunk in [1080, 180, 60, 32, 16]:
        pool = ThreadPoolExecutor(max_workers=nt)
        x = a.copy()
        mt_lin(x, nt, pool, chunk)
        ok = np.array_equal(x, orig)
        for i in range(2):
            x = a.copy()
            mt_lin(x, nt, pool, chunk)
        t0 = time.perf_counter()
        for i in range(5):
            x = a.copy()
            mt_lin(x, nt, pool, chunk)
        print("nt", nt, "chunk", chunk, "ok", ok, "ms", round((time.perf_counter() - t0) / 5 * 1000, 2))
        pool.shutdown()
