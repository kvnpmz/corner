from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

import cv2 as cv

from model import Rng, ease, np, sat

# Precomputed u samples and constants for the two projected steam wisps.
_US = np.arange(0.0, 1.0, 0.018)
_AGE = _US * 0.76
_ONE_MINUS_U14 = 1 - _US**1.4
_EASE_U14 = ease(_US * 14)
_THICK = np.array([2 + int(u * 4) for u in _US], dtype=np.int32)
_SIN_U13 = _US * 13
_SIN_MINUS_U10 = -_US * 10
_SIN_U18 = _US * 18
_SIN_27U = 27 * _US
_X0_TERM = -0.016 * _US * (0.4 + _US)
_X1_TERM = 0.4 + _US
_Y_TERM = _US * 0.232

# Linear grading matrix: combines 0.906*a + 0.094*luma(a), contrast 1.043,
# offset 0.338 and tint into one universal 3x4 colour transform.
_C0 = 0.906 * 1.043
_C1 = 0.094 * 1.043
_W = np.array([0.299, 0.587, 0.114])
_OFF = (0.338 - 0.35 * 1.043 + np.array([0.001, -0.002, 0.012])).astype(np.float32)
_MAT = np.zeros((3, 4), np.float64)
for _c in range(3):
    for _j in range(3):
        _MAT[_c, _j] = _C1 * _W[_j] + (_C0 if _c == _j else 0.0)
    _MAT[_c, 3] = float(_OFF[_c])

_STEAM_COLOR = np.float32([1.0, 0.885, 0.737])
_GRAIN_KEY = None
_GRAIN = None


@lru_cache(None)
def falloff(h, w):
    y, x = np.mgrid[0:h, 0:w]
    return (1 - 0.21 * ((x / w - 0.49) ** 2 + (y / h - 0.48) ** 2) ** 1.24 * 3.35).astype("f")[:, :, None]


def _action_vectors(ts):
    """Vectorised cup transform and centre for scene.action sampled along the steam wake."""
    def s(a, b):
        return ease((ts - a) / (b - a))

    up = s(0.35, 1.62) - s(2.50, 3.76)
    sip = s(1.59, 2.17) - s(2.24, 2.55)
    turn = s(3.11, 3.85)
    yaw = -10 - 4 * up + 46 * turn + 1.5 * np.sin(ts * 3)
    pitch = 12 - 5 * up - 9 * sip - 12 * turn + 2.6 * np.sin(np.pi * turn) + 1.4 * np.sin(ts * 4)
    cy, sy = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    cp, sp = np.cos(np.radians(pitch)), np.sin(np.radians(pitch))
    r0 = np.radians(-3 + turn * 5)
    cr_, sr_ = np.cos(r0), np.sin(r0)
    n = len(ts)
    M = np.empty((n, 3, 3), np.float64)
    M[:, 0, 0] = cr_
    M[:, 0, 1] = -sr_
    M[:, 0, 2] = 0.0
    M[:, 1, 0] = cp * sr_
    M[:, 1, 1] = cp * cr_
    M[:, 1, 2] = -sp
    M[:, 2, 0] = sp * sr_
    M[:, 2, 1] = sp * cr_
    M[:, 2, 2] = cp
    R = np.empty((n, 3, 3), np.float64)
    R[:, 0, :] = cy[:, None] * M[:, 0, :] + sy[:, None] * M[:, 2, :]
    R[:, 1, :] = M[:, 1, :]
    R[:, 2, :] = -sy[:, None] * M[:, 0, :] + cy[:, None] * M[:, 2, :]
    lean = 0.06 * up
    lift = 0.004 * np.sin(3 * ts) - 0.013 * up + 0.002 * turn
    center = np.stack([0.003 * np.sin(ts * 3) + 0.013 * turn, 0.531 + lift, 0.049 + lean], axis=1)
    mouth = center + R @ np.array([0, -0.068, 0.099])
    tilt = -3 * up - 22 * sip
    cy2, sy2 = np.cos(np.radians(-10 - 3 * up)), np.sin(np.radians(-10 - 3 * up))
    cp2, sp2 = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
    CR = np.empty((n, 3, 3), np.float64)
    CR[:, 0, 0] = cy2
    CR[:, 0, 1] = sy2 * sp2
    CR[:, 0, 2] = sy2 * cp2
    CR[:, 1, 0] = 0.0
    CR[:, 1, 1] = cp2
    CR[:, 1, 2] = -sp2
    CR[:, 2, 0] = -sy2
    CR[:, 2, 1] = cy2 * sp2
    CR[:, 2, 2] = cy2 * cp2
    crv = CR @ np.array([0, 0.105, -0.046])
    seated = np.array([-0.042, 0.001, 0.428])
    cup = seated[None, :] * (1 - up[:, None]) + (mouth - crv) * up[:, None]
    cup[:, 2] += 0.084 * np.sin(np.pi * up)
    return cup, CR


