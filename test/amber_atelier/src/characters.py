"""Redesigned cast for the Villa Rosa clip: sculpted MakeHuman heads, hand-painted atlases,
white-sclera painted eyes, custom chunky low-poly hair, moustache and tailor-made outfits."""
import os
from pathlib import Path
import numpy as np
from PIL import Image
import stage
from stage import register, rot, A, tube, ball, box
from players import Actor, smooth, bell, pivot, brush
from art_face import paint_face, paint_eyes
from paintlib import *
import art_props as ap

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
ASSETS.mkdir(exist_ok=True)

# ----------------------------------------------------------------------------- textures
LOOK_M = dict(
    skin=[216, 154, 108], mid=9.0, eye_x=29.0, eye_y=815.0,
    lip=[176, 86, 72], stubble=0.95, brow=[52, 30, 20], brow2=[120, 74, 42], brow_w=1.24, dabs=150,
)
LOOK_D = dict(
    skin=[236, 186, 150], mid=10.5, eye_x=30.0, eye_y=811.0,
    lip=[196, 62, 72], stubble=0.0, brow=[92, 52, 30], brow2=[150, 92, 52], brow_w=0.80, dabs=120,
    lash=[34, 18, 18],
)


def _cached(name, fn):
    p = ASSETS / (name + '.png')
    if p.exists() and not os.environ.get('REPAINT'):
        return Image.open(p)
    im = fn()
    if isinstance(im, np.ndarray):
        im = Image.fromarray(im)
    im.save(p)
    return im


_tex_done = False


def ensure_textures():
    global _tex_done
    if _tex_done:
        return
    _tex_done = True
    T = {}
    T['Mhair'] = _cached('tx_Mhair_v2', lambda: ap.paint_hair(base=(46, 27, 18), mid=(90, 50, 28), hi=(162, 94, 46), dark=(22, 11, 9), seed=81, strands=180))
    T['Dhair'] = _cached('tx_Dhair_v3', lambda: ap.paint_hair(base=(70, 36, 24), mid=(112, 56, 32), hi=(172, 96, 52), dark=(38, 17, 12), seed=82, strands=190))
    T['Mjkt'] = _cached('tx_Mjkt', lambda: ap.paint_pinstripe(seed=21))
    T['Mvest'] = _cached('tx_Mvest', lambda: ap.paint_waistcoat(seed=22))
    T['Mshirt'] = _cached('tx_Mshirt', lambda: ap.paint_shirt(seed=23))
    T['Mtie'] = _cached('tx_Mtie', lambda: ap.paint_tie(seed=24))
    T['Dsatin'] = _cached('tx_Dsatin', lambda: ap.paint_satin(seed=25))
    for k, im in T.items():
        register(k, im)


def _register_face(role, prefix, tag, look, eye_rgb, seed):
    face = _cached('face_' + tag, lambda: paint_face(role, look, 1024, block=3, seed=seed))
    eyes = _cached('eyes_' + tag, lambda: paint_eyes(eye_rgb))
    register(prefix + '0', face)
    register(prefix + '2', eyes)
    register(prefix + '3', eyes)
    register(prefix + 'hair', Image.new('RGBA', (8, 8), (60, 36, 24, 0)))


# ----------------------------------------------------------------------------- geometry helpers
class Geo:
    """Accumulates several grids into one (q, n, uv, f) packet for Batch.add."""

    def __init__(self):
        self.q = []; self.n = []; self.uv = []; self.f = []; self.c = 0

    def add(self, q, n, uv, f=None, flip=False):
        h, w, _ = q.shape
        if f is None:
            f = stage.indices(h, w)
            if flip:
                f = f.reshape(-1, 6)[:, [0, 2, 1, 3, 5, 4]].ravel()
        self.q.append(q.reshape(-1, 3)); self.n.append(n.reshape(-1, 3)); self.uv.append(uv.reshape(-1, 2))
        self.f.append(np.asarray(f, 'i').ravel() + self.c)
        self.c += h * w

    def draw(self, b, tex, mode, col=(1, 1, 1)):
        if not self.q:
            return
        b.add(np.concatenate(self.q), np.concatenate(self.n), np.concatenate(self.uv),
              np.concatenate(self.f), col, tex, mode)


