"""cast.py - the cast: parametric bodies, one skeleton, one 256 px atlas each, exported as GLB
with skinning and clips.

Why the head is a single skin loft, crown to collar
---------------------------------------------------
The cheap way to build a head is a head ball plus a neck cylinder, and it fails exactly where
the camera goes: the two shells meet under the jaw, the chin overhangs the neck, and at a 200 %
crop the join is a floating rim with background between the throat and the jaw.  Here the head
and the neck are ONE ring loft (rows yf 0..1.19, chin at yf 1.00), so there is no join to seam.
The jaw is a change of ring shape - zf drops from 0.306 to 0.195 between yf 0.86 and 0.975 - not
a different object.  The collar covers the bottom of that loft, so the neck/shirt join is also
hidden.

The face is modelled, not painted flat: 32 columns x 27 rows, with the columns packed toward the
front-centre (0, 5, 10, 15, 21 deg ...) because that is where the nose and the mouth are.  A ring
that is uniform in angle spends eight of its twenty vertices on the back of the skull and leaves
the nose 1.5 vertices wide - which is why the previous face read as a crease down a plank.

Winding and normals
-------------------
Every part is oriented at build time by signed area against its own centroid
(``orient_outward``), so a shell cannot ship inside out.  The hair previously wound the wrong
way and therefore shaded with ambient only: a flat dark cap.  That class of bug is now
impossible to ship silently, and the count of flipped parts goes into the evidence file.

The arm hangs from the deltoid, and the deltoid is a shirt-coloured cap
-----------------------------------------------------------------------
The upper arm sits at x = the shoulder joint and its top ring is buried inside the chest loft,
so no background can show between limb and torso.  What the eye reads as "detached" is the
colour break and a silhouette gap, so the vest continues over the shoulder as a shoulder cap in
shirt material, and the bare arm emerges from under it - the tank-top strap of the reference.

Atlas: one 256 px map, but the face gets a 164 x 164 region
-----------------------------------------------------------
A 2x2 quadrant atlas gives the face 128 px around the whole head, which is ~4 px per eye.  The
face region here is 164 px wide across the *front half* of the head only; the back half samples a
plain skin strip that is flush to the face region's right edge, and the face region's own edge is
painted in that same flat skin, so the seam between them is a continuation, not a cut.

usage: python3 kit/cast.py [--only NAME]
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import head_mh  # noqa: E402  - the decimated MakeHuman CC0 head (from tmp/castv6-mh), all actors
import head_paint  # noqa: E402  - paints the MH head positionally, in each actor's own skin ramp
ROOT = os.path.abspath(os.path.join(HERE, ".."))
S = 256

THETA_HALF = [0.0, 5.0, 10.0, 15.0, 21.0, 28.0, 36.0, 45.0, 55.0, 66.0, 78.0, 92.0,
              108.0, 126.0, 146.0, 168.0, 180.0]

def ring_degs():
    """Ring order: back -> +x side -> front -> -x side -> back.  The closing edge is at the
    BACK, under the hair, so the face is one unbroken band of texture."""
    hi = sorted([t for t in THETA_HALF if 0.0 < t < 180.0], reverse=True)
    return [180.0] + hi + [0.0] + [-t for t in sorted(hi)]

COL_DEG = np.array(ring_degs())
THETAS = [math.radians(t) for t in COL_DEG]
NC = len(THETAS)

ROWS = [
    (0.000, 0.036, 0.095, -0.095),
    (0.035, 0.108, 0.185, -0.200),
    (0.075, 0.182, 0.262, -0.282),
    (0.125, 0.240, 0.315, -0.342),
    (0.180, 0.275, 0.342, -0.376),
    (0.240, 0.297, 0.356, -0.400),
    (0.300, 0.310, 0.362, -0.420),
    (0.350, 0.317, 0.363, -0.430),
    (0.395, 0.321, 0.362, -0.435),
    (0.430, 0.323, 0.356, -0.437),
    (0.455, 0.324, 0.352, -0.435),
    (0.480, 0.325, 0.350, -0.431),
    (0.535, 0.326, 0.354, -0.421),
    (0.575, 0.324, 0.357, -0.409),
    (0.615, 0.320, 0.359, -0.393),
    (0.655, 0.315, 0.357, -0.377),
    (0.700, 0.300, 0.351, -0.361),
    (0.735, 0.292, 0.346, -0.351),
    (0.770, 0.283, 0.341, -0.341),
    (0.805, 0.274, 0.335, -0.331),
    (0.845, 0.262, 0.327, -0.319),
    (0.880, 0.246, 0.315, -0.310),
    (0.915, 0.224, 0.288, -0.300),
    (0.945, 0.196, 0.250, -0.288),
    (0.975, 0.198, 0.205, -0.272),
    (1.030, 0.200, 0.188, -0.260),
    (1.110, 0.206, 0.188, -0.252),
    (1.190, 0.224, 0.200, -0.246),
]
YFS = np.array([r[0] for r in ROWS])
HWS = np.array([r[1] for r in ROWS])
ZFS = np.array([r[2] for r in ROWS])
ZBS = np.array([r[3] for r in ROWS])
ROW_V = np.arange(len(ROWS)) / (len(ROWS) - 1.0)

F = {
    "brow": 0.398, "eye": 0.462, "eye_x": 0.105, "lid": 0.487,
    "cheek": 0.535, "nose_wing": 0.622, "nose_base": 0.660,
    "lip_up": 0.715, "mouth": 0.752, "lip_dn": 0.787, "chin": 0.865,
    "jaw": 0.890, "throat": 0.975, "hairline": 0.205,
}

REG = {
    "face":  (0.000, 0.000, 0.640, 0.640),
    "nhalf": (0.640, 0.000, 0.800, 0.640),
    "ear":   (0.640, 0.660, 0.780, 0.800),
    "limb":  (0.812, 0.000, 0.998, 0.300),
    "shirt": (0.812, 0.320, 0.998, 0.620),
    "trou":  (0.812, 0.640, 0.998, 0.940),
    "hair":  (0.020, 0.680, 0.300, 0.980),
    "shoe":  (0.330, 0.680, 0.470, 0.800),
}

def head_u(deg):
    """Atlas u across the head: the frontal band (+-90 deg) gets 80 % of the width, the back
    20 %.  Piecewise linear in theta, so paint and geometry share one mapping."""
    t = (180.0 - np.asarray(deg, np.float64)) / 360.0
    return np.interp(t, [0.0, 0.25, 0.75, 1.0], [0.0, 0.10, 0.90, 1.0])

COL_U = head_u(COL_DEG)

def soft(a, edge, w=0.006):
    return 1.0 / (1.0 + np.exp(-(a - edge) / w))

def band(a, lo, hi, w=0.006):
    return soft(a, lo, w) * (1.0 - soft(a, hi, w))

def gy(ax, yf, cx, cy, sx, sy):
    return np.exp(-(((ax - cx) / sx) ** 2 + ((yf - cy) / sy) ** 2) / 2.0)

def sculpt(x, yf, w):
    """Frontward displacement, in head-height units.  `w` scales facial features by build.
    x is in head units (a half width is ~0.30), yf 0 at the crown and 1 at the chin."""
    ax = np.abs(x)
    d = 0.0
    d += 0.019 * w["brow"] * gy(ax, yf, 0.062, 0.398, 0.105, 0.032)
    d -= 0.005 * gy(ax, yf, 0.0, 0.432, 0.028, 0.016)
    d -= 0.019 * w["socket"] * gy(ax, yf, 0.105, 0.462, 0.060, 0.032)
    d -= 0.006 * gy(ax, yf, 0.105, 0.435, 0.064, 0.015)
    d += 0.004 * gy(ax, yf, 0.105, 0.490, 0.052, 0.011)
    d += 0.016 * w["cheek"] * gy(ax, yf, 0.195, 0.545, 0.072, 0.058)
    d -= 0.013 * w["hollow"] * gy(ax, yf, 0.180, 0.655, 0.064, 0.050)
    d -= 0.009 * gy(ax, yf, 0.268, 0.335, 0.055, 0.080)
    d += 0.028 * w["nose"] * gy(ax, yf, 0.0, 0.470, 0.034, 0.075)
    d += 0.070 * w["nose"] * gy(ax, yf, 0.0, 0.590, 0.036, 0.042)
    d += 0.040 * w["nose"] * gy(ax, yf, 0.0, 0.632, 0.040, 0.030)
    d += 0.038 * w["nose"] * gy(ax, yf, 0.055, 0.625, 0.032, 0.028)
    d -= 0.017 * gy(ax, yf, 0.050, 0.656, 0.021, 0.014)
    d -= 0.006 * gy(ax, yf, 0.0, F["nose_base"] + 0.020, 0.020, 0.012)
    d += 0.018 * w["lip"] * gy(ax, yf, 0.0, F["lip_up"], 0.058, 0.019)
    d -= 0.011 * gy(ax, yf, 0.0, F["mouth"], 0.060, 0.008)
    d += 0.020 * w["lip"] * gy(ax, yf, 0.0, F["lip_dn"], 0.052, 0.019)
    d -= 0.013 * gy(ax, yf, 0.0, F["lip_dn"] + 0.035, 0.050, 0.017)
    d += 0.028 * w["chin"] * gy(ax, yf, 0.0, F["chin"], 0.062, 0.034)
    d += 0.007 * w["jaw"] * gy(ax, yf, 0.195, F["jaw"], 0.062, 0.048)
    return d

def face_weight(theta):
    """displacement only pulls the front of the ring, never the back of the skull"""
    return max(0.0, math.cos(theta)) ** 1.5

def ring_pt(theta, yf, hw, zf, zb, w, grow=0.0):
    s, c = math.sin(theta), math.cos(theta)
    x = (hw + grow) * math.copysign(abs(s) ** 0.88, s)
    zc, hd = 0.5 * (zf + zb), 0.5 * (zf - zb)
    p = 0.62 if c > 0 else 0.86
    z = zc + (hd + grow) * math.copysign(abs(c) ** p, c)
    if grow == 0.0:
        z += sculpt(x, yf, w) * face_weight(theta)
    return x, z

def prof(yf):
    return (np.interp(yf, YFS, HWS), np.interp(yf, YFS, ZFS), np.interp(yf, YFS, ZBS))

def head_uv(theta_deg, yf):
    """Front half -> the face region, one-to-one in theta.  Back half -> the flat skin strip
    that sits immediately to its right in the atlas, so the seam samples one colour."""
    v = float(np.interp(yf, YFS, ROW_V))
    return float(head_u(theta_deg)), v

def head_mesh(w, head_h, crown):
    """One loft: crown -> brow -> eyes -> jaw -> throat -> neck base.  Y up, facing +z."""
    V, UV = [], []
    for yf, hw, zf, zb in ROWS:
        for theta in THETAS:
            x, z = ring_pt(theta, yf, hw, zf, zb, w)
            V.append([x * head_h, crown - yf * head_h, z * head_h])
            UV.append(head_uv(math.degrees(theta), yf))
    F = []
    for r in range(len(ROWS) - 1):
        for j in range(NC):
            j2 = (j + 1) % NC
            a, b = r * NC + j, r * NC + j2
            c, d = (r + 1) * NC + j2, (r + 1) * NC + j
            F.append((a, b, c))
            F.append((a, c, d))
    top = len(V)
    V.append([0.0, crown + 0.004 * head_h, 0.004 * head_h])
    UV.append((0.5, 0.0))
    for j in range(NC):
        F.append(((j + 1) % NC, j, top))
    last = (len(ROWS) - 1) * NC
    V.append([0.0, crown - 1.196 * head_h, -0.02 * head_h])
    UV.append((0.5, 1.0))
    for j in range(NC):
        F.append((last + (j + 1) % NC, last + j, len(V) - 1))
    return np.array(V, np.float64), np.array(F, np.int64), np.array(UV, np.float64)

def ear_mesh(side, head_h, crown, w):
    """An ear is a rim, a concha and a tragus - three rings, not a disc.
    Local frame: +x is out of the head, the ring stands in the y-z plane."""
    yf = 0.462
    hw, zf, zb = prof(yf)
    x0 = side * hw * 0.965
    ry, rz = 0.132, 0.072
    zc = 0.5 * (zf + zb) - 0.012
    A, B, C = [], [], []
    for k in range(8):
        a = 2 * math.pi * k / 8
        y = -yf + ry * math.cos(a)
        z = zc + rz * math.sin(a) - 0.016 * (-math.cos(a))
        A.append([x0 * head_h, y * head_h + crown, z * head_h])
        B.append([(x0 + side * 0.050) * head_h, (y * 0.95 - 0.004) * head_h + crown,
                  (zc + (z - zc) * 0.90) * head_h])
        C.append([(x0 + side * 0.028) * head_h, (y * 0.64 - 0.006) * head_h + crown,
                  (zc + (z - zc) * 0.55) * head_h])
    ctr = [(x0 + side * 0.024) * head_h, (-yf + 0.014) * head_h + crown, (zc + 0.004) * head_h]
    V = np.array(A + B + C + [ctr], np.float64)
    F = []
    for j in range(8):
        j2 = (j + 1) % 8
        quad = [(j, j2, 8 + j2), (j, 8 + j2, 8 + j)]
        inner = [(8 + j, 8 + j2, 16 + j2), (8 + j, 16 + j2, 16 + j)]
        fan = [(16 + j, 16 + j2, 24)]
        for tri in quad + inner + fan:
            F.append(tri if side > 0 else (tri[0], tri[2], tri[1]))
    UV = []
    for k in range(8):
        a = 2 * math.pi * k / 8
        UV.append([0.5 + 0.48 * math.cos(a), 0.5 + 0.48 * math.sin(a)])
    for k in range(8):
        a = 2 * math.pi * k / 8
        UV.append([0.5 + 0.44 * math.cos(a), 0.5 + 0.44 * math.sin(a)])
    for k in range(8):
        a = 2 * math.pi * k / 8
        UV.append([0.5 + 0.26 * math.cos(a), 0.5 + 0.26 * math.sin(a)])
    UV.append([0.5, 0.5])
    return V, np.array(F, np.int64), np.array(UV, np.float64)

def loft(sections, sides=10, close_bottom=True, close_top=True):
    """A tube through (y, rx, rz, cx, cz).  Y up, the ring lies in the x-z plane."""
    V, F = [], []
    for (y, rx, rz, cx, cz) in sections:
        for k in range(sides):
            a = 2 * math.pi * k / sides
            V.append([cx + rx * math.cos(a), y, cz + rz * math.sin(a)])
    for r in range(len(sections) - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            a, b = r * sides + k, r * sides + k2
            c, d = (r + 1) * sides + k2, (r + 1) * sides + k
            F += [(a, c, b), (a, d, c)]
    UV = []
    for r in range(len(sections)):
        for k in range(sides):
            UV.append([k / sides, r / max(1, len(sections) - 1.0)])
    if close_bottom:
        cb = len(V)
        V.append([sections[0][3], sections[0][0], sections[0][4]])
        UV.append([0.5, 0.0])
        for k in range(sides):
            F.append((cb, k, (k + 1) % sides))
    if close_top:
        ct = len(V)
        n = len(sections) - 1
        V.append([sections[-1][3], sections[-1][0], sections[-1][4]])
        UV.append([0.5, 1.0])
        for k in range(sides):
            F.append((ct, n * sides + (k + 1) % sides, n * sides + k))
    V = np.array(V, np.float64)
    F, _ = orient_outward(V, np.array(F, np.int64))
    return V, F, np.array(UV, np.float64)

def spheremesh(rad, cx, cy, cz, rings=6, segs=8, ry=None, rz=None):
    """A low-poly ball, flat-shaded: a deltoid cap, a knee, a fist."""
    ry = rad if ry is None else ry
    rz = rad if rz is None else rz
    V, F, UV = [], [], []
    for i in range(rings + 1):
        t = i / rings
        phi = math.pi * t
        for k in range(segs):
            a = 2 * math.pi * k / segs
            V.append([cx + ry * math.sin(phi) * math.cos(a),
                      cy + rad * math.cos(phi),
                      cz + rz * math.sin(phi) * math.sin(a)])
            UV.append([k / segs, t])
    for i in range(rings):
        for k in range(segs):
            k2 = (k + 1) % segs
            a, b = i * segs + k, i * segs + k2
            c, d = (i + 1) * segs + k2, (i + 1) * segs + k
            F += [(a, b, c), (a, c, d)]
    return np.array(V, np.float64), np.array(F, np.int64), np.array(UV, np.float64)

def boxmesh(x0, x1, y0, y1, z0, z1):
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    z0, z1 = min(z0, z1), max(z0, z1)
    V = np.array([[x, y, z] for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], np.float64)
    F = np.array([[0, 2, 3], [0, 3, 1], [4, 5, 7], [4, 7, 6],
                  [0, 1, 5], [0, 5, 4], [2, 6, 7], [2, 7, 3],
                  [0, 4, 6], [0, 6, 2], [1, 3, 7], [1, 7, 5]], np.int64)
    UV = np.array([[0, 0], [1, 0], [0, 1], [1, 1]] * 2, np.float64)
    return V, F, UV

def region_uv(uv, key):
    o0, v0, o1, v1 = REG[key]
    uv = np.clip(uv, 0, 1)
    return np.stack([o0 + uv[:, 0] * (o1 - o0), v0 + uv[:, 1] * (v1 - v0)], 1)

def orient_outward(V, F, centre=None):
    """Signed-area test against the part's own centroid.  Returns (F, flipped).  A closed shell
    whose faces average to the wrong side is inside out - which is exactly a flat-shaded cap
    whose normals point into the skull."""
    if centre is None:
        centre = V.mean(axis=0)
    tri = V[F]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    mid = tri.mean(axis=1) - centre
    score = float(np.sum(np.einsum("ij,ij->i", n, mid)))
    if score < 0:
        return F[:, ::-1].copy(), 1
    return F, 0

class Figure:
    def __init__(self, name, height=1.80, build="average", skin="mid", shirt="#B8B2A4",
                 trousers="#3F5675", hair="#2A1F18", shoe="#2A241D", seed=1):
        self.name = name
        self.h = height
        self.build = build
        self.skin = skin
        self.shirt = shirt
        self.trousers = trousers
        self.hair = hair
        self.shoe = shoe
        self.seed = seed
        self.parts = []
        self.flipped = 0
        self.build_mesh()
        self.build_rig()

    def build_mesh(self):
        H = self.h
        s = H / 1.80
        head_h = H / 7.0
        self.head_h = head_h
        crown = H - 0.006 * H
        self.crown = crown
        self.chin = crown - head_h
        hw = {"brow": 1.0, "socket": 1.0, "cheek": 1.0, "hollow": 1.0,
              "nose": 1.0, "lip": 1.0, "chin": 1.0, "jaw": 1.0}
        if self.build == "heavy":
            hw.update({"cheek": 1.20, "jaw": 1.26, "chin": 1.14, "hollow": 0.74})
        elif self.build == "slim":
            hw.update({"cheek": 0.88, "jaw": 0.88, "socket": 1.12, "hollow": 1.12})
        self.feat = hw

        # every actor's head is MakeHuman's base mesh, decimated (head_mh.py), with its own unwrap
        # into face+nhalf (u 0..0.80, v 0..0.64).  The ears are inside the one shell, so the old
        # ear parts are gone.  Hair colour, skin ramp, height and build stay each actor's own.
        V, F, UV = head_mh.part(crown, head_h)
        self.parts.append((V, F, UV, "skin"))
        self.head_verts = len(V)
        self.head_height = head_h
        self.head_V = V

        tw = {"average": 0.150, "heavy": 0.170, "slim": 0.140}[self.build] * s
        self.tw = tw
        torso = [
            (0.535 * H, tw * 1.00, tw * 0.65, 0, 0.004 * s),
            (0.575 * H, tw * 1.01, tw * 0.66, 0, 0.002 * s),
            (0.625 * H, tw * 1.00, tw * 0.65, 0, 0.0),
            (0.670 * H, tw * 1.01, tw * 0.66, 0, 0.0),
            (0.710 * H, tw * 1.08, tw * 0.69, 0, 0.002 * s),
            (0.750 * H, tw * 1.18, tw * 0.73, 0, 0.003 * s),
            (0.783 * H, tw * 1.27, tw * 0.76, 0, 0.003 * s),
            (0.808 * H, tw * 1.32, tw * 0.78, 0, 0.001 * s),
            (0.820 * H, tw * 1.19, tw * 0.71, 0, 0.0),
            (0.830 * H, tw * 0.90, tw * 0.60, 0, 0.0),
            (0.836 * H, tw * 0.50, tw * 0.44, 0, 0.0),
        ]
        tv, tf, tuv = loft(torso, sides=14)
        self.parts.append((tv, tf, region_uv(tuv, "shirt"), "shirt"))
        hips = [
            (0.545 * H, tw * 0.90, tw * 0.60, 0, 0),
            (0.520 * H, tw * 1.18, tw * 0.71, 0, 0),
            (0.490 * H, tw * 1.24, tw * 0.73, 0, 0),
            (0.460 * H, tw * 1.19, tw * 0.70, 0, 0),
        ]
        hv, hf, huv = loft(hips, sides=12)
        self.parts.append((hv, hf, region_uv(huv, "trou"), "trousers"))

        self.arm_x = tw * 1.16
        for sd in (1, -1):
            ax = sd * self.arm_x
            arm = [
                (0.812 * H, 0.044 * s, 0.046 * s, ax - sd * 0.006 * s, 0.0),
                (0.800 * H, 0.060 * s, 0.062 * s, ax, 0.0),
                (0.778 * H, 0.057 * s, 0.059 * s, ax + sd * 0.005 * s, 0.0),
                (0.740 * H, 0.051 * s, 0.053 * s, ax + sd * 0.011 * s, 0.002 * s),
                (0.695 * H, 0.047 * s, 0.049 * s, ax + sd * 0.016 * s, 0.005 * s),
                (0.650 * H, 0.042 * s, 0.044 * s, ax + sd * 0.019 * s, 0.008 * s),
                (0.605 * H, 0.044 * s, 0.046 * s, ax + sd * 0.021 * s, 0.012 * s),
                (0.558 * H, 0.038 * s, 0.040 * s, ax + sd * 0.023 * s, 0.015 * s),
                (0.515 * H, 0.032 * s, 0.034 * s, ax + sd * 0.024 * s, 0.017 * s),
            ]
            av, af, auv = loft(arm, sides=10)
            self.parts.append((av, af, region_uv(auv, "limb"), "skin"))
            hx = ax + sd * 0.027 * s
            pv, pf, pu = boxmesh(hx - 0.038 * s, hx + 0.038 * s, 0.470 * H, 0.515 * H,
                                 -0.026 * s, 0.026 * s)
            self.parts.append((pv, pf, region_uv(pu, "limb"), "skin"))
            fv, ff, fu = boxmesh(hx - 0.034 * s, hx + 0.034 * s, 0.405 * H, 0.470 * H,
                                 -0.021 * s, 0.021 * s)
            self.parts.append((fv, ff, region_uv(fu, "limb"), "skin"))
            tv_, tf_, tu = boxmesh(hx - sd * 0.066 * s, hx - sd * 0.028 * s, 0.462 * H,
                                   0.502 * H, -0.010 * s, 0.026 * s)
            self.parts.append((tv_, tf_, region_uv(tu, "limb"), "skin"))

        for sd in (1, -1):
            lx = sd * tw * 0.59
            leg = [
                (0.520 * H, 0.100 * s, 0.104 * s, lx, 0.0),
                (0.440 * H, 0.095 * s, 0.098 * s, lx, 0.002 * s),
                (0.360 * H, 0.086 * s, 0.090 * s, lx, 0.004 * s),
                (0.270 * H, 0.072 * s, 0.080 * s, lx, 0.006 * s),
                (0.200 * H, 0.066 * s, 0.074 * s, lx, 0.006 * s),
                (0.120 * H, 0.056 * s, 0.064 * s, lx, 0.004 * s),
                (0.062 * H, 0.049 * s, 0.057 * s, lx, 0.0),
            ]
            lv, lf, luv = loft(leg, sides=10)
            self.parts.append((lv, lf, region_uv(luv, "trou"), "trousers"))
            sv, sf, su = boxmesh(lx - 0.054 * s, lx + 0.054 * s, 0.0, 0.062 * H,
                                 -0.088 * s, 0.078 * s)
            self.parts.append((sv, sf, region_uv(su, "shoe"), "shoe"))

        hV, hF, hUV = self.hair_shell(head_h, crown, hw)
        self.parts.append((hV, hF, region_uv(hUV, "hair"), "hair"))

    def _shoulder_caps(self, H, tw, s):
        """The vest continues over the shoulder: a shirt-coloured cap that the bare arm emerges
        from underneath.  Without it the colour break at the deltoid is a hard ring."""
        V, F, UV = [], [], []
        for sd in (1, -1):
            cv, cf, cu = spheremesh(0.038 * s, sd * tw * 1.16, 0.797 * H, 0.0,
                                    rings=4, segs=10, ry=0.068 * s, rz=0.064 * s)
            F = F + [tuple(t) for t in (cf + len(V))]
            V = V + [list(v) for v in cv]
            UV = UV + [list(u) for u in cu]
        return (np.array(V, np.float64), np.array(F, np.int64),
                region_uv(np.array(UV, np.float64), "limb"))

    def hair_shell(self, head_h, crown, w):
        """A BUZZ CUT, fitted per direction to the MakeHuman skull (reference: tmp/castv6-mh/audit/
        ref/marlon_head.png, m5/head_front.png - flat to the scalp, a hard straight line-up high on
        the forehead, a sharp corner at the temple down to just above the ear, short at the nape).

        Built in a spherical frame about the head centre C (the same C evidence/hair_clearance.py
        measures from).  Each shell vertex is C + d * (R(d) + standoff), where R(d) is the skull's
        own largest extent along d over every skull vertex inside a cone around d.  The cone is wider
        than the grid spacing, so the flat facet between two shell vertices also stays outside the
        skull.  Rows run from the crown (polar angle 0) down to the hairline in that column."""
        hv = self.head_V
        C = np.array([0.0, crown - 0.5 * head_h, 0.5 * (hv[:, 2].max() + hv[:, 2].min())])
        D = hv - C
        Rv = np.linalg.norm(D, axis=1)
        U = D / np.maximum(Rv[:, None], 1e-9)
        STANDOFF = 0.004                       # m: a buzz cut lies on the scalp
        CONE = math.radians(18.0)

        def hairline(theta):
            """yf of the hairline in column theta (0 = the face, +z).  Measured on m5/head_front:
            line-up at yf 0.215, straight across the brow, temple corner down to 0.37."""
            d = abs(math.degrees(theta))
            if d < 38:
                return 0.215
            if d < 50:
                return 0.215 + (0.370 - 0.215) * (d - 38) / 12.0     # the hard temple corner
            if d < 105:
                return 0.370 + (0.400 - 0.370) * (d - 50) / 55.0     # over the ear
            if d < 150:
                return 0.400 + (0.600 - 0.400) * (d - 105) / 45.0    # behind the ear
            return 0.600 + (0.640 - 0.600) * (d - 150) / 30.0        # nape

        def direction(alpha, theta):
            return np.array([math.sin(alpha) * math.sin(theta), math.cos(alpha),
                             math.sin(alpha) * math.cos(theta)])

        def reach(d):
            m = U @ d > math.cos(CONE)
            proj = (D[m] @ d) if m.any() else np.array([0.5 * head_h])
            return float(proj.max())

        def alpha_at(theta, yf):
            """polar angle in this column whose skull point is at height crown - yf * head_h."""
            target = crown - yf * head_h
            best, prev = 0.0, None
            for al in np.linspace(0.0, math.radians(150.0), 151):
                d = direction(al, theta)
                y = C[1] + d[1] * reach(d)
                if y <= target:
                    if prev is None:
                        return al
                    pa, py = prev
                    k = (py - target) / max(1e-9, py - y)
                    return pa + (al - pa) * k
                prev = (al, y)
                best = al
            return best

        ts = [0.08, 0.20, 0.34, 0.48, 0.62, 0.75, 0.88, 1.0]
        V, UV = [], []
        for t in ts:
            for theta in THETAS:
                al = t * alpha_at(theta, hairline(theta))
                d = direction(al, theta)
                V.append(list(C + d * (reach(d) + STANDOFF)))
                UV.append([(math.degrees(theta) + 180.0) / 360.0, t])
        sides = NC
        F = []
        for r in range(len(ts) - 1):
            for j in range(sides):
                j2 = (j + 1) % sides
                a0, b0 = r * sides + j, r * sides + j2
                c0, d0 = (r + 1) * sides + j2, (r + 1) * sides + j
                F.append((a0, b0, c0))
                F.append((a0, c0, d0))
        top = len(V)
        up = np.array([0.0, 1.0, 0.0])
        V.append(list(C + up * (reach(up) + STANDOFF)))
        UV.append([0.5, 0.0])
        for j in range(sides):
            F.append((top, (j + 1) % sides, j))
        V, F = np.array(V, np.float64), np.array(F, np.int64)
        # closing pass: a skull vertex the flat facets still cut under (ray from C, the same test
        # evidence/hair_clearance.py makes) pushes that facet's three vertices out along their own
        # directions from C until it clears by 1 mm.  Repeats until nothing is inside.
        for _ in range(20):
            moved = False
            A, B, Cc = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
            e1, e2 = B - A, Cc - A
            for p, d, r in zip(hv, U, Rv):
                pv = np.cross(d, e2)
                det = (e1 * pv).sum(1)
                ok = np.abs(det) > 1e-12
                inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
                tv = C - A
                u = (tv * pv).sum(1) * inv
                qv = np.cross(tv, e1)
                v = (qv * d).sum(1) * inv
                t = (e2 * qv).sum(1) * inv
                hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
                if not hit.any():
                    continue
                k = np.where(hit)[0][np.argmax(t[hit])]
                gap = t[k] - r
                if gap < 0.001:
                    for vi in F[k]:
                        q = V[vi] - C
                        V[vi] = C + q * (1.0 + (0.001 - gap) / max(1e-9, float(np.linalg.norm(q))))
                    moved = True
            if not moved:
                break
        return V, F, np.array(UV, np.float64)

    def build_rig(self):
        """Bone transforms are scaled to the figure's height; joint positions are the same
        fractions of height for every actor, so one rig drives all of them."""
        k = self.h / 1.80
        self.bone_pos = []
        self.bone_parent = []
        for name, parent, p in BONES:
            self.bone_pos.append(np.array(p, np.float64) * k)
            self.bone_parent.append(-1 if parent is None else [b[0] for b in BONES].index(parent))
        self.segments = []
        for i, (name, parent, p) in enumerate(BONES):
            a = self.bone_pos[i]
            kids = [j for j, bp in enumerate(self.bone_parent) if bp == i]
            if kids:
                b = np.mean([self.bone_pos[j] for j in kids], axis=0)
            else:
                b = a + np.array([0, 0.04 * k, 0])
            self.segments.append((a, b, name))

    def weights(self, V):
        """Two-bone linear blend from distance to each bone segment, with the head pinned
        rigidly so the face never smears, and the feet pinned to their foot bones."""
        n = len(V)
        W = np.zeros((n, len(BONES)))
        J = np.zeros((n, len(BONES)), np.uint8)
        head_i = [b[0] for b in BONES].index("head")
        for vi, p in enumerate(V):
            best = []
            for bi, (a, b, nm) in enumerate(self.segments):
                ab = b - a
                t = np.clip(np.dot(p - a, ab) / max(1e-9, np.dot(ab, ab)), 0, 1)
                d = np.linalg.norm(p - (a + ab * t))
                best.append((d, bi))
            best.sort()
            top = best[:2]
            if p[1] > 0.805 * self.h:
                top = [(0.0, head_i)]
            d0, i0 = top[0]
            if len(top) > 1 and top[1][0] < d0 * 1.6:
                d1, i1 = top[1]
                w0 = 1.0 / (d0 + 1e-4)
                w1 = 1.0 / (d1 + 1e-4)
                s = w0 + w1
                W[vi, i0], W[vi, i1] = w0 / s, w1 / s
                J[vi, 0], J[vi, 1] = i0, i1
            else:
                W[vi, i0] = 1.0
                J[vi, 0] = i0
        return W, J

    def atlas(self):
        """256 px, regions per REG.  Six flat skin values, painted feature planes, one dither."""
        img = np.zeros((S, S, 3), np.float32)
        skin = SKINS[self.skin]
        shirt = np.array([int(self.shirt[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
        trou = np.array([int(self.trousers[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
        hair = np.array([int(self.hair[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
        shoe = np.array([int(self.shoe[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
        feat = {
            "brow": skin[1] * 0.52, "lipup": skin[4] * 0.90, "lipdn": skin[3] * 0.92,
            "lipln": skin[0] * 0.72, "sclera": np.array([0.72, 0.67, 0.60]),
            "iris": np.array([0.28, 0.24, 0.16]), "pupil": np.array([0.09, 0.08, 0.07]),
            "lidln": skin[1] * 0.66, "nostril": skin[0] * 0.62, "cavity": np.array([0.13, 0.06, 0.05]),
        }

        def rect(key):
            u0, v0, u1, v1 = REG[key]
            return int(round(u0 * S)), int(round(v0 * S)), int(round(u1 * S)), int(round(v1 * S))

        def put(mask, colour, a=1.0, box=None):
            m = np.clip(mask * a, 0, 1)
            if box is None:
                img[:] = img * (1 - m[..., None]) + colour * m[..., None]
            else:
                x0, y0, x1, y1 = box
                sub = img[y0:y1, x0:x1]
                mm = m[..., None]
                img[y0:y1, x0:x1] = sub * (1 - mm) + colour * mm

        bx0, by0, bx1, by1 = rect("face")
        W, Hh = bx1 - bx0, by1 - by0
        ys, xs = np.mgrid[0:Hh, 0:W]
        fu, fv = (xs + 0.5) / W, (ys + 0.5) / Hh
        order = np.argsort(COL_U)
        uu, tt = COL_U[order], COL_DEG[order]
        th_deg = np.interp(fu, uu, tt)
        th = np.radians(th_deg)
        x_norm = np.sign(np.sin(th)) * np.abs(np.sin(th)) ** 0.88
        yf = np.interp(fv, ROW_V, YFS)
        hwv = np.interp(yf, YFS, HWS)
        x = x_norm * hwv
        ax = np.abs(x)
        onface = np.ones_like(fu, dtype=bool)
        img[by0:by1, bx0:bx1] = skin[2]

        def face(mask, colour, a=1.0):
            put(mask, colour, a, box=(bx0, by0, bx1, by1))

        def blob(cx, cy, sx, sy):
            return np.exp(-(((ax - cx) / sx) ** 2 + ((yf - cy) / sy) ** 2) / 2.0)

        face(band(yf, 0.165, 0.365) * band(ax, 0.0, 0.23), skin[3])
        face(blob(0.0, 0.320, 0.10, 0.09) * 0.55, skin[4])
        face(soft(ax, 0.225, 0.055) * band(yf, 0.230, 0.480) * 0.9, skin[1])
        face(band(ax, 0.115, 0.250) * band(yf, 0.500, 0.585) * 0.85, skin[3])
        face(blob(0.185, 0.650, 0.066, 0.055) * 0.85, skin[1])
        face(soft(ax, 0.175, 0.045) * band(yf, 0.780, 0.985) * 0.95, skin[1])
        face(blob(0.135, 0.740, 0.045, 0.090) * 0.55, skin[1])
        face(blob(0.0, F["mouth"] + 0.052, 0.105, 0.048) * 0.55, skin[1])
        face(band(yf, 0.418, 0.452) * band(ax, 0.020, 0.190) * 0.45, skin[1])
        face(blob(0.0, F["chin"], 0.064, 0.042) * 0.95, skin[4])
        face(band(yf, 0.948, 1.20), skin[2])
        face(band(yf, 0.958, 1.03) * band(ax, 0.0, 0.30) * 0.55, skin[1])
        face(band(yf, 1.03, 1.20) * band(ax, 0.0, 0.16) * 0.35, skin[1])
        face(band(yf, F["chin"] - 0.005, F["chin"] + 0.060) * band(ax, 0.0, 0.030) * 0.40,
             skin[2])

        for sd in (1, -1):
            bxs = sd * x
            tt_ = np.clip((bxs - 0.014) / 0.170, 0, 1)
            yline = 0.395 - 0.018 * tt_ + 0.024 * tt_ ** 2
            thick = 0.032 * (1 - 0.32 * tt_ ** 2)
            face(band(bxs, 0.014, 0.176) * (np.abs(yf - yline) < thick), feat["brow"])
            face(band(bxs, 0.014, 0.176) * (np.abs(yf - yline - 0.013) < thick * 0.55)
                 * 0.35, feat["brow"])

        for sd in (1, -1):
            cx = sd * F["eye_x"]
            ex = np.abs(x - cx)
            face(blob(cx, 0.462, 0.066, 0.032), skin[1])
            face(blob(cx, 0.436, 0.072, 0.016) * 0.9, skin[0])
            op = (ex / 0.060) ** 2 + ((yf - 0.460) / 0.027) ** 2
            face(op < 1.0, feat["sclera"])
            ir = (ex / 0.032) ** 2 + ((yf - 0.464) / 0.027) ** 2
            face((op < 1.0) * (ir < 1.0), feat["iris"])
            face((op < 1.0) * (ir < 0.42), feat["pupil"])
            face(blob(cx - 0.014, 0.4545, 0.010, 0.0075) * 0.95,
                 np.array([0.88, 0.85, 0.80]))
            face(band(yf, 0.4395, 0.4475) * band(ex, 0.0, 0.056), feat["lidln"])
            face(band(yf, 0.4475, 0.4550) * band(ex, 0.0, 0.052) * 0.9, skin[0])
            face(band(yf, 0.4840, 0.4915) * band(ex, 0.006, 0.048) * 0.75, feat["lidln"])
            face(blob(cx, 0.4990, 0.050, 0.018) * 0.55, skin[2])
            face(blob(cx, 0.5170, 0.056, 0.022) * 0.45, skin[1])

        face(band(ax, 0.0, 0.020) * band(yf, 0.450, 0.615), skin[4])
        face(soft(ax, 0.030, 0.014) * band(yf, 0.490, 0.665) * 0.9, skin[1])
        for sd in (1, -1):
            face(((x * sd) > 0) * blob(0.062, 0.628, 0.026, 0.030) * 0.8, skin[1])
        face(blob(0.0, 0.636, 0.034, 0.026) * 0.95, skin[5])
        face(blob(0.0, 0.606, 0.016, 0.013) * 0.55, skin[4])
        for sd in (1, -1):
            face(blob(0.036, 0.660, 0.017, 0.011) * 0.95, feat["nostril"])
        face(band(yf, 0.656, 0.676) * band(ax, 0.0, 0.058) * 0.55, skin[1])
        face(band(yf, 0.650, 0.670) * band(ax, 0.030, 0.070) * 0.7, skin[1])

        face(band(ax, 0.0, 0.082) * band(yf, F["lip_up"] - 0.018, F["lip_up"] + 0.017), feat["lipup"])
        face(band(ax, 0.0, 0.074) * band(yf, F["lip_dn"] - 0.012, F["lip_dn"] + 0.018), feat["lipdn"])
        face(band(ax, 0.0, 0.080) * (np.abs(yf - F["mouth"]) < 0.0062), feat["lipln"])
        for sd in (1, -1):
            face(blob(0.074, F["mouth"], 0.013, 0.009) * 0.9, feat["lipln"])
        face(band(ax, 0.0, 0.018) * band(yf, F["nose_base"] + 0.004, F["lip_up"] - 0.004)
             * 0.55, skin[2])
        face(band(ax, 0.0, 0.024) * band(yf, F["lip_up"] - 0.006, F["lip_up"] + 0.012)
             * 0.30, skin[5])

        x0, y0, x1, y1 = rect("nhalf")
        img[y0:y1, x0:x1] = skin[2]
        ramp = (np.arange(y1 - y0) / max(1, y1 - y0))[:, None, None]
        img[y0:y1, x0:x1] = np.clip(img[y0:y1, x0:x1] * (0.96 + 0.06 * ramp), 0, 1)

        x0, y0, x1, y1 = rect("ear")
        ey, exx = np.mgrid[0:y1 - y0, 0:x1 - x0]
        eu = (exx + 0.5) / (x1 - x0)
        ev = (ey + 0.5) / (y1 - y0)
        er = np.sqrt((eu - 0.5) ** 2 + (ev - 0.5) ** 2)
        img[y0:y1, x0:x1] = skin[1]
        ear_box = (x0, y0, x1, y1)
        put(band(er, 0.40, 0.50) * 0.95, skin[3], box=ear_box)
        put(band(er, 0.22, 0.38) * 0.95, skin[2], box=ear_box)
        put((er < 0.24) * 0.95, skin[0], box=ear_box)
        put((er < 0.10) * 0.95, np.array([0.12, 0.06, 0.05]), box=ear_box)
        put((((eu - 0.66) ** 2 + (ev - 0.55) ** 2) < 0.020) * 0.9, skin[1], box=ear_box)

        n = np.random.default_rng(self.seed)
        x0, y0, x1, y1 = rect("limb")
        yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0]
        ramp = 0.94 + 0.10 * (np.sin((xx + yy) * 0.06) * 0.5 + 0.5)
        img[y0:y1, x0:x1] = np.clip(skin[3][None, None, :] * ramp[..., None], 0, 1)

        x0, y0, x1, y1 = rect("shirt")
        yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0]
        weave = (np.sin(yy * 1.9) * np.sin(xx * 1.7)) * 0.5 + 0.5
        sh = shirt[None, None, :] * (0.93 + 0.11 * weave[..., None])
        sh = sh * (0.985 + 0.03 * n.random((y1 - y0, x1 - x0))[..., None])
        img[y0:y1, x0:x1] = np.clip(sh, 0, 1)
        img[y1 - 3:y1, x0:x1] = np.clip(shirt * 1.06, 0, 1)
        img[y0:y0 + 2, x0:x1] = np.clip(shirt * 0.88, 0, 1)

        x0, y0, x1, y1 = rect("trou")
        yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0]
        twill = (np.sin((xx + yy) * 1.35) * 0.5 + 0.5) * 0.65
        tr = trou[None, None, :] * (0.89 + 0.17 * twill[..., None])
        tr = tr * (0.98 + 0.04 * n.random((y1 - y0, x1 - x0))[..., None])
        img[y0:y1, x0:x1] = np.clip(tr, 0, 1)
        img[y0:y0 + 4, x0:x1] = np.clip(trou * 1.18, 0, 1)

        x0, y0, x1, y1 = rect("hair")
        for k in range(3):
            a = y0 + (y1 - y0) * k // 3
            b = y0 + (y1 - y0) * (k + 1) // 3
            shade = 0.86 + 0.11 * k
            img[a:b, x0:x1] = np.clip(hair * shade, 0, 1)
        img[y1 - 5:y1, x0:x1] = np.clip(hair * 0.72, 0, 1)

        x0, y0, x1, y1 = rect("shoe")
        img[y0:y1, x0:x1] = np.clip(shoe * (0.96 + 0.06 * n.random((y1 - y0, x1 - x0))[..., None]), 0, 1)
        img[y0:y0 + 3, x0:x1] = np.clip(shoe * 0.7, 0, 1)

        img = np.clip(img, 0, 1)
        # the MakeHuman head has its own unwrap: paint it positionally, in this actor's skin
        hv, hf, huv, _ = self.parts[0]
        head_paint.paint(img, hv, hf, huv, S, self.crown, self.head_height, ramp=skin)
        img = np.clip(img, 0, 1)
        bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.5
        bd = np.tile(bayer, (S // 4, S // 4))[..., None]
        step = 1 / 31.0
        img = np.clip(np.round((img + bd * step * 0.9) / step) * step, 0, 1)
        return img.astype(np.float32)

    def assemble(self):
        V, F, UV, MAT, VOFS, FLIP = [], [], [], [], 0, 0
        for (pv, pf, puv, key) in self.parts:
            pf, fl = orient_outward(pv, pf)
            FLIP += fl
            V.append(pv)
            F.append(pf + VOFS)
            UV.append(puv)
            MAT.append(np.full(len(pf), MATIDX[key], np.uint32))
            VOFS += len(pv)
        self.V = np.vstack(V).astype(np.float64)
        self.F = np.vstack(F).astype(np.int64)
        self.UV = np.vstack(UV).astype(np.float64)
        self.FM = np.concatenate(MAT)
        self.N = face_normals(self.V, self.F)
        self.W, self.J = self.weights(self.V)
        # the shoes ride their own foot bone, rigidly.  weights()'s docstring always said so, but
        # by distance half of each shoe went to `root` (measured: 8 of 16 verts) - harmless while
        # root never moved, and it sank the shoes 0.475 m through the floor once the seated rig
        # lowered root to put the hips on the seat.
        names = [bb[0] for bb in BONES]
        # `root` carries no geometry: its segment runs the centreline floor->hips and caught 79
        # crotch/hem verts, which the seated rig (root lowered 0.475 m) dragged below the seat.
        # Below the knee that weight belongs to the shin on its side (6 hem verts went to hips
        # first and swung 0.26 m below the floor when seated); above the knee, to the hips.
        ri, hi = names.index("root"), names.index("hips")
        knee_y = self.bone_pos[names.index("shin.L")][1]
        for vi in np.where(self.W[:, ri] > 0)[0]:
            if self.V[vi, 1] < knee_y:
                tgt = names.index("shin.L" if self.V[vi, 0] >= 0 else "shin.R")
            else:
                tgt = hi
            self.W[vi, tgt] += self.W[vi, ri]
            self.W[vi, ri] = 0.0
            self.J[vi][self.J[vi] == ri] = tgt
        # the trouser crotch hangs 0.275 m below the hip joint (the era's cut) and rode the hips
        # rigidly: seated, it stayed hanging under the level thighs.  Below the hip it blends into
        # the thigh on its own side (both at the midline), fully so 0.20 m down.
        hip_y = self.bone_pos[hi][1]
        trou = np.zeros(len(self.V), bool)
        trou[np.unique(self.F[self.FM == MATIDX["trousers"]])] = True
        tl, tr = names.index("thigh.L"), names.index("thigh.R")
        for vi in np.where(trou & (self.W[:, hi] > 0.5) & (self.V[:, 1] < hip_y - 0.03))[0]:
            k = min(1.0, (hip_y - self.V[vi, 1]) / 0.20)
            x = self.V[vi, 0]
            fl = 1.0 if x > 0.01 else (0.0 if x < -0.01 else 0.5)
            wh = self.W[vi, hi]
            self.W[vi, hi] = wh * (1 - k)
            self.W[vi, tl] += wh * k * fl
            self.W[vi, tr] += wh * k * (1 - fl)
        shoe = np.zeros(len(self.V), bool)
        shoe[np.unique(self.F[self.FM == MATIDX["shoe"]])] = True
        for side, sg in (("L", 1.0), ("R", -1.0)):
            m = shoe & (np.sign(self.V[:, 0]) == sg)
            self.W[m] = 0.0
            self.W[m, names.index("foot." + side)] = 1.0
            self.J[m] = 0
            self.J[m, 0] = names.index("foot." + side)
        self.flipped = FLIP
        return self

    def manifold_check(self):
        """Every edge must be used by exactly two triangles, counting a shared position as one
        vertex.  Open edges are expected only where a part is meant to meet another (a collar,
        a wrist); a shell that is inside out or missing a cap shows up here first."""
        from collections import Counter
        q = np.round(self.V, 5)
        key = {}
        ids = np.zeros(len(q), np.int64)
        for i, p in enumerate(q):
            k = (p[0], p[1], p[2])
            ids[i] = key.setdefault(k, len(key))
        edges = Counter()
        for tri in self.F:
            a, b, c = ids[tri[0]], ids[tri[1]], ids[tri[2]]
            for e in ((a, b), (b, c), (c, a)):
                edges[tuple(sorted(e))] += 1
        open_e = sum(1 for v in edges.values() if v != 2)
        self.open_edges = open_e
        return open_e, len(edges)

    def gcast(self):
        V = self.V
        tris = len(self.F)
        foot = float(V[:, 1].min())
        head = V[:self.head_verts]
        y_lo = self.crown - 0.70 * self.head_h
        y_hi = self.crown - 0.55 * self.head_h
        band_ = (head[:, 1] > y_lo) & (head[:, 1] < y_hi)
        nose = head[band_ & (np.abs(head[:, 0]) < 0.012), 2].max()
        cheek = head[band_ & (np.abs(np.abs(head[:, 0]) - 0.046) < 0.012), 2]
        nose_proj = float(nose - cheek.max()) if len(cheek) else 0.0
        skull_w = float(head[:, 0].max())
        # the ears are inside the MakeHuman shell: measure them in the ear band of the head itself
        eb = (head[:, 1] > self.crown - 0.68 * self.head_h) & (head[:, 1] < self.crown - 0.38 * self.head_h)
        tb = (head[:, 1] > self.crown - 0.38 * self.head_h) & (head[:, 1] < self.crown - 0.26 * self.head_h)
        ear_w = float(np.abs(head[eb, 0]).max())
        skull_w = float(np.abs(head[tb, 0]).max())
        names = [b[0] for b in BONES]
        sh = self.bone_pos[names.index("upperarm.L")]
        hd = self.bone_pos[names.index("hand.L")]
        drop = (sh[1] - hd[1]) / max(1e-9, float(np.linalg.norm(sh - hd)))
        hv, hf, _, _ = self.parts[-1]
        hn = face_normals(hv, hf)
        cen = hv[hf].mean(axis=1)
        cen[:, 1] -= (self.crown - 0.55 * self.head_h)
        cen[:, 2] -= -0.01
        hn /= np.maximum(np.linalg.norm(hn, axis=1, keepdims=True), 1e-9)
        cdir = cen / np.maximum(np.linalg.norm(cen, axis=1, keepdims=True), 1e-9)
        hair_facing = float(np.mean(np.einsum("ij,ij->i", hn, cdir)))
        return dict(tris=tris, head_ratio=self.h / self.head_height, foot=foot,
                    nose_proj=nose_proj, ear_out=ear_w - skull_w, arm_down=drop,
                    hair_facing=hair_facing, head_open=self._part_open(self.parts[0]))

    @staticmethod
    def _part_open(part):
        from collections import Counter
        V, F, _, _ = part
        q = np.round(V, 5)
        key = {}
        ids = np.zeros(len(q), np.int64)
        for i, p in enumerate(q):
            ids[i] = key.setdefault((p[0], p[1], p[2]), len(key))
        edges = Counter()
        for tri in F:
            a, b, c = ids[tri[0]], ids[tri[1]], ids[tri[2]]
            for e in ((a, b), (b, c), (c, a)):
                edges[tuple(sorted(e))] += 1
        return sum(1 for v in edges.values() if v != 2)

BONES = [
    ("root", None, [0.0, 0.0, 0.0]),
    ("hips", "root", [0.0, 0.92, 0.0]),
    ("spine", "hips", [0.0, 1.08, 0.0]),
    ("chest", "spine", [0.0, 1.30, 0.0]),
    ("neck", "chest", [0.0, 1.52, 0.0]),
    ("head", "neck", [0.0, 1.58, 0.0]),
    ("shoulder.L", "chest", [0.10, 1.45, 0.0]),
    ("upperarm.L", "shoulder.L", [0.170, 1.44, 0.0]),
    ("forearm.L", "upperarm.L", [0.184, 1.16, 0.0]),
    ("hand.L", "forearm.L", [0.189, 0.927, 0.0]),
    ("shoulder.R", "chest", [-0.10, 1.45, 0.0]),
    ("upperarm.R", "shoulder.R", [-0.170, 1.44, 0.0]),
    ("forearm.R", "upperarm.R", [-0.184, 1.16, 0.0]),
    ("hand.R", "forearm.R", [-0.189, 0.927, 0.0]),
    ("thigh.L", "hips", [0.088, 0.92, 0.0]),
    ("shin.L", "thigh.L", [0.092, 0.49, 0.0]),
    ("foot.L", "shin.L", [0.092, 0.10, 0.0]),
    ("thigh.R", "hips", [-0.088, 0.92, 0.0]),
    ("shin.R", "thigh.R", [-0.092, 0.49, 0.0]),
    ("foot.R", "shin.R", [-0.092, 0.10, 0.0]),
]

SKINS = {
    "dark": [np.array(c, np.float32) / 255 for c in
             ((0x3A, 0x25, 0x1C), (0x4E, 0x33, 0x26), (0x63, 0x43, 0x32),
              (0x77, 0x53, 0x3E), (0x8A, 0x63, 0x4B), (0x9A, 0x72, 0x58))],
    "mid": [np.array(c, np.float32) / 255 for c in
            ((0x4D, 0x33, 0x28), (0x64, 0x45, 0x34), (0x7D, 0x58, 0x41),
             (0x93, 0x69, 0x4D), (0xA6, 0x7B, 0x5C), (0xB8, 0x8D, 0x6C))],
    "light": [np.array(c, np.float32) / 255 for c in
              ((0x6B, 0x4A, 0x3C), (0x86, 0x5C, 0x45), (0xA5, 0x75, 0x57),
               (0xB4, 0x82, 0x5A), (0xC0, 0x8A, 0x64), (0xCC, 0x99, 0x72))],
    "pale": [np.array(c, np.float32) / 255 for c in
             ((0x7A, 0x5C, 0x4E), (0x94, 0x71, 0x5C), (0xAE, 0x88, 0x6C),
              (0xC2, 0x9C, 0x7C), (0xD2, 0xAE, 0x8C), (0xE0, 0xBF, 0x9C))],
}
MATIDX = {"skin": 0, "ears": 0, "shirt": 1, "trousers": 2, "hair": 3, "shoe": 4}

def face_normals(V, F):
    tri = V[F]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    return n / np.maximum(ln, 1e-12)