def steam(a, t, proj, info):
    # Advect the two wisps from past rim positions, then diffuse them on a coarse grid.
    ts = t - _AGE
    cup_prev, cr_prev = _action_vectors(ts)
    m = np.zeros((480, 270), np.float32)
    upv = info["up"]
    for j in range(2):
        off = np.array([0.007 - 0.021 * j, 0.101, 0.0])
        w = cup_prev + cr_prev @ off
        nowv = info["cup"] + info["cr"] @ off
        w = w * (1 - 0.78) + nowv * 0.78
        x = 0.008 * np.sin(t * 5 + _SIN_U13 + j * 0.46) + 0.016 * np.sin(
            t * 4.2 + _SIN_MINUS_U10 + j * 0.51
        )
        w[:, 0] += _X0_TERM + _X1_TERM * x
        w[:, 1] += _Y_TERM
        w[:, 2] += 0.013 * np.sin(t * 4 + _SIN_U18)
        q = proj(w) * [270, 480]
        alpha = (
            (0.54 - j * 0.24)
            * _ONE_MINUS_U14
            * _EASE_U14
            * (0.85 + 0.14 * np.sin(_SIN_27U + t * 7.0))
        )
        alpha *= 1 - 0.74 * upv**4
        for i in range(1, len(_US)):
            cv.line(m, tuple(np.int32(q[i - 1])), tuple(np.int32(q[i])), float(alpha[i]), int(_THICK[i]))
    m = cv.GaussianBlur(m, (0, 0), 1.38) + cv.GaussianBlur(m, (0, 0), 4.7) * 0.4
    return cv.resize(m, (a.shape[1], a.shape[0]))[:, :, None]


def _grain(h, w, seed):
    global _GRAIN_KEY, _GRAIN
    key = (seed, h, w)
    if key != _GRAIN_KEY:
        grain = Rng(seed).standard_normal((640, 360), dtype="f")
        g = cv.resize(grain, (w, h)) * np.float32(0.0048)
        _GRAIN = np.repeat(g[:, :, None], 3, axis=2)
        _GRAIN_KEY = key
    return _GRAIN


_LIN_TINT = np.float32([0.001, -0.002, 0.012])
_LIN_THREADS = 6
_LIN_POOL = None


def _linear(a):
    """Exact float32 linear grade, parallelised row-stripes with NumPy."""
    global _LIN_POOL
    if _LIN_POOL is None:
        _LIN_POOL = ThreadPoolExecutor(max_workers=_LIN_THREADS)
    h = a.shape[0]
    lum = cv.cvtColor(a, cv.COLOR_RGB2GRAY)
    nt = _LIN_THREADS
    bounds = [(h * i // nt, h * (i + 1) // nt) for i in range(nt)]

    def work(b):
        r0, r1 = b
        s = slice(r0, r1)
        xs = a[s]
        ls = lum[s]
        ls *= np.float32(0.094)
        xs *= np.float32(0.906)
        xs += ls[:, :, None]
        xs -= np.float32(0.35)
        xs *= np.float32(1.043)
        xs += np.float32(0.338)
        xs += _LIN_TINT

    list(_LIN_POOL.map(work, bounds))


def grade(a, t, proj, info):
    # `a` is the freshly read-back frame and is consumed in place.
    h, w = a.shape[:2]
    st = steam(a, t, proj, info)
    ys, xs = np.nonzero(st[..., 0])
    if len(ys):
        y0, y1 = ys.min(), ys.max() + 1
        x0, x1 = xs.min(), xs.max() + 1
        sub = a[y0:y1, x0:x1]
        s = st[y0:y1, x0:x1]
        sub[...] = sub * (1 - s) + _STEAM_COLOR * s
    # Diffusion, shoulder rolloff, edge falloff.
    glow = cv.resize(np.maximum(0, a - 0.62), (180, 320), interpolation=cv.INTER_AREA)
    emission = cv.GaussianBlur(glow, (0, 0), 4.4) * 0.41 + cv.GaussianBlur(glow, (0, 0), 15) * 0.68
    a += cv.resize(emission, (w, h))
    a *= falloff(h, w)
    _linear(a)
    mask = a > 0.83
    v = a[mask]
    a[mask] = 0.83 + 0.181 * (1 - np.exp(-(v - 0.83) * 6.6))
    a = cv.GaussianBlur(a, (0, 0), 0.73 * w / 720)
    a += _grain(h, w, 900 + int(t * 12))
    np.clip(a, 0, 1, out=a)
    a *= 255.0
    a += 0.5
    return a.astype(np.uint8)
