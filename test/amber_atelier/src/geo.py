"""Mesh helpers on top of the Part 12 stage.Batch (same renderer, richer asset authoring)."""
import numpy as np
from math import pi, sin, cos
from stage import Batch, A, rot, unit

Y = A([0.0, 1.0, 0.0])
X = A([1.0, 0.0, 0.0])
Z = A([0.0, 0.0, 1.0])


def grid(b, q, c, t, m=0, n=None, uv=None, flip=False):
    q = A(q, dtype=float)
    h, w, _ = q.shape
    if n is None:
        a = np.gradient(q, axis=1)
        bb = np.gradient(q, axis=0)
        n = unit(np.cross(bb, a))
        n = -n if flip else n
    if uv is None:
        u = np.linspace(0, 1, w)[None, :].repeat(h, 0)
        v = np.linspace(1, 0, h)[:, None].repeat(w, 1)   # image top (v=0) at top row
        uv = np.stack([u, v], -1)
    c = A(c, dtype=float)
    if c.ndim == 2 and c.shape[0] == h and c.shape[1] == 3:
        c = np.repeat(c[:, None, :], w, axis=1)
    b.grid(q, c, t, m, n=A(n, dtype=float), uv=A(uv, dtype=float))


def card(b, center, w, h, c, t, m=27, right=None, up=None, uv_rect=(0, 0, 1, 1)):
    """Single quad with UV 0..1 (image top at top). Faces the camera at +Z by default."""
    center = A(center, float)
    right = A(right, float) if right is not None else X
    up = A(up, float) if up is not None else Y
    q = np.array([[center - right * w / 2 - up * h / 2, center + right * w / 2 - up * h / 2],
                  [center - right * w / 2 + up * h / 2, center + right * w / 2 + up * h / 2]])
    n = unit(np.cross(up, right))
    if n[2] < 0:
        n = -n
    nn = np.broadcast_to(n, q.shape)
    u0, v0, u1, v1 = uv_rect
    uv = np.array([[[u0, v1], [u1, v1]], [[u0, v0], [u1, v0]]])
    b.grid(q, c, t, m, n=nn, uv=uv)


def lathe(b, origin, rows, c, t, m=0, sides=16, R=None, cap_top=False, cap_bottom=False,
          uv_rect=(0, 0, 1, 1), colors_fn=None, phase=0.0, uv_repeat=(1, 1)):
    """Surface of revolution around local Y. rows = [(y, rx, rz), ...] first row = bottom."""
    rows = np.asarray(rows, float)
    n = len(rows)
    a = np.linspace(0, 2 * pi, sides + 1) + phase
    y = rows[:, 0]
    rx = rows[:, 1]; rz = rows[:, 2]
    q = np.stack([rx[:, None] * np.sin(a)[None, :], y[:, None] + 0 * a[None, :], rz[:, None] * np.cos(a)[None, :]], -1)
    dy = np.gradient(y); drx = np.gradient(rx); drz = np.gradient(rz)
    nx = dy[:, None] * np.sin(a)[None, :]
    nz = dy[:, None] * np.cos(a)[None, :]
    ny = -(drx[:, None] * np.sin(a)[None, :] ** 2 + drz[:, None] * np.cos(a)[None, :] ** 2)
    nn = unit(np.stack([nx, ny, nz], -1))
    if R is not None:
        q = q @ R.T; nn = nn @ R.T
    q = q + A(origin, float)
    uu = np.tile((np.linspace(0, uv_repeat[0], sides + 1) * (uv_rect[2] - uv_rect[0]) + uv_rect[0])[None, :], (n, 1))
    vv = np.repeat(np.linspace(uv_repeat[1], 0, n)[:, None] * (uv_rect[3] - uv_rect[1]) + uv_rect[1], sides + 1, axis=1)
    uv = np.stack([uu, vv], -1)
    cc = colors_fn(q, nn, uu, vv) if colors_fn is not None else A(c, float)
    b.grid(q, cc, t, m, n=nn, uv=uv)
    for on, idx, sgn in ((cap_top, -1, 1), (cap_bottom, 0, -1)):
        if not on:
            continue
        yy = y[idx]
        rr = np.linspace(0.0001, 1.0, 4)[:, None]
        ang = np.linspace(0, 2 * pi, sides + 1)[None, :]
        qc = np.stack([rr * rx[idx] * np.sin(ang), np.full_like(rr * ang, yy), rr * rz[idx] * np.cos(ang)], -1)
        nc = np.zeros_like(qc); nc[..., 1] = sgn
        if R is not None:
            qc = qc @ R.T; nc = nc @ R.T
        qc = qc + A(origin, float)
        uvc = np.stack([0.5 + 0.5 * rr * np.sin(ang), 0.5 + 0.5 * rr * np.cos(ang)], -1) * np.ones((1, 1, 2))
        cc2 = colors_fn(qc, nc, uvc[..., 0], uvc[..., 1]) if colors_fn is not None else A(c, float)
        b.grid(qc, cc2, t, m, n=nc, uv=uvc)
    return q


