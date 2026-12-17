import sys
import time

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500_opt/src")
import numpy as np
import place
import scene
from fast import cross_fast
from model import Mesh


def bench(label, fn, n=100):
    for _ in range(10):
        fn()
    t0 = time.perf_counter()
    for _ in range(n):
        fn()
    print(f"{label:24s} {(time.perf_counter()-t0)/n*1e6:8.1f} us")


def old_snow(t):
    m = Mesh()
    scene.snow(m, t)
    return m.pack()["flat"]


def prep():
    x, y, z, fall, r, offs, f, uv, rgb, ones = place._snow_data()
    p = np.stack([x, (y) % 3.7 - 0.95, z], 1)
    q = p[:, None, :] + r * offs
    q0, q1, q2, q3 = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    face = np.concatenate([cross_fast(q1 - q0, q2 - q0), cross_fast(q2 - q0, q3 - q0)], axis=0)
    face = face / (np.sqrt(np.sum(face * face, axis=1, keepdims=True)) + 1.0e-12)
    rest = np.empty((len(f), 3, 6), np.float32)
    rest[:, :, 0:2] = uv
    rest[:, :, 2:5] = rgb
    rest[:, :, 5] = -1.0
    y29 = y * 29
    roffs = r * offs
    return x, y, z, fall, y29, roffs, face.astype(np.float32), rest


X, Y, Z, FALL, Y29, ROFFS, NRM, REST = prep()


def cached_snow(t, cache_nrm=True):
    px = X + 0.091 * t + 0.049 * np.sin(Y29 + t * 2.0)
    py = (Y - t * FALL) % 3.7 - 0.95
    p = np.stack([px, py, Z], axis=1)
    q4 = (p[:, None, :] + ROFFS).reshape(-1, 4, 3)
    m = Mesh()
    RT = m.rot.T
    tq = (q4.reshape(-1, 3) @ RT + m.pos).reshape(-1, 4, 3)
    ntri = len(REST)
    v = np.empty((ntri, 3, 12), np.float32)
    pos = np.empty((ntri, 3, 3), np.float32)
    pos[: len(X)] = tq[:, [0, 1, 2]]
    pos[len(X) :] = tq[:, [0, 2, 3]]
    v[:, :, :3] = pos
    if cache_nrm:
        # rotate static normals if root has transform (identity in pipeline)
        if np.array_equal(m.rot, np.eye(3)):
            v[:, :, 3:6] = NRM[:, None, :]
        else:
            v[:, :, 3:6] = (NRM.astype(np.float64) @ RT)[:, None, :]
    else:
        q0, q1, q2, q3 = q4.transpose(1, 0, 2)
        face = np.concatenate([cross_fast(q1 - q0, q2 - q0), cross_fast(q2 - q0, q3 - q0)], axis=0)
        face = face / (np.sqrt(np.sum(face * face, axis=1, keepdims=True)) + 1.0e-12)
        v[:, :, 3:6] = (face @ RT)[:, None, :]
    v[:, :, 6:12] = REST
    return v.reshape(-1, 12)


o = old_snow(1.234)
n = cached_snow(1.234)
print("exact", np.array_equal(o, n), np.abs(o - n).max(), np.count_nonzero(o != n))
bench("old snow", lambda: old_snow(1.234))
bench("cached new", lambda: cached_snow(1.234))
bench("cached new nocompute", lambda: cached_snow(1.234, False))
worst = 0
worstf = 0
for k in range(150):
    t = k / 30.0
    o = old_snow(t)
    n = cached_snow(t)
    d = np.count_nonzero(o != n)
    if d:
        worstf += 1
        worst = max(worst, d)
        print("diff", k, d, np.abs(o - n).max())
print("frames different", worstf, "worst count", worst)
