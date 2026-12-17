import sys
import time

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500_opt/src")
import numpy as np
import place
import scene
from fast import cross_fast, norm_fast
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


def new_snow(t):
    x, y, z, fall, r, offs, f, uv, rgb, ones = place._snow_data()
    p = np.stack(
        [
            x + 0.091 * t + 0.049 * np.sin(y * 29 + t * 2.0),
            (y - t * fall) % 3.7 - 0.95,
            z,
        ],
        axis=1,
    )
    q = p[:, None, :] + r * offs
    q0 = q[:, 0]
    q1 = q[:, 1]
    q2 = q[:, 2]
    q3 = q[:, 3]
    cr1 = cross_fast(q1 - q0, q2 - q0)
    cr2 = cross_fast(q2 - q0, q3 - q0)
    face = np.concatenate([cr1, cr2], axis=0)
    face /= np.sqrt(np.sum(face * face, axis=1, keepdims=True)) + 1.0e-12
    m = Mesh()
    RT = m.rot.T
    tq = q.reshape(-1, 3) @ RT + m.pos
    tq4 = tq.reshape(-1, 4, 3)
    pos = np.concatenate(
        [np.stack([tq4[:, 0], tq4[:, 1], tq4[:, 2]], axis=1), np.stack([tq4[:, 0], tq4[:, 2], tq4[:, 3]], axis=1)],
        axis=0,
    )
    nrm = face @ RT
    v = np.empty((len(uv), 3, 12), np.float32)
    v[:, :, :3] = pos
    v[:, :, 3:6] = nrm[:, None, :]
    v[:, :, 6:8] = uv
    v[:, :, 8:11] = rgb
    v[:, :, 11] = -1.0
    return v.reshape(-1, 12)


t = 1.234
o = old_snow(t)
n = new_snow(t)
print("snow exact", np.array_equal(o, n), np.abs(o - n).max(), np.count_nonzero(o != n))
bench("snow old", lambda: old_snow(1.234))
bench("snow new", lambda: new_snow(1.234))
for tt in [0.0, 1.0, 2.17, 4.97]:
    print(tt, np.array_equal(old_snow(tt), new_snow(tt)))
