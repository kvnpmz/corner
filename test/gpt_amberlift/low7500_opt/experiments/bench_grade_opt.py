import sys
import time
from functools import lru_cache

import numpy as np

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500/src")
import cv2 as cv
from model import A, Rng, ease, mix, pi, rad, rx, ry, rz, sat, sin
import fx as orig_fx

D = np.load("/workspace/test/gpt_amberlift/low7500_opt/experiments/grade_input.npz")
a0 = D["a"]
t0 = float(D["t"])
m = D["m"]
info = dict(cup=D["cup"], cr=D["cr"], up=float(D["up"]))


def project(m, p):
    a = p @ m[:, :3].T + m[:, 3]
    return a[..., :2] / a[..., 3:] * [0.5, -0.5] + 0.5


proj = lambda p: project(m, A(p))

US = np.arange(0.0, 1.0, 0.018)
AGE = US * 0.76
ONE_MINUS_U14 = 1 - US**1.4
EASE_U14 = ease(US * 14)
THICK = np.array([2 + int(u * 4) for u in US], dtype=np.int32)
SIN_U13 = US * 13
SIN_MINUS_U10 = -US * 10
SIN_U18 = US * 18
SIN_27U = 27 * US
X0_TERM = -0.016 * US * (0.4 + US)
X1_TERM = 0.4 + US
Y_TERM = US * 0.232


def action_vectors(ts):
    # vectorized cup and cr from scene.action
    def s(a, b):
        return ease((ts - a) / (b - a))

    up = s(0.35, 1.62) - s(2.50, 3.76)
    sip = s(1.59, 2.17) - s(2.24, 2.55)
    turn = s(3.11, 3.85)
    yaw = -10 - 4 * up + 46 * turn + 1.5 * np.sin(ts * 3)
    pitch = 12 - 5 * up - 9 * sip - 12 * turn + 2.6 * np.sin(np.pi * turn) + 1.4 * np.sin(ts * 4)
    # build R = ry(yaw) @ rx(pitch) @ rz(-3 + turn * 5) as (U,3,3)
    cy, sy = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    cp, sp = np.cos(np.radians(pitch)), np.sin(np.radians(pitch))
    r0 = np.radians(-3 + turn * 5)
    cr_, sr_ = np.cos(r0), np.sin(r0)
    U = len(ts)
    R = np.empty((U, 3, 3), np.float64)
    # M = rx @ rz
    M = np.empty((U, 3, 3), np.float64)
    M[:, 0, 0] = cr_
    M[:, 0, 1] = -sr_
    M[:, 0, 2] = 0
    M[:, 1, 0] = cp * sr_
    M[:, 1, 1] = cp * cr_
    M[:, 1, 2] = -sp
    M[:, 2, 0] = sp * sr_
    M[:, 2, 1] = sp * cr_
    M[:, 2, 2] = cp
    R[:, 0, :] = cy[:, None] * M[:, 0, :] + sy[:, None] * M[:, 2, :]
    R[:, 1, :] = M[:, 1, :]
    R[:, 2, :] = -sy[:, None] * M[:, 0, :] + cy[:, None] * M[:, 2, :]
    lean = 0.06 * up
    lift = 0.004 * np.sin(3 * ts) - 0.013 * up + 0.002 * turn
    center = np.stack(
        [0.003 * np.sin(ts * 3) + 0.013 * turn, 0.531 + lift, 0.049 + lean], axis=1
    )
    mouth = center + R @ np.array([0, -0.068, 0.099])
    tilt = -3 * up - 22 * sip
    # cr = ry(-10 + up * -3) @ rx(tilt)
    cy2, sy2 = np.cos(np.radians(-10 - 3 * up)), np.sin(np.radians(-10 - 3 * up))
    cp2, sp2 = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
    CR = np.empty((U, 3, 3), np.float64)
    CR[:, 0, 0] = cy2
    CR[:, 0, 1] = sy2 * sp2
    CR[:, 0, 2] = sy2 * cp2
    CR[:, 1, 0] = 0
    CR[:, 1, 1] = cp2
    CR[:, 1, 2] = -sp2
    CR[:, 2, 0] = -sy2
    CR[:, 2, 1] = cy2 * sp2
    CR[:, 2, 2] = cy2 * cp2
    crv = CR @ np.array([0, 0.105, -0.046])
    seated = np.array([-0.042, 0.001, 0.428])
    cup = seated[None, :] * (1 - up[:, None]) + (mouth - crv) * up[:, None]
    cup[:, 2] += 0.084 * np.sin(np.pi * up)
    return cup, CR, up, sip, turn


