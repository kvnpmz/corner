"""A tiny procedural painting kit: colour ramps, brush dabs, noise fields.

Everything works on float32 RGB arrays with values in display-ish 0..1+
(sRGB numbers used directly, as the rest of the test pipeline does).
"""
import cv2 as cv
import numpy as np

cv.setNumThreads(1)


def hx(h):
    return np.array(list(bytes.fromhex(h)), np.float32) / 255.0


def mixc(a, b, t):
    a = np.asarray(a, np.float32)
    b = np.asarray(b, np.float32)
    if np.ndim(t) == 2:
        t = t[..., None]
    return a * (1 - t) + b * t


def clamp01(a):
    return np.clip(a, 0, 1)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a * (1 - t) + b * t


def size(im, w, h=None, inter=cv.INTER_AREA):
    return cv.resize(im, (w, h or w), interpolation=inter)


def blur(a, s):
    if s <= 0:
        return a
    return cv.GaussianBlur(a, (0, 0), s)


def ramp(t, stops):
    """Piecewise-linear colour ramp. stops = [(pos, color), ...]."""
    t = np.clip(t, 0, 1)
    out = np.zeros((*t.shape, 3), np.float32)
    ps = [s[0] for s in stops]
    cs = [np.asarray(s[1], np.float32) for s in stops]
    out[:] = cs[0]
    for i in range(len(ps) - 1):
        w = np.clip((t - ps[i]) / (ps[i + 1] - ps[i] + 1e-9), 0, 1)
        w = w * w * (3 - 2 * w)
        seg = (t >= ps[i])[..., None]
        out = np.where(seg, cs[i] * (1 - w[..., None]) + cs[i + 1] * w[..., None], out)
    return out


