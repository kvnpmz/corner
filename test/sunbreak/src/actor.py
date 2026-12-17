"""Stella. +Z is forward, Y is up. Coordinates relative to the rail.

Afterrain's skipper keeps his painted head, hair, eyes and performance. Below
the jaw he now has the MakeHuman body that the head was cut from, posed on the
rail by `pose.py` and dressed by `wardrobe.py`.
"""

from model import A, O, Z, np, rx, ry, rz, ease, mix, pi, sin, norm, data, col
import body as bodymod
import pose as posemod
import wardrobe as wardmod

head = dict(np.load(data / "renzo.npz"))
BODY = bodymod.Body()
WARD = wardmod.Wardrobe(BODY)
IX = BODY.renzo
SHAPES = {}
for _k in ("smile", "close", "squint", "brow", "inner"):
    SHAPES[_k] = np.zeros_like(BODY.unscaled)
    SHAPES[_k][IX] = head[_k]


def gauss(x):
    return np.exp(-x * x)


def surface(m, p, uv, c, tex, tag=0, smooth=0.48):
    p = A(p)
    rows, cols = p.shape[:2]
    i = np.arange(p.shape[0] * cols).reshape(rows, cols)[:-1, :-1].flatten()
    faces = np.stack([i, i + 1, i + 1 + cols, i + cols], 1)
    m.mesh(p.reshape(-1, 3), faces, A(uv).reshape(-1, 2), c, tex, smooth, tag)


def hair(m, t):
    # The first row follows the temple and wraps up and over the ear.
    line = A(
        [
            (0, 60, 98),
            (18, 64, 94),
            (37, 61, 83),
            (46, 56, 73),
            (53, 41, 60),
            (59, 38, 50),
            (68, 8, 32),
            (71, -20, 22),
            (74, -24, 13),
            (74, 4, 10),
            (74, 13, -5),
            (76, 6, -26),
            (68, -31, -44),
            (56, -52, -65),
            (29, -58, -86),
            (0, -65, -96),
        ]
    )
    root = np.r_[line[:0:-1] * [-1, 1, 1], line] * 1.0
    a = np.unwrap(np.arctan2(root[:, 0], root[:, 2]))
    root[:, 1] += 2 * np.sin(a * 4 + 0.3) - 3 * np.cos(7 * a) + 2 * np.cos(a)
    rng = np.random.default_rng(719)
    p = [root * [0.93, 1, 0.918], root]
    for i, (w, h, d, off) in enumerate(
        [
            (81, 59, 104, 0),
            (82, 79, 99, -3),
            (65, 106, 84, -9),
            (42, 118, 55, -11),
            (9, 122, 15, -7),
            (0, 123, 0, -9),
        ]
    ):
        ring = np.stack(
            [w * np.sin(a) + off, h + 9 * np.cos(a) - 6 * np.sin(3 * a), d * np.cos(a) - 7], 1
        )
        if i == 0:
            ring = mix(root, ring, 0.42) * [1.06, 1, 1.044]
        if i < 4:
            ring += rng.uniform(-2.3, 2.3, ring.shape)
        else:
            ring[:, 1] = h
        ring[-1] = ring[0]
        p.append(ring)
    p = A(p)
    v = [0.02, 0.04, 0.22, 0.38, 0.53, 0.69, 0.78, 0.84]
    u = np.stack(np.meshgrid(a / pi, v), 2)
    u[:, :, 0] += np.sin(u[:, :, 1] * 4 + u[:, :, 0] * 5) * 0.065
    c = A([0.43, 0.74, 0.94, 1.22, 1.24, 1.04, 1.0, 1.0]).repeat(len(a))
    surface(m, p * 0.001, u, c[:, None] * [1.09, 1.09, 1.16], "locks", 3, 0.16)
    # Waved locks in broad wedges. A slight lift in the breeze at the tips.
    for j, (pts, rs) in enumerate(
        [
            (
                [
                    (42, 59, 72),
                    (32, 91, 85),
                    (-9, 106, 86),
                    (-45, 93, 79),
                    (-58, 71, 61),
                    (-63, 49, 54),
                ],
                [7, 21, 26, 20, 14, 2],
            ),
            (
                [(32, 70, 78), (17, 87, 95), (-3, 88, 99), (-26, 76, 99), (-45, 67, 84), (-54, 64, 68)],
                [7, 12, 14, 13, 10, 3],
            ),
            (
                [(0, 86, 97), (-25, 82, 98), (-40, 65, 92), (-44, 46, 86), (-56, 35, 70)],
                [8, 9, 11, 7, 0.3],
            ),
            (
                [
                    (-35, 82, 85),
                    (-58, 81, 73),
                    (-68, 61, 54),
                    (-75, 46, 30),
                    (-79, 41, 8),
                    (-78, 54, -18),
                ],
                [6, 13, 17, 13, 9, 0.5],
            ),
            (
                [(33, 65, 83), (53, 78, 68), (69, 63, 48), (78, 49, 11), (78, 44, -18), (70, 47, -41)],
                [5, 15, 17, 14, 11, 2],
            ),
            ([(48, 53, 69), (66, 49, 49), (76, 29, 21), (77, 23, -4), (78, 33, -21)], [3, 9, 10, 8, 1]),
            (
                [(-49, 55, 70), (-63, 52, 55), (-74, 36, 33), (-77, 20, 11), (-81, 22, -16)],
                [3, 11, 10, 8, 1],
            ),
            ([(-62, 18, -45), (-70, -8, -47), (-66, -36, -52), (-56, -49, -56)], [7, 12, 9, 2]),
            ([(62, 18, -45), (70, -8, -47), (66, -36, -52), (56, -49, -56)], [7, 12, 9, 2]),
        ]
    ):
        p = A(pts) * 0.001
        if j < 4:
            p[:, 1] = 0.073 + (p[:, 1] - 0.073) * 0.81
            p[:, 1] += 0.008
            rs = A(rs) * 0.89
        p[-1] += 0.003 * sin(t * 4.8 + j) * A([0.7, 1, 0.4])
        c = np.linspace(1.33, 0.76, len(pts))[:, None] * [1, 1.04, 1.12]
        m.tube(p, A(rs) * 0.001, c, "locks", 7, 0.16, 3, tile=(0.48, 0.83))


