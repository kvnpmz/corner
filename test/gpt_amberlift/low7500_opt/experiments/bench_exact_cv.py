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


proj = lambda p: project(m, np.asarray(p))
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

for th in [1, 2, 4, 6]:
    cv.setNumThreads(th)
    x = a.copy()
    n0 = x * 0.906
    l0 = lum * np.float32(0.094)
    ref1 = n0 + l0[:, :, None]
    ref1 = (ref1 - np.float32(0.35)) * np.float32(1.043) + np.float32(0.338) + np.float32([0.001, -0.002, 0.012])

    def cv_seq(x):
        lum = cv.cvtColor(x, cv.COLOR_RGB2GRAY)
        lum3 = cv.merge([lum, lum, lum])
        b = cv.multiply(x, 0.906)
        cv.multiply(lum3, 0.094, dst=lum3)
        cv.add(b, lum3, dst=b)
        cv.subtract(b, 0.35, dst=b)
        cv.multiply(b, 1.043, dst=b)
        cv.add(b, 0.338, dst=b)
        cv.add(b, np.float32([0.001, -0.002, 0.012]), dst=b)
        return b

    out = cv_seq(x)
    print("th", th, "exact", np.array_equal(out, ref1), "vs orig", np.array_equal(out, orig), "maxdiff", np.abs(out - ref1).max())
    for name, fn in [
        ("mul scalar", lambda: cv.multiply(x, 0.906)),
        ("sub scalar", lambda: cv.subtract(x, 0.35)),
        ("add vec", lambda: cv.add(x, np.float32([0.001, -0.002, 0.012]))),
        ("cvtColor", lambda: cv.cvtColor(x, cv.COLOR_RGB2GRAY)),
        ("cv_seq", lambda: cv_seq(a.copy())),
    ]:
        fn()
        t0 = time.perf_counter()
        for i in range(5):
            fn()
        print(name, (time.perf_counter() - t0) / 5 * 1000)
    if th == 6:
        t0 = time.perf_counter()
        for i in range(5):
            cv_seq(a.copy())
        print("seq x5 threads6", (time.perf_counter() - t0) / 5 * 1000)
