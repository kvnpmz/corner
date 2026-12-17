import sys
import time

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500_opt/src")
import numpy as np
import scene
from fast import apply_scatter, cross_fast


def bench(label, fn, n=300):
    for _ in range(10):
        fn()
    t0 = time.perf_counter()
    for _ in range(n):
        fn()
    print(f"{label:22s} {(time.perf_counter()-t0)/n*1e6:8.1f} us")


t = 1.234
a = scene.action(t)
R = a["r"]
tt = a["center"]
blink, smile, raiseb = a["blink"], 0.2, 0.05
HP, HBLINK, HSMILE, HBROW = scene._HP, scene._HBLINK, scene._HSMILE, scene._HBROW
HF = scene._HF
HSE = scene.ease
O = scene.O


def part_p():
    p = HP + HBLINK * blink + HSMILE * smile + HBROW * raiseb
    p[:, [0, 2]] *= 1 - HSE((-p[:, 1:2] - 0.128) / 0.046) * 0.61
    p[:, 2] += HSE((-p[:, 1] - 0.135) / 0.04) * -0.017
    neck = HSE((-p[:, 1] - 0.132) / 0.061)
    p[:, 0] *= 1 - 0.14 * neck
    return p


bench("deform p", part_p)
p = part_p()
a3, b3, c3 = p[HF].transpose(1, 0, 2)
bench("gather p", lambda: p[HF].transpose(1, 0, 2).copy())
bench("sub", lambda: (b3 - a3, c3 - a3))
u, v = b3 - a3, c3 - a3
bench("cross", lambda: cross_fast(u, v))
cr = cross_fast(u, v)
bench("norm raw", lambda: np.sqrt(np.sum(cr * cr, axis=1, keepdims=True)))
raw = np.sqrt(np.sum(cr * cr, axis=1, keepdims=True))
bench("face", lambda: cr / (raw + 1e-12))
face = cr / (raw + 1e-12)
bench("scatter", lambda: apply_scatter(face, scene._HSRC, scene._HSTART, scene._HUNIQ, len(HP), scene._HMISS))
nv = apply_scatter(face, scene._HSRC, scene._HSTART, scene._HUNIQ, len(HP), scene._HMISS)
bench("nv norm", lambda: nv / (np.sqrt(np.sum(nv * nv, axis=1, keepdims=True)) + 1e-12))
bench("n blend", lambda: face[:, None, :] * (1 - 0.85) + nv[HF] * 0.85)
n = face[:, None, :] * (1 - 0.85) + nv[HF] * 0.85
RT = R.T
bench("pos", lambda: (p @ RT + tt)[HF])
bench("nrm", lambda: n @ RT)
pos = (p @ RT + tt)[HF]
nrm = n @ RT
v = np.empty((len(HF), 3, 12), np.float32)
bench("fill pos", lambda: v[:, :, :3].__setitem__(slice(None), pos))
bench("fill nrm", lambda: v[:, :, 3:6].__setitem__(slice(None), nrm))
bench("fill uv", lambda: v[:, :, 6:8].__setitem__(slice(None), scene._HUV))
bench("fill rgb", lambda: v[:, :, 8:11].__setitem__(slice(None), 1.0))
bench("fill spec", lambda: v[:, :, 11].__setitem__(slice(None), 0.0))
bench("mask all", lambda: (raw[:, 0] > 1e-12).all())
m = (raw[:, 0] > 1e-12)
bench("copy mask idx", lambda: v[m])
bench("reshape append", lambda: v.reshape(-1, 12))
print("mask true", m.all(), m.size, m.sum())