def face_shape(blink, smile, brow):
    """Afterrain's expression and head shaping on the whole mesh (unscaled).
    The neck taper and lift that hid the old neck join are gone; everything
    else fades out under the jaw so the throat meets the collar naturally."""
    base = BODY.unscaled
    x, y, z = base.T
    asym = 0.8 + 0.25 * ease((-x + 0.015) / 0.035)
    p = (
        base
        + SHAPES["close"] * blink
        + smile * asym[:, None] * SHAPES["smile"]
        + brow * SHAPES["brow"]
        + 0.25 * brow * SHAPES["inner"]
        + (-0.215 + 0.52 * smile) * (1 - blink) * SHAPES["squint"]
    )
    skull = ease((y + 0.135) / 0.03)
    p[:, 0] *= 1 + 0.093 * gauss((y + 0.077) / 0.026) * ease((z + 0.011) / 0.069) * skull
    p[:, 2] -= 0.006 * ease((z - 0.094) / 0.018) * gauss((y + 0.04) / 0.021)
    p[:, 1] += 0.005 * ease((-y - 0.078) / 0.035) * ease((y + 0.19) / 0.05)
    p[:, 0] *= 1 + 0.052 * gauss((y + 0.003) / 0.016) * ease((z - 0.045) / 0.021)
    p[:, 1] += (
        0.003
        * brow
        * gauss((y - 0.017) / 0.014)
        * gauss((x + 0.031) / 0.022)
        * ease((z - 0.05) / 0.018)
    )
    p[:, 0] *= 1 + 0.066 * ease((abs(x) - 0.066) / 0.015) * ease((y + 0.11) / 0.03)
    return p


def eyes(m, blink, gaze, look):
    d = head
    for s in [-1, 1]:
        center = d["eye"] * [1.052 * s, 1, 1] + [0, -0.0014, 0.0001 - 0.002 * blink]
        with m.at(center):
            m.ball(O, [0.0169, 0.0146, 0.0154], "967560", "flat", 18, spec=5)
            with m.at(O, ry(gaze + 10 * s) @ rx(-look)):
                m.ball([0, 0, 0.01375], [0.0074, 0.0067, 0.00206], "40251a", "flat", 14, spec=5)
                m.ball([0, 0, 0.01525], [0.0045, 0.004, 0.00094], "170f10", "flat", 10, spec=5)
                m.ball([-0.0023, 0.0023, 0.01594], 0.00083, "d3aa79", "flat", 6, spec=-1)


def emit(m, pos, faces, uv, color, tex, soft, tag, nrm=None, aux=0.0):
    """Compact a face subset of the base mesh and add it to the batch."""
    used, inv = np.unique(faces, return_inverse=True)
    f = inv.reshape(faces.shape)
    c = color[used] if np.ndim(color) == 2 and len(color) == len(pos) else color
    aux = aux[used] if np.ndim(aux) == 1 else aux
    n = None if nrm is None else nrm[used]
    q = pos[used]
    if n is not None:
        a, b, cc, dd = (q[f[:, i]] for i in range(4))
        fn = norm(np.cross(cc - a, dd - b))
        n = norm(mix(fn[:, None, :], n[f], soft))
        n = np.concatenate([n[:, [0, 1, 2]], n[:, [0, 2, 3]]])
    uv = np.asarray(uv)
    uv = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]])
    f = np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    m.mesh(q, f, uv, c, tex, soft, tag, n=n, aux=aux)