def _grid_noise(h, w, cy, cx, rng, periodic=True):
    gy = max(2, int(round(h / cy)))
    gx = max(2, int(round(w / cx)))
    g = rng.standard_normal((gy, gx)).astype(np.float32)
    if periodic:
        p = 2
        gp = np.pad(g, ((0, 0), (0, 0)), mode="wrap")
        gp = np.concatenate([gp[:, -p:], gp, gp[:, :p]], 1)
        gp = np.concatenate([gp[-max(1, p // 2):, :], gp, gp[:max(1, p // 2), :]], 0)
        big = cv.resize(gp, (int(gx + 2 * p) * (w // gx) if False else w + 2 * w * p // gx,
                            h + 2 * h * max(1, p // 2) // gy), interpolation=cv.INTER_CUBIC)
        ox = int(w * p / gx)
        oy = int(h * max(1, p // 2) / gy)
        return big[oy:oy + h, ox:ox + w]
    return cv.resize(g, (w, h), interpolation=cv.INTER_CUBIC)


def fbm(w, h, rng, terms, norm=True):
    """terms: list of (cell_y, cell_x, amp)."""
    acc = np.zeros((h, w), np.float32)
    for cy, cx, amp in terms:
        acc += amp * _grid_noise(h, w, cy, cx, rng)
    if norm:
        acc = (acc - acc.mean()) / (acc.std() + 1e-6)
        acc = np.clip(acc / 2.4, -1, 1)
    return acc


def norm01(a, lo=1, hi=99):
    p0, p1 = np.percentile(a, [lo, hi])
    return np.clip((a - p0) / (p1 - p0 + 1e-9), 0, 1)


def gauss2(w, h, cx, cy, rx, ry, ang=0.0, power=1.0, x=None, y=None):
    if x is None:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x = x - cx
    y = y - cy
    if ang:
        c, s = np.cos(ang), np.sin(ang)
        x, y = x * c + y * s, -x * s + y * c
    d = (x / rx) ** 2 + (y / ry) ** 2
    if power != 1.0:
        return np.exp(-(d ** (power * 0.5)))
    return np.exp(-d)


def dab(img, x, y, rx, ry, ang, color, alpha=1.0, soft=1.1, bristle=0.0, rng=None, edge=0.85):
    """Alpha-blend one soft rotated brush dab into img (in place)."""
    h, w = img.shape[:2]
    r = max(rx, ry)
    x0, x1 = max(0, int(x - r - 1)), min(w, int(x + r + 2))
    y0, y1 = max(0, int(y - r - 1)), min(h, int(y + r + 2))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx, dy = xx - x, yy - y
    c, s = np.cos(ang), np.sin(ang)
    u = dx * c + dy * s
    v = -dx * s + dy * c
    # capsule-ish profile: rounded rectangle in local coords
    du = np.maximum(np.abs(u) - max(0.0, rx - ry * 0.9), 0.0)
    d = np.sqrt((du / max(ry, 0.6)) ** 2 + (v / max(ry, 0.6)) ** 2)
    prof = np.clip(1.0 - d / 1.02, 0, 1)
    prof = prof ** (soft * 1.35)
    if bristle > 0 and rng is not None:
        perp = v / max(ry, 1.0)
        streak = np.sin(perp * rng.uniform(6, 11) + rng.uniform(0, 6)) * 0.5 + 0.5
        prof *= 1.0 - bristle * (1.0 - streak)
    prof *= alpha
    cc = np.asarray(color, np.float32)
    sub = img[y0:y1, x0:x1]
    img[y0:y1, x0:x1] = sub * (1 - prof[..., None]) + cc * prof[..., None]


def stroke(img, rng, x, y, length, width, ang, color, alpha=0.8, bend=0.0, soft=1.0, bristle=0.0):
    """A thick dab; slightly bent if bend != 0."""
    dab(img, x, y, max(length * 0.5, 1.0), max(width * 0.5, 0.8), ang, color, alpha, soft, bristle, rng)


def scatter_strokes(img, rng, n, xr, yr, length, width, ang, color_fn, alpha=(0.25, 0.7),
                    soft=1.0, bristle=0.0, weight=None):
    """Scatter n strokes. xr/yr = (min,max). ang: (mean, spread) in radians.
    color_fn(x,y) -> rgb (array or tuple)."""
    h, w = img.shape[:2]
    for _ in range(n):
        for _try in range(8):
            x = rng.uniform(*xr)
            y = rng.uniform(*yr)
            if weight is None or rng.uniform(0, 1) < weight(x, y):
                break
        else:
            continue
        a = rng.normal(ang[0], ang[1]) if isinstance(ang, tuple) else ang
        ln = rng.uniform(*length) if isinstance(length, tuple) else length
        wd = rng.uniform(*width) if isinstance(width, tuple) else width
        c = color_fn(x, y)
        if c is None:
            continue
        c = np.asarray(c, np.float32) * rng.uniform(0.93, 1.07)
        al = rng.uniform(*alpha)
        dab(img, x, y, ln * 0.5, wd * 0.5, a, c, al, soft, bristle, rng)


def swirl_field(w, h, rng, scale=8, octaves=3):
    """Smooth 2-channel warp field roughly in [-1,1]."""
    dx = fbm(w, h, rng, [(scale * (2 ** i), scale * (2 ** i), 0.6 ** i) for i in range(octaves)])
    dy = fbm(w, h, rng, [(scale * (2 ** i), scale * (2 ** i), 0.6 ** i) for i in range(octaves)])
    return dx, dy


def warp(img, dx, dy, amplitude=10.0, wrap=cv.BORDER_REFLECT):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    mx = xx + dx * amplitude
    my = yy + dy * amplitude
    return cv.remap(img, mx, my, cv.INTER_LINEAR, borderMode=wrap)


def tooth(w, h, rng, amp=0.035, coarse=1.0):
    """Fine canvas/paper grain multiplier centered on 1."""
    n1 = rng.standard_normal((h, w)).astype(np.float32)
    n2 = cv.resize(rng.standard_normal((max(2, int(h / 3)), max(2, int(w / 3)))).astype(np.float32), (w, h),
                   interpolation=cv.INTER_CUBIC)
    return 1.0 + amp * (0.55 * n1 + coarse * 0.7 * n2)


def paint_rect(img, x, y, rx, ry, angle, color, alpha=1.0, rng=None, edge_jitter=0.0):
    """Opaque-ish painted patch with a soft, ragged edge (drawn as several dabs)."""
    c = np.asarray(color, np.float32)
    if edge_jitter <= 0:
        dab(img, x, y, rx, ry, angle, c, alpha, 0.75)
        return
    for i in range(7):
        ox = rng.normal(0, edge_jitter * rx) if rng is not None else 0
        oy = rng.normal(0, edge_jitter * ry) if rng is not None else 0
        dab(img, x + ox, y + oy, rx * rng.uniform(0.75, 1.0), ry * rng.uniform(0.75, 1.0),
            angle + (rng.normal(0, 0.18) if rng is not None else 0),
            c * rng.uniform(0.94, 1.06), alpha / 4.5, 0.9)


def save(img, path):
    from PIL import Image
    a = np.clip(img, 0, 1)
    Image.fromarray(np.uint8(a * 255 + 0.5)).save(path)