def tube(b, pts, radii, c, t, m=0, sides=8, axis=None, uv_scale=(1, 1), colors=None, caps=True):
    pts = A(pts, float)
    L = len(pts)
    radii = A(radii, float)
    if radii.ndim == 0:
        radii = np.full(L, float(radii))
    elif len(radii) == 1:
        radii = np.full(L, float(radii[0]))
    tng = unit(np.gradient(pts, axis=0))
    if axis is None:
        axis = Y if abs(tng[0] @ Y) < 0.9 else X
    refv = unit(A(axis, float))
    a = np.linspace(0, 2 * pi, sides + 1)
    q = np.zeros((L, sides + 1, 3)); nn = np.zeros_like(q)
    for i in range(L):
        x = np.cross(tng[i], refv)
        if np.linalg.norm(x) < 1e-6:
            x = np.cross(tng[i], X)
        x = unit(x); yv = np.cross(tng[i], x)
        refv = yv
        radial = np.cos(a)[:, None] * x + np.sin(a)[:, None] * yv
        q[i] = pts[i] + radii[i] * radial
        nn[i] = radial
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.r_[0, np.cumsum(seg)]
    v = cum / max(1e-6, cum[-1]) * uv_scale[1]
    u = np.linspace(0, 1, sides + 1) * uv_scale[0]
    uu, vv = np.meshgrid(u, v)
    uv = np.stack([uu, vv], -1)
    cc = colors if colors is not None else A(c, float)
    b.grid(q, cc, t, m, n=nn, uv=uv)
    if caps:
        for idx, sgn in ((0, -1), (-1, 1)):
            if radii[idx] < 1e-4:
                continue
            x = np.cross(tng[idx], Y if abs(tng[idx] @ Y) < 0.9 else X)
            x = unit(x); yv = np.cross(tng[idx], x)
            rr = np.linspace(0.0001, 1.0, 3)[:, None]
            aa = a[None, :]
            qc = pts[idx] + (rr * radii[idx]) * (np.cos(aa)[..., None] * x + np.sin(aa)[..., None] * yv) + tng[idx] * sgn * radii[idx] * 0.10
            nc = np.broadcast_to(tng[idx] * sgn, qc.shape).copy()
            uvc = np.stack([0.5 + 0.5 * rr * np.cos(aa), 0.5 + 0.5 * rr * np.sin(aa)], -1) * np.ones((1, 1, 2))
            cc2 = cc if np.ndim(cc) == 1 else cc[idx]
            b.grid(qc, cc2, t, m, n=nc, uv=uvc)
    return q