def steam_vec(a, t, proj, info):
    ts = t - AGE
    cup_prev, cr_prev, _, _, _ = action_vectors(ts)
    msk = np.zeros((480, 270), np.float32)
    upv = info["up"]
    for j in range(2):
        off = np.array([0.007 - 0.021 * j, 0.101, 0.0])
        w = cup_prev + cr_prev @ off
        nowv = info["cup"] + info["cr"] @ off
        w = w * (1 - 0.78) + nowv * 0.78
        x = 0.008 * np.sin(t * 5 + SIN_U13 + j * 0.46) + 0.016 * np.sin(t * 4.2 + SIN_MINUS_U10 + j * 0.51)
        w[:, 0] += X0_TERM + X1_TERM * x
        w[:, 1] += Y_TERM
        w[:, 2] += 0.013 * np.sin(t * 4 + SIN_U18)
        q = proj(w) * [270, 480]
        alpha = (0.54 - j * 0.24) * ONE_MINUS_U14 * EASE_U14 * (0.85 + 0.14 * np.sin(SIN_27U + t * 7.0))
        alpha *= 1 - 0.74 * upv**4
        for i in range(1, len(US)):
            cv.line(
                msk,
                tuple(np.int32(q[i - 1])),
                tuple(np.int32(q[i])),
                float(alpha[i]),
                int(THICK[i]),
            )
    msk = cv.GaussianBlur(msk, (0, 0), 1.38) + cv.GaussianBlur(msk, (0, 0), 4.7) * 0.4
    return cv.resize(msk, (a.shape[1], a.shape[0]))[:, :, None]


@lru_cache(None)
def falloff(h, w):
    y, x = np.mgrid[0:h, 0:w]
    return (1 - 0.21 * ((x / w - 0.49) ** 2 + (y / h - 0.48) ** 2) ** 1.24 * 3.35).astype("f")[:, :, None]


# precompute linear matrix coefficients from original chain:
# lum = 0.299 R + 0.587 G + 0.114 B  (cv2.cvtColor RGB2GRAY)
# out = (0.906*a + 0.094*lum - 0.35)*1.043 + 0.338 + tint
_C0 = 0.906 * 1.043
_C1 = 0.094 * 1.043
_W = np.array([0.299, 0.587, 0.114])  # cv2.cvtColor RGB2GRAY
_COEF = _C0 + _C1 * _W
_OFF = (0.338 - 0.35 * 1.043 + np.array([0.001, -0.002, 0.012])).astype(np.float32)
_MAT = np.zeros((3, 4), np.float64)
for _c in range(3):
    for _j in range(3):
        _MAT[_c, _j] = _C1 * _W[_j] + (_C0 if _c == _j else 0.0)
    _MAT[_c, 3] = float(_OFF[_c])


def grade_opt(a_in, t, proj, info, cache=None):
    h, w = a_in.shape[:2]
    a = a_in  # own buffer, mutated in place
    # steam
    st = steam_vec(a, t, proj, info)
    # mix steam in bbox of nonzero mask
    nz = np.nonzero(st[..., 0])
    if len(nz[0]):
        y0, y1 = nz[0].min(), nz[0].max() + 1
        x0, x1 = nz[1].min(), nz[1].max() + 1
        sub = a[y0:y1, x0:x1]
        s = st[y0:y1, x0:x1]
        col = np.float32([1.0, 0.885, 0.737])
        sub[...] = sub * (1 - s) + col * s
    # glow
    glow = cv.resize(np.maximum(0, a - 0.62), (180, 320), interpolation=cv.INTER_AREA)
    emission = cv.GaussianBlur(glow, (0, 0), 4.4) * 0.41 + cv.GaussianBlur(glow, (0, 0), 15) * 0.68
    a += cv.resize(emission, (w, h))
    a *= falloff(h, w)
    # linear + lum via cv2.transform single pass
    a = cv.transform(a, _MAT)
    # tone curve masked
    mask = a > 0.83
    v = a[mask]
    a[mask] = 0.83 + 0.181 * (1 - np.exp(-(v - 0.83) * 6.6))
    a = cv.GaussianBlur(a, (0, 0), 0.73 * w / 720)
    # grain cache
    seed = 900 + int(t * 12)
    if cache is None:
        cache = {}
    if cache.get("seed") != seed:
        grain = Rng(seed).standard_normal((640, 360), dtype="f")
        g = cv.resize(grain, (w, h)) * np.float32(0.0048)
        cache["grain3"] = np.repeat(g[:, :, None], 3, axis=2)
        cache["seed"] = seed
    a += cache["grain3"]
    np.clip(a, 0, 1, out=a)
    a *= 255.0
    a += 0.5
    return a.astype(np.uint8)


