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
    print(f"{label:28s} {(time.perf_counter()-t0)/n*1e6:8.1f} us")


t = 1.234
a = scene.action(t)
R = a["r"]
HP, HBLINK, HSMILE, HBROW = scene._HP, scene._HBLINK, scene._HSMILE, scene._HBROW
HF = scene._HF
HSE = scene.ease
p = HP + HBLINK * a["blink"] + HSMILE * 0.2 + HBROW * 0.05
p[:, [0, 2]] *= 1 - HSE((-p[:, 1:2] - 0.128) / 0.046) * 0.61
p[:, 2] += HSE((-p[:, 1] - 0.135) / 0.04) * -0.017
neck = HSE((-p[:, 1] - 0.132) / 0.061)
p[:, 0] *= 1 - 0.14 * neck
f0, f1, f2 = HF[:, 0], HF[:, 1], HF[:, 2]


def gather_old():
    q = p[HF].transpose(1, 0, 2)
    return q[1] - q[0], q[2] - q[0]


def gather_direct():
    aa = p[f0]
    bb = p[f1]
    cc = p[f2]
    return bb - aa, cc - aa


bench("gather_old", gather_old)
bench("gather_direct", gather_direct)
u1, v1 = gather_old()
u2, v2 = gather_direct()
print("gather sub exact", np.array_equal(u1, u2), np.array_equal(v1, v2))
cr = cross_fast(u1, v1)
raw = np.sqrt(np.sum(cr * cr, axis=1, keepdims=True))
face = cr / (raw + 1e-12)
nv = apply_scatter(face, scene._HSRC, scene._HSTART, scene._HUNIQ, len(HP), scene._HMISS)
src = scene._HSRC
bench("face[src]", lambda: face[src])
bench("take(face,src)", lambda: np.take(face, src, axis=0))
bench("take compressed", lambda: face.take(src, axis=0))
vals = face[src]
print("take exact", np.array_equal(vals, np.take(face, src, axis=0)))
bench("reduceat vals", lambda: np.add.reduceat(vals, scene._HSTART, axis=0))
# compare sequential sum? just time reduceat with separate
def scat_take():
    v = np.take(face, src, axis=0)
    return np.add.reduceat(v, scene._HSTART, axis=0)
bench("scatter take+reduceat", scat_take)


def sb_old():
    return face[:, None, :] * (1 - 0.85) + nv[HF] * 0.85


_W = 1 - 0.85
def sb_new():
    n = nv[HF]
    n *= 0.85
    n += face[:, None, :] * _W
    return n


bench("n blend old", sb_old)
bench("n blend new", sb_new)
n = sb_old()
print("n blend exact", np.array_equal(n, sb_new()), np.abs(n - sb_new()).max())
bench("nv[HF]", lambda: nv[HF])
bench("take nv", lambda: np.take(nv, HF, axis=0))
RT = R.T
bench("nrm batched matmul", lambda: n @ RT)
bench("nrm flat matmul", lambda: (n.reshape(-1, 3) @ RT).reshape(n.shape))
print("nrm flat exact", np.array_equal(n @ RT, (n.reshape(-1, 3) @ RT).reshape(n.shape)))
# head full fast test
def old_head():
    pp = HP + HBLINK * a["blink"] + HSMILE * 0.2 + HBROW * 0.05
    pp[:, [0, 2]] *= 1 - HSE((-pp[:, 1:2] - 0.128) / 0.046) * 0.61
    pp[:, 2] += HSE((-pp[:, 1] - 0.135) / 0.04) * -0.017
    neck = HSE((-pp[:, 1] - 0.132) / 0.061)
    pp[:, 0] *= 1 - 0.14 * neck
    aa, bb, cc = pp[HF].transpose(1, 0, 2)
    fr = np.cross(bb - aa, cc - aa)
    fr = fr / (np.linalg.norm(fr, axis=1, keepdims=True) + 1.0e-12)
    nn = np.zeros_like(pp)
    for i in range(3):
        np.add.at(nn, HF[:, i], fr)
    nn = nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1.0e-12)
    nn2 = fr[:, None, :] * (1 - 0.85) + nn[HF] * 0.85
    pp2 = (pp @ RT + a["center"])[HF]
    rr = nn2 @ RT
    v = np.empty((len(HF), 3, 12), np.float32)
    v[:, :, :3] = pp2
    v[:, :, 3:6] = rr
    v[:, :, 6:8] = scene._HUV
    v[:, :, 8:11] = 1.0
    v[:, :, 11] = 0.0
    return v


def new_head():
    pp = HP + HBLINK * a["blink"] + HSMILE * 0.2 + HBROW * 0.05
    pp[:, [0, 2]] *= 1 - HSE((-pp[:, 1:2] - 0.128) / 0.046) * 0.61
    pp[:, 2] += HSE((-pp[:, 1] - 0.135) / 0.04) * -0.017
    neck = HSE((-pp[:, 1] - 0.132) / 0.061)
    pp[:, 0] *= 1 - 0.14 * neck
    aa = pp[f0]
    bb = pp[f1]
    cc = pp[f2]
    cr = cross_fast(bb - aa, cc - aa)
    rawv = np.sqrt(np.sum(cr * cr, axis=1, keepdims=True))
    fr = cr / (rawv + 1.0e-12)
    nn = np.add.reduceat(np.take(fr, src, axis=0), scene._HSTART, axis=0)
    nn /= np.sqrt(np.sum(nn * nn, axis=1, keepdims=True)) + 1.0e-12
    nn2 = nn[HF]
    nn2 *= 0.85
    nn2 += fr[:, None, :] * _W
    pp2 = (pp @ RT + a["center"])[HF]
    rr = (nn2.reshape(-1, 3) @ RT).reshape(nn2.shape)
    v = np.empty((len(HF), 3, 12), np.float32)
    v[:, :, :3] = pp2
    v[:, :, 3:6] = rr
    v[:, :, 6:8] = scene._HUV
    v[:, :, 8:11] = 1.0
    v[:, :, 11] = 0.0
    return v


o = old_head()
nn = new_head()
print("head f32 exact", np.array_equal(o, nn), np.abs(o - nn).max(), np.count_nonzero(o != nn))
bench("head old", old_head, n=100)
bench("head new", new_head, n=100)
