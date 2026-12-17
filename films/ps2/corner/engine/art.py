"""Painted map processing for the V4 look.

Maps are kept small so that one texel is a visible dab of paint.  Sources are reduced by exact
area averaging, broken up with mineral grain and a three-octave wash, stored at half range and
filtered in `light.glsl` by `mapAt`.  The resampling reproduces, in float32 and operation for
operation, what the Afterrain V4 study got from OpenCV for its colour maps and wash fields, so a
map built here is the same map.

Images are float arrays in 0..1 with the top row first, as PIL reads them.
"""

from math import ceil, floor

import numpy as np
from PIL import Image

F = np.float32


def read(path):
    """An RGB image as float32 in 0..1."""
    return np.asarray(Image.open(path).convert("RGB"), dtype="f") / 255.0


def _cover(source, target):
    """Per target cell: the source cells it covers and the share of each (true area resampling)."""
    scale = 1.0 / (target / source)
    index, share = [], []
    for d in range(target):
        first = d * scale
        last = first + scale
        cell = min(scale, source - first)
        a, b = ceil(first), floor(last)
        b = min(b, source - 1)
        a = min(a, b)
        i, s = [], []
        if a - first > 1e-3:
            i.append(a - 1)
            s.append(F((a - first) / cell))
        for k in range(a, b):
            i.append(k)
            s.append(F(1.0 / cell))
        if last - b > 1e-3:
            i.append(b)
            s.append(F(min(min(last - b, 1.0), cell) / cell))
        index.append(i)
        share.append(s)
    return index, share


def _gather(rows, index, share):
    """Accumulate the covered cells of axis 0 in source order, the way a running sum would."""
    taps = max(map(len, index))
    out = None
    for k in range(taps):
        live = np.array([len(i) > k for i in index])
        at = np.array([i[k] if len(i) > k else 0 for i in index])
        w = np.array([s[k] if len(s) > k else 0 for s in share], dtype=F)
        term = rows[at] * w.reshape(-1, *[1] * (rows.ndim - 1))
        if out is None:
            assert live.all()
            out = term
        else:
            out[live] = (out + term)[live]
    return out


def _blocks(im, fy, fx):
    """Whole-number reduction: each block is summed in rows, four cells at a time, then scaled."""
    h, w = im.shape[0] // fy, im.shape[1] // fx
    cells = im[: h * fy, : w * fx].reshape(h, fy, w, fx, -1).transpose(0, 2, 1, 3, 4).reshape(h, w, fy * fx, -1)
    total = np.zeros((h, w, cells.shape[3]), F)
    n = fy * fx
    k = 0
    while k <= n - 4:
        total = total + (((cells[:, :, k] + cells[:, :, k + 1]) + cells[:, :, k + 2]) + cells[:, :, k + 3])
        k += 4
    while k < n:
        total = total + cells[:, :, k]
        k += 1
    return total * (F(1) / F(n))


def _enlarge(im, w, h):
    """Bilinear with each target cell pinned to the source cell it falls in (area mode, enlarging)."""

    def place(source, target):
        grow = target / source
        scale = 1.0 / grow
        cell, weight = [], []
        for d in range(target):
            s = floor(d * scale)
            f = F((d + 1) - (s + 1) * grow)
            cell.append(s)
            weight.append(F(0) if f <= 0 else F(f - F(floor(f))))
        return np.array(cell), np.array(weight, dtype=F)

    sh, sw = im.shape[:2]
    a = im.reshape(sh, sw, -1)
    x, fx = place(sw, w)
    fx = np.where((x < 0) | (x >= sw - 1), F(0), fx)
    x = np.clip(x, 0, sw - 1)
    one = F(1)
    rows = a[:, x] * (one - fx)[None, :, None] + a[:, np.minimum(x + 1, sw - 1)] * fx[None, :, None]
    edge = x >= sw - 1
    rows[:, edge] = a[:, x[edge]]
    y, fy = place(sh, h)
    out = rows[np.clip(y, 0, sh - 1)] * (one - fy)[:, None, None] + rows[np.clip(y + 1, 0, sh - 1)] * fy[:, None, None]
    return out.reshape(h, w, *im.shape[2:])


def size(im, w, h=None):
    """Area resampling of a float32 image to w by h.  Enlarging falls back to bilinear."""
    h = h or w
    im = np.asarray(im)
    assert im.dtype == F and im.ndim in (2, 3)
    sh, sw = im.shape[:2]
    if (sw, sh) == (w, h):
        return im.copy()
    sx, sy = 1.0 / (w / sw), 1.0 / (h / sh)
    if sx >= 1 and sy >= 1:
        a = im.reshape(sh, sw, -1)
        if abs(sx - round(sx)) < 2.220446049250313e-16 and abs(sy - round(sy)) < 2.220446049250313e-16:
            out = _blocks(a, round(sy), round(sx))
        else:
            xi, xs = _cover(sw, w)
            yi, ys = _cover(sh, h)
            out = _gather(_gather(a.transpose(1, 0, 2), xi, xs).transpose(1, 0, 2), yi, ys)
        return out.reshape(h, w, *im.shape[2:])
    return _enlarge(im, w, h)


def _fused(a, b, c):
    """a * b + c for float32 arrays, rounded once as a fused multiply-add rounds it."""
    p = a.astype("d") * b.astype("d")
    c = c.astype("d")
    s = p + c
    t = s - p
    tail = (p - (s - t)) + (c - t)
    r = s.astype(F)
    lost = (r.astype("d") != s) & (tail != 0)
    if lost.any():
        near = np.nextafter(r, np.where(s > r, np.inf, -np.inf).astype(F))
        half = (r.astype("d") + near.astype("d")) * 0.5 == s
        r = np.where(lost & half & ((tail > 0) == (near > r)), near, r)
    return r


def spread(im, w, h=None):
    """Bilinear enlargement of a float32 field, sampled at cell centres, across and then down.

    Each step is one fused lerp with a weight rounded from double, which is the arithmetic the
    wash noise of V4 was built with.
    """
    h = h or w
    im = np.asarray(im)
    assert im.dtype == F and im.ndim == 2
    sh, sw = im.shape
    if (sw, sh) == (w, h):
        return im.copy()

    def place(source, target):
        x = (np.arange(target) + 0.5) * (source / target) - 0.5
        cell = np.floor(x)
        clip = lambda v: np.clip(v, 0, source - 1).astype(int)
        return clip(cell), clip(cell + 1), (x - cell).astype(F)

    x0, x1, fx = place(sw, w)
    y0, y1, fy = place(sh, h)
    rows = _fused(im[:, x1] - im[:, x0], np.broadcast_to(fx, (sh, w)), im[:, x0])
    return _fused(rows[y1] - rows[y0], np.broadcast_to(fy[:, None], (h, w)), rows[y0])


class Painter:
    """Wash and grain drawn from one generator, so a library is fixed by its seed and its order."""

    def __init__(self, seed=1138):
        self.rng = np.random.default_rng(seed)

    def wash(self, w, h=None, l=0.065):
        h = h or w

        def field(f):
            return spread(self.rng.standard_normal((h // f, w // f), dtype="f"), w, h)

        return 1 + l * (field(1) + 0.7 * field(3) + 0.38 * field(7))[:, :, None]

    def mineral(self, source, n, amt):
        a = size(source, n)
        return (1 + amt * (a - a.mean()) / a.std()) * self.wash(n, l=0.05)


def pixels(im):
    """Upload form of a map: bottom row first, half range, 8 bits.  `mapAt` doubles it back."""
    return np.uint8(np.clip(im[::-1] * 0.5, 0, 1) * 255 + 0.5)
