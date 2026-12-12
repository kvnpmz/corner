"""head_paint.py - v6 S6: paint carl's face into the MakeHuman head's own UV layout.

WHY THIS IS A SEPARATE MODULE AND NOT PART OF cast.py's `atlas()`
The v1/v2 painter draws into cast.py's cylindrical unroll of the LOFT: it maps u -> theta and
v -> yf, so "the eye is at yf 0.462" is a function of the painter's own coordinate system.  The
MakeHuman head has a DIFFERENT unwrap - a 5-island layout at k=1.19 - so every one of those
coordinates lands somewhere else on the skull.  Running the old painter on the new head is exactly
the "face painted on the back of the skull" fault this plan exists to remove, and it is what the
first wired render showed.

So the face is painted POSITIONALLY: for every texel in the head's UV footprint, invert the UV to a
3D point on the mesh (barycentric, per triangle), and decide the texel's colour from THAT POINT -
its yf, its |x| as a fraction of head height, and how far forward it is.  The painter then does not
know or care what the unwrap is, so re-packing the islands cannot move the eye.

The colours are Marlon's, measured (PLAN-cast-v6-makehuman §4.3): forehead #8E5C3F, cheeks
#7D4E3A / #976149, chin #794E37, on the SKINS["mid"] ramp.  Paint is NEAREST with 6-bit quantise,
no mip chain - a sharper PS2 texture, not a filtered modern one.
"""

import numpy as np

RAMP = [(0x4D, 0x33, 0x28), (0x64, 0x45, 0x34), (0x7D, 0x58, 0x41),
        (0x93, 0x69, 0x4D), (0xA6, 0x7B, 0x5C), (0xB8, 0x8D, 0x6C)]
T_FOREHEAD = (0x8E, 0x5C, 0x3F)
T_CHEEK_L = (0x7D, 0x4E, 0x3A)
T_CHEEK_R = (0x97, 0x61, 0x49)
T_CHIN = (0x79, 0x4E, 0x37)

FWD_FRONT = -0.187
FWD_BACK = 0.044


EYE_W, EYE_H = 0.062, 0.021
NOSE_TOP, NOSE_BOT = 0.470, 0.640
MOUTH_Y = 0.735
CHIN_Y = 0.880
JAW_Y = 0.905


def _ramp_lookup(t):
    """`t` in 0..1 -> a colour on the SKINS['mid'] ramp (piecewise linear between its 6 stops)."""
    t = np.clip(t, 0.0, 1.0) * (len(RAMP) - 1)
    i = np.floor(t).astype(int)
    i = np.minimum(i, len(RAMP) - 2)
    f = (t - i)[..., None]
    a = np.array(RAMP, np.float32) / 255.0
    return a[i] * (1 - f) + a[i + 1] * f


def _soft(a, edge, w=0.012):
    x = (np.asarray(a, np.float64) - edge) / w
    return 1.0 / (1.0 + np.exp(-np.clip(x, -60.0, 60.0)))


def _band(a, lo, hi, w=0.012):
    return _soft(a, lo, w) * (1.0 - _soft(a, hi, w))


def paint(img, V, F, UV, S, crown, head_h, region_sdf=None, ramp=None):
    """Paint the head into `img` (S x S float RGB).  Returns img.

    For each triangle, rasterise its UV footprint, recover the barycentric coordinate of every
    texel, and evaluate the colour at the corresponding 3D point.  No texture-space template is
    involved, so the paint follows the mesh however the islands are packed.
    """
    global RAMP
    if ramp is not None:
        saved, RAMP = RAMP, [tuple(float(c) * 255.0 for c in r) for r in ramp]
        try:
            return paint(img, V, F, UV, S, crown, head_h, region_sdf)
        finally:
            RAMP = saved
    H = float(head_h)
    tri_uv = UV[F]
    tri_3d = V[F]

    px = tri_uv * (S - 1)
    for i in range(len(F)):
        xs = px[i, :, 0]
        ys = px[i, :, 1]
        x0, x1 = int(np.floor(xs.min())), int(np.ceil(xs.max()))
        y0, y1 = int(np.floor(ys.min())), int(np.ceil(ys.max()))
        if x1 < 0 or y1 < 0 or x0 > S - 1 or y0 > S - 1:
            continue
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(S - 1, x1), min(S - 1, y1)
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = ((ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2]))
        if abs(d) < 1e-12:
            continue
        l0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / d
        l1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / d
        l2 = 1.0 - l0 - l1
        inside = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        if not inside.any():
            continue
        P = (l0[..., None] * tri_3d[i, 0] + l1[..., None] * tri_3d[i, 1]
             + l2[..., None] * tri_3d[i, 2])
        col = colour_at(P, crown, H)
        m = inside
        sub = img[y0:y1 + 1, x0:x1 + 1]
        sub[m] = col[m]
    return img