def step(label, fn, n=6):
    fn()
    t0 = time.perf_counter()
    for _ in range(n):
        out = fn()
    dt = (time.perf_counter() - t0) / n * 1000
    print(f"{label:34s} {dt:8.2f} ms")
    return out


def main():
    ref = orig_fx.grade(a0.copy(), t0, proj, info)
    step("orig grade", lambda: orig_fx.grade(a0.copy(), t0, proj, info))
    sv = steam_vec(a0, t0, proj, info)
    so = orig_fx.steam(a0, t0, proj, info)
    print("steam diff max", np.abs(sv - so).max(), "count", np.count_nonzero(sv != so))
    step("steam vec", lambda: steam_vec(a0, t0, proj, info))
    step("steam orig", lambda: orig_fx.steam(a0, t0, proj, info))
    out = step("opt grade", lambda: grade_opt(a0.copy(), t0, proj, info))
    diff = np.abs(out.astype(int) - ref.astype(int))
    print("GRADE diff max", diff.max(), "mean", diff.mean(), "count", np.count_nonzero(diff), "frac", np.count_nonzero(diff) / diff.size)
    # piece timings
    h, w = a0.shape[:2]
    def p1():
        b = a0.copy()
        return steam_vec(b, t0, proj, info)
    st = p1()
    nz = np.nonzero(st[..., 0])
    y0, y1, x0, x1 = nz[0].min(), nz[0].max() + 1, nz[1].min(), nz[1].max() + 1
    def p2():
        b = a0.copy()
        sub = b[y0:y1, x0:x1]
        s = st[y0:y1, x0:x1]
        sub[...] = sub * (1 - s) + np.float32([1.0, 0.885, 0.737]) * s
        return b
    bmix = p2()
    step("mix bbox", p2)
    print("bbox", y1 - y0, x1 - x0)
    def p3():
        return cv.resize(np.maximum(0, bmix - 0.62), (180, 320), interpolation=cv.INTER_AREA)
    glow = p3()
    step("glow", p3)
    def p4():
        return cv.GaussianBlur(glow, (0, 0), 4.4) * 0.41 + cv.GaussianBlur(glow, (0, 0), 15) * 0.68
    em = p4()
    step("glow blur", p4)
    def p5():
        b = bmix.copy()
        b += cv.resize(em, (w, h))
        return b
    bg = p5()
    step("glow add", p5)
    def p6():
        b = bg.copy()
        b *= falloff(h, w)
        return b
    bf = p6()
    step("falloff", p6)
    def p6b():
        b = bf.copy()
        return cv.transform(b, _MAT)
    blin = p6b()
    step("transform", p6b)
    def p7():
        b = blin.copy()
        mask = b > 0.83
        v = b[mask]
        b[mask] = 0.83 + 0.181 * (1 - np.exp(-(v - 0.83) * 6.6))
        return b
    btone = p7()
    step("tone mask", p7)
    def p8():
        return cv.GaussianBlur(btone, (0, 0), 0.73 * w / 720)
    bblur = p8()
    step("blur", p8)
    seed = 900 + int(t0 * 12)
    grain = Rng(seed).standard_normal((640, 360), dtype="f")
    g3 = np.repeat((cv.resize(grain, (w, h)) * np.float32(0.0048))[:, :, None], 3, axis=2)
    def p9():
        b = bblur.copy()
        b += g3
        return b
    bgrain = p9()
    step("grain add", p9)
    def p10():
        b = bgrain.copy()
        np.clip(b, 0, 1, out=b)
        b *= 255.0
        b += 0.5
        return b.astype(np.uint8)
    q = p10()
    step("quant", p10)
    diff = np.abs(q.astype(int) - ref.astype(int))
    print("FULL piped diff max", diff.max(), "count", np.count_nonzero(diff), "frac", np.count_nonzero(diff) / diff.size)


if __name__ == "__main__":
    main()