def draw(m, t):
    p = posemod.performance(t)
    R, P, world, origin = posemod.solve(BODY, p)
    shaped = face_shape(p["blink"], p["smile"], p["brow"])
    v, rot = BODY.skin(R, P, shaped * bodymod.SCALE)
    W = WARD
    F = BODY.faces
    skin_n = bodymod.normals(v, F)
    # Head and throat: Afterrain's painted face on the MakeHuman UV layout.
    Fh = W.parts[wardmod.HEAD]
    emit(m, v, Fh, BODY.vt[BODY.ftex[W.flabel == wardmod.HEAD]], BODY.unscaled * 1000, "head", 0.85, 1, skin_n, W.jaw_s)
    eye = P["head"] + R["head"] @ (-BODY.head["head"])
    with m.at(eye, R["head"] * bodymod.SCALE):
        hair(m, t)
        eyes(m, p["blink"], p["gaze"], p["look"])
    # Garments ride on the skinned body.
    cloth = v + np.einsum("nij,nj->ni", rot, W.offset)
    si = W.sleeve_idx
    sv, srot = BODY.skin(R, P, shaped[si] * bodymod.SCALE, W.sleeve_W)
    cloth[si] = sv + np.einsum("nij,nj->ni", srot, W.offset[si])
    # Sleeves press flat on the rail cap rather than sinking into it.
    sl = W.sleeve_mask
    cap = sl & (cloth[:, 2] > -0.079) & (cloth[:, 2] < 0.179)
    cloth[cap, 1] = np.maximum(cloth[cap, 1], 0.002)
    cloth_n = bodymod.normals(cloth, F)
    # Jacket: the painted front panel, plain corduroy over the yoke and back.
    tone = W.jacket_tone[:, None] * [1.12, 1.18, 1.22]
    Fj = BODY.faces[W.front_face]
    uvj = wardmod.corner_uv(np.stack([W.jacket_u, W.jacket_v], 1), Fj)
    emit(m, cloth, Fj, np.clip(uvj, 0.014, 0.993), tone, "frontv", 0.75, 2, cloth_n)
    Fy = BODY.faces[(W.flabel == wardmod.JACKET) & ~W.front_face]
    uvy = wardmod.corner_uv(W.yoke_uv, Fy, wrap=W.yoke_wrap)
    emit(m, cloth, Fy, uvy, tone * 0.97, "sleeve", 0.75, 2, cloth_n)
    Fs = W.parts[wardmod.SLEEVE]
    uvs = wardmod.corner_uv(W.sleeve_uv, Fs, wrap=1.0)
    # Sleeves darken underneath and where they press on the rail.
    rail = 1 - 0.31 * ease((0.046 - cloth[:, 1]) / 0.045)
    st = (W.sleeve_tone * rail)[:, None] * [1.02, 1.09, 1.13]
    emit(m, cloth, Fs, uvs, st, "sleeve", 0.75, 2, cloth_n)
    tn, _ = BODY.skin(R, P, W.tn_rest, W.tn_W)
    knit = W.tn_shade[:, None] * col("302b36")
    m.mesh(tn, W.tn_faces, W.tn_uv, knit, "rib", 0.55, 4)
    # Corduroy collar: the stand rides the knit, the leaf rides the jacket.
    stand, _ = BODY.skin(R, P, W.col_stand_rest, W.col_stand_W)
    jp = cloth[W.col_leaf_idx]
    jn = cloth_n[W.col_leaf_idx]
    leaf = W.col_leaf_W @ jp + norm(W.col_leaf_W @ jn) * W.col_leaf_lift[:, None]
    cr = np.vstack([stand, leaf])
    shade = W.col_shade[:, None] * [1.12, 1.18, 1.22] * [1.05, 1.0, 0.98]
    m.mesh(cr, W.col_faces, W.col_uv, shade, "collar", 0.45, 2)
    Fk = W.parts[wardmod.HAND]
    emit(m, v, Fk, W.skin_uv[Fk], W.hand_tone[:, None] * col("ba7547"), "flesh", 0.7, 5, skin_n)
    # Gold band on the left ring finger, carried rigidly by its bone.
    rg = W.ring
    b = rg["bone"]
    ax = R[b] @ rg["axis"]
    c = P[b] + R[b] @ (rg["centre"] - BODY.head[b])
    m.tube([c - ax * 0.0028, c + ax * 0.0028], rg["r"], "d5ac65", "metal", 12, 0.6, 5, tile=(0.16, 0.08), cap=False)
