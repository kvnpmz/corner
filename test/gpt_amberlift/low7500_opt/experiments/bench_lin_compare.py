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
A = np.asarray


def project(m, p):
    a = p @ m[:, :3].T + m[:, 3]
    return a[..., :2] / a[..., 3:] * [0.5, -0.5] + 0.5


proj = lambda p: project(m, A(p))
cv.setNumThreads(6)
orig_linear = fx._linear
for name, fn in [
    ("exact linear", orig_linear),
    ("cv transform", lambda a: a.__setitem__(slice(None), cv.transform(a, fx._MAT))),
]:
    fx._linear = fn
    for i in range(3):
        fx.grade(a0.copy(), t, proj, info)
    t0 = time.perf_counter()
    for i in range(5):
        fx.grade(a0.copy(), t, proj, info)
    print(name, (time.perf_counter() - t0) / 5 * 1000)