def colour_at(P, crown, H):
    """The face's colour at 3D points `P` (cast coordinates: Y up, face at -z)."""
    yf = (crown - P[..., 1]) / H
    ax = np.abs(P[..., 0]) / H
    z = P[..., 2]
    fwd = np.clip((FWD_BACK - z) / (FWD_BACK - FWD_FRONT), 0, 1)

    t = 0.46
    t += 0.34 * _band(yf, 0.13, 0.355) * _band(ax, 0.0, 0.285)
    t -= 0.34 * _band(yf, 0.375, 0.505) * _band(ax, 0.030, 0.330)
    t += 0.22 * _band(yf, 0.515, 0.625) * _band(ax, 0.085, 0.290)
    t -= 0.30 * _band(yf, 0.600, 0.790) * _soft(ax, 0.225, 0.045)
    t -= 0.26 * _band(yf, 0.855, 0.975)
    t -= 0.30 * (1.0 - fwd) * _soft(yf, 0.315, 0.045)
    t += 0.10 * fwd * _band(yf, 0.50, 0.62) * _band(ax, 0.0, 0.10)
    col = _ramp_lookup(t)

    face = _soft(fwd, 0.45, 0.10)
    brow = _band(yf, BROW_Y - BROW_T / 2, BROW_Y + BROW_T / 2, 0.008) * \
        _band(ax, 0.030, 0.215) * face
    col = col * (1 - 0.55 * brow[..., None]) + \
        (np.array(RAMP[0], np.float32) / 255.0) * (0.55 * brow[..., None])

    lid = _band(yf, EYE_Y - EYE_H - 0.016, EYE_Y - EYE_H, 0.006) * \
        _band(ax, EYE_AX - EYE_W / 2, EYE_AX + EYE_W / 2, 0.010) * face
    col = col * (1 - 0.30 * lid[..., None]) + \
        (np.array(RAMP[5], np.float32) / 255.0) * (0.30 * lid[..., None])
    slot = _band(yf, EYE_Y - EYE_H, EYE_Y + EYE_H, 0.005) * \
        _band(ax, EYE_AX - EYE_W / 2, EYE_AX + EYE_W / 2, 0.008) * face
    col = col * (1 - 0.86 * slot[..., None]) + \
        (np.array([0.13, 0.06, 0.05], np.float32)) * (0.86 * slot[..., None])
    iris = _band(yf, EYE_Y - 0.010, EYE_Y + 0.010, 0.004) * \
        _band(ax, EYE_AX - 0.026, EYE_AX + 0.026, 0.005) * face
    col = col * (1 - 0.55 * iris[..., None]) + \
        (np.array(RAMP[1], np.float32) / 255.0) * (0.55 * iris[..., None])

    dorsum = _band(ax, 0.0, 0.040, 0.010) * _band(yf, NOSE_TOP, NOSE_BOT, 0.012) * face
    col = col * (1 - 0.22 * dorsum[..., None]) + \
        (np.array(RAMP[4], np.float32) / 255.0) * (0.22 * dorsum[..., None])
    alar = _band(yf, NOSE_BOT - 0.030, NOSE_BOT + 0.006, 0.006) * \
        _band(ax, 0.038, 0.078, 0.008) * face
    col = col * (1 - 0.70 * alar[..., None]) + \
        (np.array([0.14, 0.07, 0.05], np.float32)) * (0.70 * alar[..., None])
    under = _band(yf, NOSE_BOT + 0.004, NOSE_BOT + 0.026, 0.006) * \
        _band(ax, 0.0, 0.052, 0.010) * face
    col = col * (1 - 0.62 * under[..., None]) + \
        (np.array(RAMP[0], np.float32) / 255.0) * (0.62 * under[..., None])

    lipu = _band(yf, MOUTH_Y - 0.024, MOUTH_Y - 0.004, 0.005) * _band(ax, 0.0, 0.075) * face
    lipd = _band(yf, MOUTH_Y + 0.004, MOUTH_Y + 0.026, 0.005) * _band(ax, 0.0, 0.068) * face
    line = _band(yf, MOUTH_Y - 0.004, MOUTH_Y + 0.004, 0.003) * _band(ax, 0.0, 0.070) * face
    col = col * (1 - 0.14 * lipu[..., None]) + \
        (np.array(RAMP[2], np.float32) / 255.0) * (0.14 * lipu[..., None])
    col = col * (1 - 0.10 * lipd[..., None]) + \
        (np.array(RAMP[3], np.float32) / 255.0) * (0.10 * lipd[..., None])
    col = col * (1 - 0.80 * line[..., None]) + \
        (np.array([0.15, 0.08, 0.06], np.float32)) * (0.80 * line[..., None])

    chin = _band(yf, CHIN_Y - 0.030, CHIN_Y + 0.010, 0.010) * _band(ax, 0.0, 0.090) * face
    col = col * (1 - 0.10 * chin[..., None]) + \
        (np.array(RAMP[3], np.float32) / 255.0) * (0.10 * chin[..., None])

    return col.astype(np.float32)