def lock(pts, r0, r1=None, n=12, na=9, taper=0.5, flat=1.0, up=(0, 1, 0), root=0.06, twist=0.0):
    """Swept tapered lock along a bezier path; texture strands run along the lock."""
    P = np.asarray(pts, np.float64)
    t = np.linspace(0, 1, n)

    def bez(tt):
        q = np.broadcast_to(P, (len(tt), len(P), 3)).copy()
        while q.shape[1] > 1:
            q = q[:, :-1] * (1 - tt)[:, None, None] + q[:, 1:] * tt[:, None, None]
        return q[:, 0]

    c = bez(t)
    T = np.gradient(c, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    upv = np.asarray(up, np.float64)
    U = np.cross(T, upv)
    U /= np.linalg.norm(U, axis=1, keepdims=True) + 1e-9
    V = np.cross(U, T)
    if twist:
        ct, st = np.cos(twist * t)[:, None], np.sin(twist * t)[:, None]
        U, V = U * ct + V * st, V * ct - U * st
    r1 = r0 if r1 is None else r1
    rb = (r0 + (r1 - r0) * t) * np.clip(np.sin(np.pi * (root + (1 - 2 * root) * t)), 0, 1) ** taper
    a = np.linspace(0, 2 * np.pi, na)
    ca, sa = np.cos(a), np.sin(a)
    q = c[:, None, :] + (ca[None, :, None] * U[:, None, :] + sa[None, :, None] * V[:, None, :] * flat) * rb[:, None, None]
    nn = ca[None, :, None] * U[:, None, :] + sa[None, :, None] * V[:, None, :] / max(flat, 1e-3)
    nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-9
    uv = np.stack(np.meshgrid(np.linspace(0, 1, na), t), axis=-1)
    return q, nn, uv


def curl_blob(center, r, seed=0, squash=(1, 1, 1), n_lat=8, n_lon=10):
    a = np.linspace(0, 2 * np.pi, n_lon)
    v = np.linspace(-np.pi / 2, np.pi / 2, n_lat)
    aa, vv = np.meshgrid(a, v)
    rr = r * (1 + 0.11 * np.cos(3 * aa + seed) * np.cos(vv) + 0.07 * np.sin(5 * vv + seed * 1.7))
    q = np.stack([np.cos(aa) * np.cos(vv) * rr * squash[0], np.sin(vv) * rr * squash[1],
                  np.sin(aa) * np.cos(vv) * rr * squash[2]], -1) + np.asarray(center, np.float64)
    n = q - center
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
    uv = np.stack([aa / (2 * np.pi), (vv + np.pi / 2) / np.pi], -1)
    return q, n, uv


def hair_cap(center, R, hem_fn, th_n=10, a_n=36, pad=0.012, wave=0.004):
    a = np.linspace(-np.pi, np.pi, a_n)
    hem = np.array([hem_fn(x) for x in a])
    v = np.linspace(0.01, 1, th_n)[:, None]
    th = v * hem[None, :]
    aa = a[None, :]
    rr = 1 + (wave / 0.1) * 0.5 * np.sin(9 * aa + 3 * v) * v
    q = np.stack([(np.sin(th) * np.sin(aa)) * R[0] * rr, np.cos(th) * R[1] * rr,
                  (np.sin(th) * np.cos(aa)) * R[2] * rr], -1) + center + pad * np.stack(
        [np.sin(th) * np.sin(aa), np.cos(th), np.sin(th) * np.cos(aa)], -1)
    n = np.stack([np.sin(th) * np.sin(aa), np.cos(th), np.sin(th) * np.cos(aa)], -1)
    uu = np.broadcast_to(np.linspace(0, 1, a_n)[None, :], (th_n, a_n))
    vv = np.broadcast_to(v * 0.98, (th_n, a_n))
    uv = np.stack([uu, vv], -1)
    return q, n, uv


# ----------------------------------------------------------------------------- sculpts
def sculpt_M(actor):
    p = actor.r.geo[0][0].copy()
    x, y, z = p.T
    ax = np.abs(x)
    midx = 0.009
    u = x - midx
    face = smooth((y - 0.675) / 0.03) * smooth((0.925 - y) / 0.03)
    u2 = u * (1 + 0.085 * bell((y - 0.742) / 0.045)) + np.sign(u) * 0.0065 * bell((y - 0.716) / 0.032) * smooth((ax - 0.02) / 0.03)
    z2 = z + 0.005 * bell((y - 0.842) / 0.016) * bell((ax - 0.026) / 0.030) * face
    z2 += 0.0045 * bell((y - 0.783) / 0.018) * bell((ax - 0.045) / 0.020) * face
    u2 += np.sign(u) * 0.003 * bell((y - 0.785) / 0.02) * bell((ax - 0.048) / 0.022) * face
    z2 -= 0.0025 * bell((y - 0.816) / 0.014) * bell((ax - 0.030) / 0.022) * face
    z2 += 0.012 * bell((y - 0.790) / 0.026) * bell(u / 0.015) * face
    z2 += 0.011 * bell((y - 0.778) / 0.014) * bell(u / 0.012) * face
    u2 += np.sign(u) * 0.004 * bell((y - 0.771) / 0.010) * bell((ax - 0.012) / 0.010) * face
    z2 += 0.0065 * bell((y - 0.716) / 0.017) * bell(u / 0.022) * face
    u2 += np.sign(u) * 0.0045 * bell((y - 0.712) / 0.020) * bell((ax - 0.022) / 0.020) * face
    ear = smooth((ax - 0.070) / 0.012) * smooth((y - 0.735) / 0.02) * smooth((0.825 - y) / 0.02)
    u2 += np.sign(u) * 0.008 * ear
    neck = smooth((0.705 - y) / 0.02) * smooth((y - 0.60) / 0.05)
    u2 = midx + (u2 - midx) * (1 + 0.16 * neck)
    z2 = z2 * (1 + 0.12 * neck)
    p2 = np.stack([midx + u2, y, z2], 1)
    _open_eyes(p2, [(0.038, 0.815), (-0.020, 0.818)], dy=0.0045, dx=0.0020, grow=1.035)
    actor.r.geo[0] = (p2, *actor.r.geo[0][1:])


def sculpt_D(actor):
    p = actor.r.geo[0][0].copy()
    x, y, z = p.T
    ax = np.abs(x)
    midx = 0.0107
    u = x - midx
    face = smooth((y - 0.675) / 0.03) * smooth((0.925 - y) / 0.03)
    # fuller cheeks & rounder face
    z2 = z + 0.0045 * bell((y - 0.782) / 0.020) * bell((ax - 0.040) / 0.024) * face
    u2 = u * (1 + 0.05 * bell((y - 0.775) / 0.035))
    # softer brow ridge
    z2 += 0.0018 * bell((y - 0.842) / 0.018) * bell((ax - 0.028) / 0.032) * face
    # eye sockets slightly deeper and larger
    z2 -= 0.0022 * bell((y - 0.812) / 0.015) * bell((ax - 0.032) / 0.024) * face
    # small pert nose
    z2 += 0.006 * bell((y - 0.788) / 0.022) * bell(u / 0.013) * face
    z2 += 0.0075 * bell((y - 0.779) / 0.012) * bell(u / 0.010) * face
    z2 += 0.002 * bell((y - 0.782) / 0.008) * bell(u / 0.008) * face
    # defined chin (slightly forward, taper jaw)
    z2 += 0.005 * bell((y - 0.716) / 0.015) * bell(u / 0.020) * face
    u2 -= np.sign(u) * 0.0035 * bell((y - 0.722) / 0.028) * smooth((ax - 0.025) / 0.03) * face
    # ears smaller
    ear = smooth((ax - 0.070) / 0.012) * smooth((y - 0.735) / 0.02) * smooth((0.825 - y) / 0.02)
    u2 -= np.sign(u) * 0.003 * ear
    # slimmer neck
    neck = smooth((0.710 - y) / 0.02) * smooth((y - 0.60) / 0.05)
    u2 = midx + (u2 - midx) * (1 - 0.06 * neck)
    p2 = np.stack([midx + u2, y, z2], 1)
    _open_eyes(p2, [(0.0422, 0.809), (-0.0207, 0.812)], dy=0.0044, dx=0.0022, grow=1.04)
    actor.r.geo[0] = (p2, *actor.r.geo[0][1:])


def _open_eyes(p2, centres, dy, dx, grow):
    for cx, cy in centres:
        dxy = np.hypot(p2[:, 0] - cx, p2[:, 1] - cy)
        near = np.exp(-(dxy / 0.022) ** 4) * smooth((p2[:, 2] - 0.095) / 0.015)
        p2[:, 1] += np.sign(p2[:, 1] - cy) * dy * near
        p2[:, 0] += np.sign(p2[:, 0] - cx) * dx * near
        p2[:, 2] -= 0.0005 * near


def _scale_eyes(actor, grow, dz=0.0008):
    for k in (2, 3):
        pp, *rest = actor.r.geo[k]
        ct = pp.mean(0)
        actor.r.geo[k] = (ct + (pp - ct) * grow + [0.0, -0.0005, dz], *rest)


# ----------------------------------------------------------------------------- hair builders
def marv_hair(orig):
    """Stock quiff cap inflated into a pompadour + a few sculpted rolls, side waves and sideburns."""
    q0, n0, uv0 = brush(orig.copy())
    p = q0.copy()
    top = smooth((p[:, :, 1] - 0.852) / 0.05)
    front = smooth((p[:, :, 2] - 0.015) / 0.06)
    p[:, :, 1] += 0.026 * top * (0.45 + 0.55 * front)
    p[:, :, 2] += 0.012 * top * front
    p[:, :, 0] += 0.006 * top * front * (1 - p[:, :, 0] / 0.05)
    p += n0 * 0.005
    G = Geo()
    G.add(p, n0, uv0)
    # front roll sweeping to one side (gives the pomp its wave)
    G.add(*lock([(-0.058, 0.912, 0.065), (-0.030, 0.958, 0.102), (0.024, 0.962, 0.106), (0.068, 0.930, 0.072)],
                r0=0.024, r1=0.022, n=13, na=10, flat=0.85))
    # temple / side waves hugging the skull
    for s in (-1, 1):
        G.add(*lock([(s * 0.070, 0.888, 0.042), (s * 0.089, 0.860, 0.014), (s * 0.088, 0.824, -0.010),
                     (s * 0.076, 0.802, -0.030)], r0=0.019, r1=0.012, n=11, na=8, flat=0.55))
        G.add(*lock([(s * 0.066, 0.850, 0.070), (s * 0.080, 0.840, 0.062), (s * 0.085, 0.818, 0.046),
                     (s * 0.078, 0.792, 0.036)], r0=0.013, r1=0.008, n=9, na=7, flat=0.5))
        # sideburn
        G.add(*lock([(s * 0.074, 0.834, 0.040), (s * 0.078, 0.800, 0.046), (s * 0.074, 0.766, 0.050)],
                    r0=0.012, r1=0.007, n=8, na=7, flat=0.45))
    # back nape locks
    for s in (-1, 0, 1):
        G.add(*lock([(s * 0.030, 0.800, -0.078), (s * 0.036, 0.770, -0.070), (s * 0.038, 0.742, -0.058)],
                    r0=0.024, r1=0.014, n=8, na=8, flat=0.55))
    q = np.concatenate(G.q); n = np.concatenate(G.n); uv = np.concatenate(G.uv); f = np.concatenate(G.f)
    return q, n, uv, f


def marv_moustache():
    G = Geo()
    G.add(*lock([(0.005, 0.7625, 0.169), (0.017, 0.755, 0.173), (0.031, 0.752, 0.166), (0.043, 0.761, 0.155),
                 (0.050, 0.775, 0.146)], r0=0.0085, r1=0.0042, n=12, na=8, flat=0.85, up=(0, 0, 1), root=0.12))
    G.add(*lock([(0.004, 0.7625, 0.169), (-0.008, 0.755, 0.173), (-0.022, 0.752, 0.166), (-0.034, 0.761, 0.155),
                 (-0.041, 0.775, 0.146)], r0=0.0085, r1=0.0042, n=12, na=8, flat=0.85, up=(0, 0, 1), root=0.12))
    return np.concatenate(G.q), np.concatenate(G.n), np.concatenate(G.uv), np.concatenate(G.f)


def destiny_hair():
    """Big voluminous curly bob framing the face: cap + layered rings of fat curls + fringe wave."""
    G = Geo()
    C = np.array([0.010, 0.846, 0.008])

    def hem(a):
        u = abs(a)
        return float(np.interp(u, [0.0, 0.55, 0.95, 1.35, 1.75, 2.35, np.pi],
                               [1.26, 1.30, 1.40, 1.62, 1.86, 2.02, 2.08]))

    G.add(*hair_cap(C, (0.100, 0.106, 0.100), hem, th_n=10, a_n=38, pad=0.012, wave=0.004))
    rng = np.random.default_rng(7)
    # lower ring: fat curls framing the face and filling the sides down to jaw level
    for i in range(15):
        a = -np.pi + (i + 0.5) * 2 * np.pi / 15
        b = abs(a)
        th = np.interp(b, [0, 0.55, 0.95, 1.35, 1.75, 2.3, np.pi], [1.05, 1.15, 1.32, 1.62, 1.88, 2.04, 2.08]) + rng.uniform(-0.04, 0.04)
        rr = 0.041 + rng.uniform(-0.004, 0.005)
        cx = C[0] + (0.100 + 0.018) * np.sin(th) * np.sin(a)
        cy = C[1] + (0.106 + 0.014) * np.cos(th)
        cz = C[2] + (0.100 + 0.018) * np.sin(th) * np.cos(a)
        G.add(*curl_blob([cx, cy, cz], rr, seed=i * 1.7, squash=(1.0, 0.94, 1.0)))
    # mid ring
    for i in range(12):
        a = -np.pi + (i + 0.3) * 2 * np.pi / 12
        th = 0.92 + rng.uniform(-0.05, 0.05)
        rr = 0.040 + rng.uniform(-0.004, 0.005)
        cx = C[0] + 0.126 * np.sin(th) * np.sin(a)
        cy = C[1] + 0.128 * np.cos(th)
        cz = C[2] + 0.124 * np.sin(th) * np.cos(a)
        G.add(*curl_blob([cx, cy, cz], rr, seed=30 + i * 2.1, squash=(1.0, 0.94, 1.0)))
    # crown ring + top curl
    for i in range(8):
        a = i * 2 * np.pi / 8 + 0.35
        th = 0.56 + rng.uniform(-0.04, 0.04)
        rr = 0.039 + rng.uniform(-0.003, 0.004)
        cx = C[0] + 0.118 * np.sin(th) * np.sin(a)
        cy = C[1] + 0.132 * np.cos(th) - 0.004
        cz = C[2] + 0.118 * np.sin(th) * np.cos(a)
        G.add(*curl_blob([cx, cy, cz], rr, seed=50 + i * 1.3, squash=(1.0, 0.92, 1.0)))
    G.add(*curl_blob([C[0], C[1] + 0.138, C[2] - 0.004], 0.044, seed=71, squash=(1.05, 0.88, 1.0)))
    # face-framing side curls hanging to the jaw
    for s in (-1, 1):
        G.add(*lock([(s * 0.086, 0.880, 0.036), (s * 0.116, 0.848, 0.028), (s * 0.120, 0.802, 0.020),
                     (s * 0.104, 0.768, 0.030), (s * 0.090, 0.752, 0.048)], r0=0.030, r1=0.022, n=13, na=10, flat=0.9))
        G.add(*lock([(s * 0.078, 0.862, 0.066), (s * 0.106, 0.830, 0.056), (s * 0.108, 0.790, 0.048),
                     (s * 0.094, 0.760, 0.052)], r0=0.024, r1=0.016, n=11, na=9, flat=0.85))
    # side-swept fringe rolls across the forehead
    G.add(*lock([(0.092, 0.868, 0.056), (0.078, 0.896, 0.098), (0.020, 0.902, 0.118), (-0.045, 0.888, 0.106),
                 (-0.086, 0.862, 0.062)], r0=0.030, r1=0.026, n=13, na=10, flat=0.85))
    G.add(*lock([(0.078, 0.860, 0.090), (0.046, 0.872, 0.122), (-0.005, 0.866, 0.126), (-0.050, 0.848, 0.104),
                 (-0.076, 0.832, 0.074)], r0=0.024, r1=0.018, n=11, na=9, flat=0.82))
    return np.concatenate(G.q), np.concatenate(G.n), np.concatenate(G.uv), np.concatenate(G.f)


# ----------------------------------------------------------------------------- actor factory
_ACTORS = {}


def get_actor(role):
    if role in _ACTORS:
        return _ACTORS[role]
    ensure_textures()
    if role == 'M':
        actor = Actor('M')
        _register_face('M', 'm', 'M3', LOOK_M, (124, 80, 40), seed=5)
        actor.role = 'm'
        sculpt_M(actor)
        actor.lip = A([0.70, 0.30, 0.25])
        _scale_eyes(actor, 1.035)
        hq, hn, huv, hf = marv_hair(actor.orig)
        actor.hair_extra = dict(tex='Mhair', q=hq, n=hn, uv=huv, f=hf, moust=marv_moustache())
    else:
        actor = Actor('D')
        _register_face('D', 'd', 'D3', LOOK_D, (96, 132, 78), seed=7)
        actor.role = 'd'
        sculpt_D(actor)
        actor.lip = A([0.80, 0.30, 0.34])
        _scale_eyes(actor, 1.045)
        hq, hn, huv, hf = destiny_hair()
        actor.hair_extra = dict(tex='Dhair', q=hq, n=hn, uv=huv, f=hf)
    # silence the stock hair cap: degenerate zero-area grid (keeps Actor.head's hair warp code happy)
    from players import fringe_angles
    actor.hair = (np.zeros((4, len(fringe_angles), 3)) + A([0.0, 0.75, 0.0]), np.zeros((4, len(fringe_angles), 3)),
                  np.zeros((4, len(fringe_angles), 2)))
    _ACTORS[role] = actor
    return actor


def draw_head(b, actor, H, R, jaw=0.0, smile=0.0, blink=0.0, brow=0.0, gaze=(0, 0), sway=0.0,
              hiss=0.0, rounding=0.0, wide=0.0):
    actor.head(b, H, R, jaw, smile, blink, brow, gaze, hiss, sway, rounding, wide)

    def world(p):
        return (p - pivot) @ R.T + H

    ex = actor.hair_extra
    if 'moust' in ex:
        q, n, uv, f = ex['moust']
        q = q.copy()
        q[:, 1] += 0.0035 * smile + 0.002 * max(0.0, jaw)
        b.add(world(q), n @ R.T, uv, f, (1, 1, 1), ex['tex'], 3)
    b.add(world(ex['q']), ex['n'] @ R.T, ex['uv'], ex['f'], (1, 1, 1), ex['tex'], 3)
    if actor.w == 'D':
        for s in (-1, 1):
            ex0 = 0.0107 + s * 0.088
            pts = np.array([[ex0, 0.748, 0.034], [ex0 + s * 0.006, 0.724, 0.040], [ex0 + s * 0.001, 0.700, 0.038],
                            [ex0 - s * 0.006, 0.722, 0.030], [ex0 - s * 0.001, 0.748, 0.026], [ex0, 0.756, 0.030]])
            tube(b, world(pts), 0.0038, [1.0, 0.76, 0.30], m=7, res=6)
            ball(b, world(np.array([ex0 + s * 0.001, 0.694, 0.038])), 0.0085, [1.0, 0.92, 0.84], m=7, res=7)


# ----------------------------------------------------------------------------- outfits
def _ellipse_ring(tr, y, rx, rz, z, a):
    return tr(np.stack([rx * np.sin(a), a * 0 + y, rz * np.cos(a) + z], 1))


def _uv_grid(h, w, ru=1.0, rv=1.0, u0=0.0, v0=0.0):
    u, v = np.meshgrid(np.linspace(0, 1, w) * ru + u0, np.linspace(0, 1, h) * rv + v0)
    return np.stack([u, v], -1)


def _tube_uv(b, pts, radii, col, tex, mode, res=12, axis=None, ru=1.0, rv=1.0):
    p = A(pts)
    l = len(p)
    T = np.gradient(p, axis=0)
    T = T / (np.linalg.norm(T, axis=1, keepdims=True) + 1e-9)
    if axis is None:
        axis = np.eye(3)[np.argmin(np.abs(T).max(0))]
    x = np.cross(T, axis)
    x /= np.linalg.norm(x, axis=1, keepdims=True) + 1e-9
    y = np.cross(T, x)
    a = np.linspace(0, 2 * np.pi, res + 1)
    dr = x[:, None] * np.cos(a)[None, :, None] + y[:, None] * np.sin(a)[None, :, None]
    q = p[:, None] + dr * A(radii).reshape(-1, 1, 1)
    uv = _uv_grid(l, res + 1, ru, rv)
    # texture v along length, u around: swap so image rows run along the tube
    uv = np.stack([uv[..., 1], uv[..., 0]], -1)
    b.grid(q, col, tex, mode, n=dr, uv=uv)


def draw_marv_body(b, actor, H, R, pose=None, arms=True):
    """Teal pinstripe jacket, mustard brocade waistcoat, ivory shirt, 'NO PLANS TODAY' tie."""
    clr = actor.skin * [1.06, 1.0, 0.92]

    def tr(p):
        return A(p) @ R.T + H

    a = np.linspace(-np.pi, np.pi, 33)
    # neck
    neck = [(-0.010, 0.050, 0.056, -0.030), (-0.062, 0.060, 0.062, -0.028), (-0.100, 0.080, 0.078, -0.024)]
    q = tr([np.stack([rx * np.sin(a), a * 0 + y, rz * np.cos(a) + z], 1) for y, rx, rz, z in neck])
    b.grid(q, A(clr) * 0.82, 'hide', 1, flip=True, uv=_uv_grid(3, 33))

    rows = [
        (-0.092, 0.090, 0.078, -0.024),
        (-0.112, 0.150, 0.100, -0.024),
        (-0.138, 0.222, 0.122, -0.024),
        (-0.180, 0.252, 0.150, -0.026),
        (-0.255, 0.250, 0.172, -0.024),
        (-0.335, 0.236, 0.180, -0.020),
        (-0.420, 0.222, 0.166, -0.018),
        (-0.520, 0.214, 0.160, -0.018),
        (-0.640, 0.220, 0.168, -0.018),
    ]
    # jacket body
    q = tr([np.stack([rx * np.sin(a), a * 0 + y, rz * np.cos(a) + z], 1) for y, rx, rz, z in rows])
    b.grid(q, (1, 1, 1), 'Mjkt', 0, uv=_uv_grid(len(rows), 33, 1.0, 1.35))
    # collar band at the neck
    crows = [(-0.076, 0.064, 0.064, -0.027), (-0.086, 0.080, 0.076, -0.026), (-0.110, 0.094, 0.086, -0.024)]
    q = tr([np.stack([rx * np.sin(a), a * 0 + y, rz * np.cos(a) + z], 1) for y, rx, rz, z in crows])
    b.grid(q, (1.12, 1.05, 0.92), 'Mshirt', 0, uv=_uv_grid(3, 33, 1.0, 0.35))
    yy = [r[0] for r in rows]

    def chest(y):
        return (np.interp(y, yy, [r[1] for r in rows]), np.interp(y, yy, [r[2] for r in rows]),
                np.interp(y, yy, [r[3] for r in rows]))

    def vhw(y):
        return float(np.interp(y, [-0.085, -0.15, -0.24, -0.36, -0.53], [0.44, 0.50, 0.40, 0.27, 0.30]))

    # waistcoat panel filling the V opening
    ys = np.linspace(-0.105, -0.53, 14)
    wq = []
    for y in ys:
        rx, rz, zc = chest(y)
        h = vhw(y)
        ang = np.linspace(-h, h, 17)
        wq.append(np.stack([(rx + 0.005) * np.sin(ang), ang * 0 + y, (rz + 0.006) * np.cos(ang) + zc + 0.003], 1))
    q = tr(np.stack(wq))
    b.grid(q, (1, 1, 1), 'Mvest', 0, uv=_uv_grid(len(ys), 17, 1.0, 1.0))
    # shirt dicky above the waistcoat
    ys2 = np.linspace(-0.076, -0.132, 5)
    sq = []
    for y in ys2:
        rx, rz, zc = chest(y)
        h = min(0.42, vhw(y) * 0.88)
        ang = np.linspace(-h, h, 13)
        sq.append(np.stack([(rx + 0.008) * np.sin(ang), ang * 0 + y, (rz + 0.009) * np.cos(ang) + zc + 0.004], 1))
    q = tr(np.stack(sq))
    b.grid(q, (1.14, 1.06, 0.92), 'Mshirt', 0, uv=_uv_grid(len(ys2), 13, 1.0, 0.7))
    # tie: follows chest curvature
    tie_rows = [(-0.098, 0.026), (-0.135, 0.036), (-0.185, 0.044), (-0.240, 0.050), (-0.300, 0.054)]
    tt = []
    for i, (y, wd) in enumerate(tie_rows):
        rx, rz, zc = chest(y)
        xoff = [-1, -0.6, 0, 0.6, 1]
        xs = np.array(xoff) * wd
        zs = zc + (rz + 0.022) * np.sqrt(np.clip(1 - (xs / (rx + 0.01)) ** 2, 0.05, 1))
        tt.append(np.stack([xs, xs * 0 + y, zs], 1))
    q = tr(np.stack(tt))
    b.grid(q, (1, 1, 1), 'Mtie', 0, uv=_uv_grid(len(tt), 5, 1.0, 1.0))
    # knot
    kz = chest(-0.092)[2] + chest(-0.092)[1] + 0.016
    b.grid(tr(np.stack([np.stack([[-0.026, -0.078, kz - 0.012], [0.026, -0.078, kz - 0.012]]),
                        np.stack([[-0.020, -0.112, kz + 0.008], [0.020, -0.112, kz + 0.008]])])),
           (1, 1, 1), 'Mtie', 0, uv=np.array([[[0.1, 0.0], [0.9, 0.0]], [[0.25, 0.22], [0.75, 0.22]]]))
    # lapels: folded jacket edges flanking the V
    for s in (-1, 1):
        lp = []
        for y in np.linspace(-0.086, -0.385, 10):
            rx, rz, zc = chest(y)
            h = vhw(y)
            a_in = s * h * 0.86
            a_out = s * (h + 0.30 - 0.10 * smooth((-0.15 - y) / 0.15) + 0.07 * np.exp(-((y + 0.19) / 0.055) ** 2))

            def P(aa, off):
                return np.array([(rx + off) * np.sin(aa), y, (rz + off) * np.cos(aa) + zc + 0.006])

            lp.append([P(a_in, 0.016), P((a_in + a_out) * 0.5, 0.023), P(a_out, 0.017)])
        q = tr(np.stack(lp))
        b.grid(q, (0.93, 0.95, 0.94), 'Mjkt', 0, uv=_uv_grid(10, 3, 0.4, 1.1))
    # waistcoat buttons + gold chain
    for y in (-0.215, -0.285, -0.355):
        rx = np.interp(y, [r[0] for r in rows], [r[1] for r in rows])
        rz = np.interp(y, [r[0] for r in rows], [r[2] for r in rows])
        zc = np.interp(y, [r[0] for r in rows], [r[3] for r in rows])
        ball(b, tr([0.0, y, zc + rz + 0.014]), 0.0115, [1, 0.74, 0.28], m=7, res=8)
    # pocket square
    b.grid(tr(np.stack([np.stack([[0.120, -0.205, 0.150], [0.178, -0.202, 0.140]]),
                        np.stack([[0.128, -0.168, 0.160], [0.170, -0.166, 0.150]])])),
           (0.98, 0.90, 0.62), 'Mshirt', 0, uv=_uv_grid(2, 2, 0.4, 0.4))
    # gold watch chain swag across waistcoat
    tt = np.linspace(0, 1, 9)
    chain = tr(np.stack([0.012 + 0.11 * tt, -0.26 + 0.035 * np.sin(tt * np.pi),
                         0.150 + 0.02 * np.sin(tt * np.pi)], 1))
    tube(b, chain, 0.0042, [1, 0.76, 0.30], m=7, res=6)

    if arms and pose:
        # arms: jacket sleeves + hands
        for s, key in ((-1, 'L'), (1, 'R')):
            sh, el, wr, hrot, style = pose[key]
            S = tr(sh); E = tr(el); W = tr(wr)
            Rh = R @ hrot
            V = E - S; Lw = W - E
            pts = [S - V * 0.04, S + 0.16 * V, S + 0.46 * V, S + 0.82 * V, E, E + 0.14 * Lw, E + 0.34 * Lw, W - 0.12 * Lw, W - 0.02 * Lw, W + 0.012 * Lw]
            rad = [0.072, 0.078, 0.074, 0.062, 0.068, 0.058, 0.060, 0.046, 0.043, 0.036]
            _tube_uv(b, pts, rad, (1, 1, 1), 'Mjkt', 0, res=14, ru=1.6, rv=1.1)
            # cuff shirt + hand
            _tube_uv(b, [W - 0.045 * Lw, W + 0.006 * Lw], [0.043, 0.041], (1.1, 1.06, 0.96), 'Mshirt', 0, res=14, ru=1.0, rv=0.2)
            hand2(b, W, Rh, A(clr) * 1.04, style, side=s, scale=1.08)


def draw_destiny_body(b, actor, H, R, pose=None, arms=True):
    """Teal satin strapless gown with gold trim, bare shoulders/arms, gold jewellery."""
    clr = actor.skin * [1.04, 0.94, 0.88]

    def tr(p):
        return A(p) @ R.T + H

    a = np.linspace(-np.pi, np.pi, 33)
    # neck & upper chest skin
    rows_skin = [
        (-0.012, 0.044, 0.048, -0.030),
        (-0.062, 0.050, 0.054, -0.028),
        (-0.100, 0.070, 0.068, -0.024),
        (-0.132, 0.140, 0.090, -0.022),
        (-0.162, 0.188, 0.112, -0.024),
    ]
    q = tr([np.stack([rx * np.sin(a), a * 0 + y, rz * np.cos(a) + z], 1) for y, rx, rz, z in rows_skin])
    b.grid(q, A(clr) * 0.86, 'hide', 1, flip=True, uv=_uv_grid(len(rows_skin), 33))
    # satin bodice
    rows = [
        (-0.160, 0.180, 0.122, -0.024),
        (-0.190, 0.196, 0.134, -0.024),
        (-0.235, 0.190, 0.140, -0.022),
        (-0.300, 0.176, 0.126, -0.020),
        (-0.365, 0.176, 0.128, -0.018),
        (-0.440, 0.200, 0.146, -0.018),
        (-0.540, 0.236, 0.170, -0.018),
        (-0.660, 0.270, 0.196, -0.018),
    ]
    # sweetheart neckline: dip the top row at centre-front
    top = np.stack([rows[0][1] * np.sin(a), rows[0][0] + 0.0 * a, rows[0][2] * np.cos(a) + rows[0][3]], 1)
    dip = 0.030 * np.exp(-(np.abs(a) / 0.9) ** 2) * (np.sign(-np.cos(a)) * 0.5 + 0.5)
    top[:, 1] += dip
    rest = [np.stack([rx * np.sin(a), a * 0 + y, rz * np.cos(a) + z], 1) for y, rx, rz, z in rows[1:]]
    q = tr(np.concatenate([top[None], np.stack(rest)], 0))
    b.grid(q, (1, 1, 1), 'Dsatin', 0, uv=_uv_grid(len(rows), 33, 1.0, 1.35))
    # gold trim along the neckline: thin band grid
    edges = np.stack([top, top + np.array([0.0, 0.014, 0.0])], 0)
    q = tr(edges)
    b.grid(q, [1.0, 0.76, 0.30], '', 7, uv=_uv_grid(2, 33), n=np.broadcast_to((R @ np.array([0, 0, 1.0])), (2, 33, 3)))
    # gather at front with a gold brooch
    ball(b, tr([0.0, -0.212, 0.130]), [0.016, 0.020, 0.010], [1.0, 0.76, 0.30], m=7, res=9, R=R)
    ball(b, tr([0.0, -0.212, 0.137]), [0.008, 0.010, 0.006], [0.55, 0.86, 0.82], m=7, res=8, R=R)
    # necklace: gold chain resting on collar bones + pearl pendant
    tt = np.linspace(-0.95, 0.95, 15)
    ch = tr(np.stack([0.075 * np.sin(tt), -0.108 - 0.030 * np.cos(tt * 1.15) + 0.030,
                      0.082 * np.cos(tt) - 0.006], 1))
    tube(b, ch, 0.0042, [1.0, 0.76, 0.30], m=7, res=6)
    ball(b, tr([0.0, -0.152, 0.094]), 0.011, [1.0, 0.93, 0.84], m=7, res=8, R=R)
    # earrings are drawn in head space (see draw_destiny_earrings)

    if arms and pose:
        for s, key in ((-1, 'L'), (1, 'R')):
            sh, el, wr, hrot, style = pose[key]
            S = tr(sh); E = tr(el); W = tr(wr)
            Rh = R @ hrot
            V = E - S; Lw = W - E
            pts = [S - V * 0.04, S + 0.14 * V, S + 0.46 * V, S + 0.82 * V, E, E + 0.25 * Lw, E + 0.62 * Lw, W - 0.10 * Lw, W]
            rad = [0.052, 0.060, 0.056, 0.046, 0.045, 0.042, 0.034, 0.028, 0.026]
            _skin_tube(b, pts, rad, A(clr) * [0.98, 1.0, 1.0], res=12)
            hand2(b, W, Rh, A(clr) * [0.98, 1.0, 1.0], style, side=s, scale=0.86)


def _skin_tube(b, pts, rad, clr, res=12, axis=None):
    """Skin tube with hide texture + mode 1 (matches painted face lighting)."""
    p = A(pts)
    l = len(p)
    T = np.gradient(p, axis=0)
    T = T / (np.linalg.norm(T, axis=1, keepdims=True) + 1e-9)
    if axis is None:
        axis = np.eye(3)[np.argmin(np.abs(T).max(0))]
    x = np.cross(T, axis)
    x = x - T * (x * T).sum(1, keepdims=True)
    x /= np.linalg.norm(x, axis=1, keepdims=True) + 1e-9
    y = np.cross(T, x)
    a = np.linspace(0, 2 * np.pi, res + 1)
    dr = x[:, None] * np.cos(a)[None, :, None] + y[:, None] * np.sin(a)[None, :, None]
    q = p[:, None] + dr * A(rad).reshape(-1, 1, 1)
    b.grid(q, clr, 'hide', 1, n=dr)


def hand2(b, W, R, color, style="loose", side=1, scale=1.0):
    """Chunky cartoon hand (glove-like palm, thick segmented fingers, thumb), mode-1 skin."""
    def tr(p):
        return (A(p) * scale) @ R.T + W

    ball(b, W, A([0.029, 0.034, 0.026]) * scale, color, "hide", 1, res=7, R=R)
    ball(b, tr([0, 0.04, 0]), A([0.040, 0.052, 0.023]) * scale, color, "hide", 1, res=9, R=R)
    for i in range(4):
        x = (i - 1.5) * 0.017 * side
        l = [0.073, 0.078, 0.072, 0.059][i]
        curl = {"grip": 1.45, "loose": 0.55, "touch": 0.27, "wave": 0.13, "pinch": 0.42 if i == 0 else 1.56}[style]
        pts = [tr([x, 0.058, 0])]
        for j in range(3):
            ang = curl * (0.25 + j * 0.92)
            pts.append(pts[-1] + R @ (A([x * (0.24 if style == "wave" else 0.11),
                                         l * [0.46, 0.31, 0.23][j] * np.cos(ang),
                                         l * [0.46, 0.31, 0.23][j] * np.sin(ang)]) * scale))
        if style == "pinch":
            pts = [pt + R @ (np.array([0, 0.006, 0]) * scale) for pt in pts]
        _skin_tube(b, pts, A([0.011, 0.010, 0.0087, 0.0065]) * scale, color, res=7, axis=R[:, 0])
        ball(b, pts[-1], 0.0071 * scale, A(color) * 1.02, "hide", 1, res=6)
    tp = [tr([0.026 * side, 0.022, -0.004]), tr([0.050 * side, 0.044, 0.002]), tr([0.060 * side, 0.068, 0.010])]
    _skin_tube(b, tp, A([0.0155, 0.0125, 0.0085]) * scale, color, res=7)
    ball(b, tp[-1], 0.008 * scale, A(color) * 1.02, "hide", 1, res=6)