def box(b, center, size, c, t, m=0, R=None, scale=1.0, faces="xXyYzZ", uv_shift=(0, 0)):
    """Box with upright UVs (image top = +Y on side faces, +Z on top)."""
    center = A(center, float); s = A(size, float) * 0.5
    R = np.eye(3) if R is None else A(R, float)

    def emit(q, n, uv):
        qw = q @ R.T + center
        nw = n @ R.T
        b.grid(qw, c, t, m, n=np.broadcast_to(nw, qw.shape), uv=uv + uv_shift)

    sx, sy, sz = s
    S = scale
    if 'z' in faces:  # +Z front
        emit(A([[-sx, -sy, sz], [sx, -sy, sz], [sx, sy, sz], [-sx, sy, sz]]), Z,
             A([[[0, 2 * sy * S], [2 * sx * S, 2 * sy * S]], [[0, 0], [2 * sx * S, 0]]]))
    if 'Z' in faces:  # -Z back
        emit(A([[sx, -sy, -sz], [-sx, -sy, -sz], [-sx, sy, -sz], [sx, sy, -sz]]), -Z,
             A([[[0, 2 * sy * S], [2 * sx * S, 2 * sy * S]], [[0, 0], [2 * sx * S, 0]]]))
    if 'x' in faces:  # +X right
        emit(A([[sx, -sy, sz], [sx, -sy, -sz], [sx, sy, -sz], [sx, sy, sz]]), X,
             A([[[0, 2 * sy * S], [2 * sz * S, 2 * sy * S]], [[0, 0], [2 * sz * S, 0]]]))
    if 'X' in faces:  # -X left
        emit(A([[-sx, -sy, -sz], [-sx, -sy, sz], [-sx, sy, sz], [-sx, sy, -sz]]), -X,
             A([[[0, 2 * sy * S], [2 * sz * S, 2 * sy * S]], [[0, 0], [2 * sz * S, 0]]]))
    if 'y' in faces:  # +Y top
        emit(A([[-sx, sy, sz], [sx, sy, sz], [sx, sy, -sz], [-sx, sy, -sz]]), Y,
             A([[[0, 2 * sz * S], [2 * sx * S, 2 * sz * S]], [[0, 0], [2 * sx * S, 0]]]))
    if 'Y' in faces:  # -Y bottom
        emit(A([[-sx, -sy, -sz], [sx, -sy, -sz], [sx, -sy, sz], [-sx, -sy, sz]]), -Y,
             A([[[0, 2 * sz * S], [2 * sx * S, 2 * sz * S]], [[0, 0], [2 * sx * S, 0]]]))


def quad(b, corners, c, t, m=0, uv=((0, 1), (1, 1), (1, 0), (0, 0)), n=None):
    """corners: 4 points in order bottom-left, bottom-right, top-right, top-left."""
    q = A(corners, float).reshape(2, 2, 3)
    if n is None:
        n = unit(np.cross(A(corners[2]) - A(corners[0]), A(corners[1]) - A(corners[0])))
        if n[2] < 0 and abs(n[2]) > 0.5:
            n = -n
    uva = A(uv).reshape(2, 2, 2)
    b.grid(q, c, t, m, n=np.broadcast_to(A(n), q.shape), uv=uva)


def disc(b, P, r, c, t, m=0, axis=Y, sides=20, uv_rect=(0, 0, 1, 1), rx=None, rz=None, ring=3):
    """Flat disc facing `axis`, uv planar; optional ring radii."""
    P = A(P, float); axis = unit(A(axis, float))
    rx = r if rx is None else rx; rz = r if rz is None else rz
    if abs(axis @ Y) > 0.99:
        ax, az = X, Z
    else:
        ax = unit(np.cross(Y, axis)); az = np.cross(axis, ax)
    rr = np.linspace(0, 1, max(2, ring))[:, None]
    aa = np.linspace(0, 2 * pi, sides + 1)[None, :]
    x = rr * np.cos(aa); y = rr * np.sin(aa)
    q = P + (x * rx)[..., None] * ax + (y * rz)[..., None] * az
    nn = np.broadcast_to(axis, q.shape)
    u0, v0, u1, v1 = uv_rect
    u = u0 + (x * 0.5 + 0.5) * (u1 - u0); v = v0 + (-y * 0.5 + 0.5) * (v1 - v0)
    b.grid(q, c, t, m, n=nn, uv=np.stack([u, v], -1))


def ball(b, P, r, c, t, m=0, res=10, R=None, uv_rect=(0, 0, 1, 1)):
    P = A(P, float)
    r = A(r, float) if np.ndim(r) else np.ones(3) * r
    a, v = np.meshgrid(np.linspace(0, 2 * pi, res + 1), np.linspace(-pi / 2, pi / 2, max(4, res // 2 + 1)))
    n = np.stack([np.cos(a) * np.cos(v), np.sin(v), np.sin(a) * np.cos(v)], -1)
    q = n * r
    if R is not None:
        q = q @ A(R).T; n = n @ A(R).T
    q = q + P
    u0, v0, u1, v1 = uv_rect
    uu = u0 + (a / (2 * pi)) * (u1 - u0)
    vv = v0 + ((pi / 2 - v) / pi) * (v1 - v0)
    b.grid(q, c, t, m, n=unit(unit(n / r)), uv=np.stack([uu, vv], -1))
