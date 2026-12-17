import sys
import time

import numpy as np

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500_opt/src")
import cv2 as cv

D = np.load("/workspace/test/gpt_amberlift/low7500_opt/experiments/grade_input.npz")
a = D["a"]
cv.setNumThreads(6)
fs = np.float32
n_mul = a * 0.906
for name, arr, ref in [
    ("mul float", cv.multiply(a, 0.906), n_mul),
    ("mul vec3", cv.multiply(a, np.float32([0.906, 0.906, 0.906])), n_mul),
]:
    print(name, "exact", np.array_equal(arr, ref), "maxdiff", np.abs(arr - ref).max())
n_sub = a - 0.35
for name, arr in [("sub float", cv.subtract(a, 0.35))]:
    print(name, "exact", np.array_equal(arr, n_sub), "maxdiff", np.abs(arr - n_sub).max())
lum = cv.cvtColor(a, cv.COLOR_RGB2GRAY)
lum3 = cv.merge([lum, lum, lum])
n_mix = 0.906 * a + 0.094 * lum[:, :, None]
b = cv.multiply(a, 0.906)
cv.multiply(lum3, 0.094, dst=lum3)
print("lum3 scale exact", np.array_equal(lum3[:, :, 0], lum * np.float32(0.094)))
cv.add(b, lum3, dst=b)
print("mix cv exact", np.array_equal(b, n_mix), np.abs(b - n_mix).max())
x = D["a"].copy()
lum3b = cv.merge([lum, lum, lum])
out = cv.addWeighted(x, 0.906, lum3b, 0.094, 0.0)
print("addWeighted exact", np.array_equal(out, n_mix), np.abs(out - n_mix).max())
print("add scalar exact", np.array_equal(cv.add(x, 0.338), x + 0.338), np.abs(cv.add(x, 0.338) - (x + 0.338)).max())
print("add vec exact", np.array_equal(cv.add(x, np.float32([0.338] * 3)), x + 0.338), np.abs(cv.add(x, np.float32([0.338] * 3)) - (x + 0.338)).max())
print("add arr exact", np.array_equal(cv.add(x, x), x + x))
lum3c = cv.merge([lum, lum, lum])
cv.multiply(lum3c, np.float32([0.094] * 3), dst=lum3c)
print("lum3 vec exact", np.array_equal(lum3c[:, :, 0], lum * np.float32(0.094)))
print("f32 scalar cast", np.float32(1.043), 1.043)
C906 = np.float32([0.906] * 3)
C094 = np.float32([0.094] * 3)
C1043 = np.float32([1.043] * 3)
C338 = np.float32([0.338] * 3)
TINT = np.float32([0.001, -0.002, 0.012])
ref_lin = D["a"].copy()
reflum = cv.cvtColor(ref_lin, cv.COLOR_RGB2GRAY)
ref_lin = 0.906 * ref_lin + 0.094 * reflum[:, :, None]
ref_lin = (ref_lin - 0.35) * 1.043 + 0.338 + TINT


def cv_exact(x):
    lum = cv.cvtColor(x, cv.COLOR_RGB2GRAY)
    lum3 = cv.merge([lum, lum, lum])
    b = cv.multiply(x, C906)
    cv.multiply(lum3, C094, dst=lum3)
    cv.add(b, lum3, dst=b)
    cv.subtract(b, 0.35, dst=b)
    cv.multiply(b, C1043, dst=b)
    cv.add(b, C338, dst=b)
    cv.add(b, TINT, dst=b)
    return b


cv.setNumThreads(6)
e = cv_exact(D["a"].copy())
print("cv_exact", np.array_equal(e, ref_lin), np.abs(e - ref_lin).max(), np.count_nonzero(e != ref_lin))
for i in range(2):
    cv_exact(D["a"].copy())
t0 = time.perf_counter()
for i in range(5):
    cv_exact(D["a"].copy())
print("cv_exact ms", (time.perf_counter() - t0) / 5 * 1000)
for name, fn in [
    ("mul float", lambda: cv.multiply(x, 0.906)),
    ("sub float", lambda: cv.subtract(x, 0.35)),
    ("addWeighted", lambda: cv.addWeighted(x, 0.906, lum3b, 0.094, 0.0)),
    ("merge", lambda: cv.merge([lum, lum, lum])),
]:
    for i in range(2):
        fn()
    t0 = time.perf_counter()
    for i in range(5):
        fn()
    print(name, (time.perf_counter() - t0) / 5 * 1000)
