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
tt = a["center"]
blink, smile, raiseb = a["blink"], 0.2, 0.05
HP, HBLINK, HSMILE, HBROW = scene._HP, scene._HBLINK, scene._HSMILE, scene._HBROW
HF = scene._HF
HSE = scene.ease
p = HP + HBLINK * blink + HSMILE * smile + HBROW * raiseb
p[:, [0, 2]] *= 1 - HSE((-p[:, 1:2] - 0.128) / 0.046) * 0.61
p[:, 2] += HSE((-p[:, 1] - 0.135) / 0.04) * -0.017
neck = HSE((-p[:, 1] - 0.132) / 0.061)
p[:, 0] *= 1 - 0.14 * neck
f0, f1, f2 = HF[:, 0], HF[:, 1], HF[:, 2]

# gather
q = p[HF].transpose(1, 0, 2)
orig_a, orig_b, orig_c = q.copy()
ntri = len(HF)
def gather_old():
    q = p[HF].transpose(1, 0, 2)
    return q[0] - q[1], q[2] - q[1]
def gather_direct():
    aa = p[f0]
    bb = p[f1]
    cc = p[f2]
    return bb - aa, cc - aa
bench("gather_old (incl sub)", gather_old)
bench("gather_direct (incl sub)", gather_direct)
u1, v1 = gather_old()
u2, v2 = gather_direct()
print("gather sub exact", np.array_equal(u1, u2), np.array_equal(v1, v2))
cr = cross_fast(u1, v1)
raw = np.sqrt(np.sum(cr * cr, axis=1, keepdims=True))
face = cr / (raw + 1e-12)
nv = apply_scatter(face, scene._HSRC, scene._HSTART, scene._HUNIQ, len(HP), scene._HMISS)

# scatter variants
vals = face[scene._HSRC]
print("scatter src shape", vals.shape)
bench("scatter reduceat", lambda: apply_scatter(face, scene._HSRC, scene._HSTART, scene._HUNIQ, len(HP), scene._HMISS))
bench("scatter gather only", lambda: face[scene._HSRC])
def scatter_red():
    return np.add.reduceat(face[scene._HSRC], scene._HSTART, axis=0)
bench("scatter gather+reduce", scatter_red)
def scatter_at():
    out = np.zeros_like(HP)
    for i in range(3):
        np.add.at(out, HF[:, i], face)
    return out
bench("scatter np.add.at", scatter_at)
nv_at = scatter_at()
print("scatter f32 exact", np.array_equal(nv.astype(np.float32), nv_at.astype(np.float32)), np.abs(nv - nv_at).max())

# padded scatter
keys = scene._HSRC
order = np.argsort(np.concatenate([HF[:, 0], HF[:, 1], HF[:, 2]]), kind="stable")
counts = np.diff(np.r_[scene._HSTART, len(order)])
maxv = counts.max()
pad = np.zeros((len(HP), maxv), np.intp)
# fill positions with face index; use sentinel face index where dummy zero row appended
pos_in_run = np.arange(len(order)) - np.repeat(scene._HSTART, counts)
pad[np.repeat(np.arange(len(HP)), counts), pos_in_run] = scene._HSRC
pad_mask = counts[:, None] > np.arange(maxv)[None, :]
# simpler append zero row to face
face0 = np.vstack([face, np.zeros((1, 3))])
pad[~pad_mask] = ntri
bench("scatter padded sum", lambda: face0[pad].sum(axis=1))
nv_pad = face0[pad].sum(axis=1)
print("padded f32 exact", np.array_equal(nv_pad.astype(np.float32), nv.astype(np.float32)))


def srgb():
    n = nv[HF]
    n *= 0.85
    n += face[:, None, :] * 0.15
    return n


def sb_old():
    return face[:, None, :] * (1 - 0.85) + nv[HF] * 0.85


bench("n blend old", sb_old)
bench("n blend inplace", srgb)
n = sb_old()
print("n blend exact", np.array_equal(n, srgb()))

RT = R.T
bench("nrm batched matmul", lambda: n @ RT)
bench("nrm flat matmul", lambda: (n.reshape(-1, 3) @ RT).reshape(n.shape))
nr1 = n @ RT
nr2 = (n.reshape(-1, 3) @ RT).reshape(n.shape)
print("nrm exact", np.array_equal(nr1, nr2), np.abs(nr1 - nr2).max())
# explicit transform
def nrm_explicit():
    m = n
    out = np.empty_like(m)
    out[..., 0] = m[..., 0] * RT[0, 0] + m[..., 1] * RT[1, 0] + m[..., 2] * RT[2, 0]
    out[..., 1] = m[..., 0] * RT[0, 1] + m[..., 1] * RT[1, 1] + m[..., 2] * RT[2, 1]
    out[..., 2] = m[..., 0] * RT[0, 2] + m[..., 1] * RT[1, 2] + m[..., 2] * RT[2, 2]
    return out
bench("nrm explicit", nrm_explicit)
nr3 = nrm_explicit()
print("nrm explicit exact", np.array_equal(nr1, nr3), np.abs(nr1 - nr3).max())

# pos gather comparison
bench("pos old", lambda: (p @ RT + tt)[HF])
bench("pos direct", lambda: np.stack([(p @ RT + tt)[f0], (p @ RT + tt)[f1], (p @ RT + tt)[f2]], axis=1))
