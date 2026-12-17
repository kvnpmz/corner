from model import (
    A,
    Mesh,
    O,
    X,
    Y,
    Z,
    align,
    cos,
    data,
    ease,
    lit,
    mix,
    norm,
    np,
    pi,
    rad,
    rx,
    ry,
    rz,
    sin,
    uvquad,
)
from fast import (
    align_fast,
    apply_scatter,
    capture,
    combine,
    cross_fast,
    emit,
    emit_rings_dynamic,
    norm_fast,
    rings_static,
    scatter_plan_arrays,
)
from place import inside, outside, snow

head = dict(np.load(data / "head.npz"))
key = A([0.18, 0.797, 0.335])

_HP = head["p"]
_HBLINK = head["blink"]
_HSMILE = head["smile"]
_HBROW = head["brow"]
_HF = head["f"]
_HUV = head["uv"]
_HEYE = head["eye"]
_HF0, _HF1, _HF2 = _HF[:, 0], _HF[:, 1], _HF[:, 2]
_HSRC, _HSTART, _HUNIQ, _HMISS = scatter_plan_arrays(_HF, len(_HP))
_HEAD_FW = 1 - 0.85


def _eye_local(m):
    m.ball(O, [0.015, 0.014, 0.0158], "d7c7af", "flat", 12)
    m.ball([0, 0, 0.014], [0.0065, 0.0065, 0.0027], "392519", "grain", 8)
    m.ball([0, 0, 0.0154], [0.0036, 0.0036, 0.0019], "180e10", "flat", 6)
    m.ball([0.0018, 0.0025, 0.017], 0.001, "ffe6bc", "flat", 4, spec=-1)


def _hat_badges(m):
    m.lathe(
        [0, 0, -0.005],
        [
            (0.022, 0.083, 0.104),
            (0.06, 0.084, 0.106),
            (0.093, 0.072, 0.091),
            (0.117, 0.05, 0.067),
            (0.127, 0.025, 0.034),
            (0.128, 0.001),
        ],
        "97311b",
        "rib",
        14,
        0.64,
    )
    m.lathe(
        [0, 0, -0.005],
        [(0.023, 0.082, 0.102), (0.022, 0.091, 0.11), (0.061, 0.093, 0.112), (0.065, 0.084, 0.105)],
        "a5301e",
        "rib",
        16,
        0.57,
        tile=(3, 0.28),
    )
    for i in [-1, 0]:
        l = i * 0.034
        h = l + 0.034
        m.quad(
            [
                [l, 0.025, 0.106 - 0.006 * abs(i)],
                [h, 0.025, 0.106 - 0.006 * abs(i + 1)],
                [h, 0.061, 0.109 - 0.006 * abs(i + 1)],
                [l, 0.061, 0.109 - 0.006 * abs(i)],
            ],
            "ffffff",
            "badge",
            (0.5, 1),
            ((i + 1) / 2, 0),
        )


_EYE_T = capture(_eye_local, compact=True)
_HAT_T = capture(_hat_badges, compact=True)


def _head_v(m, R, t, blink, smile, raiseb):
    p = _HP + _HBLINK * blink + _HSMILE * smile + _HBROW * raiseb
    p[:, [0, 2]] *= 1 - ease((-p[:, 1:2] - 0.128) / 0.046) * 0.61
    p[:, 2] += ease((-p[:, 1] - 0.135) / 0.04) * -0.017
    neck = ease((-p[:, 1] - 0.132) / 0.061)
    p[:, 0] *= 1 - 0.14 * neck
    a = p.take(_HF0, axis=0)
    b = p.take(_HF1, axis=0)
    c = p.take(_HF2, axis=0)
    cr = cross_fast(b - a, c - a)
    raw = np.sqrt(np.sum(cr * cr, axis=1, keepdims=True))
    face = cr / (raw + 1.0e-12)
    nv = apply_scatter(face, _HSRC, _HSTART, _HUNIQ, len(_HP), _HMISS)
    nv /= np.sqrt(np.sum(nv * nv, axis=1, keepdims=True)) + 1.0e-12
    n = np.take(nv, _HF, axis=0)
    n *= 0.85
    face *= _HEAD_FW
    n += face[:, None, :]
    RT = R.T
    pos = np.take(p @ RT + t, _HF, axis=0)
    nrm = (n.reshape(-1, 3) @ RT).reshape(n.shape)
    v = np.empty((len(_HF), 3, 12), np.float32)
    v[:, :, :3] = pos
    v[:, :, 3:6] = nrm
    v[:, :, 6:8] = _HUV
    v[:, :, 8:11] = 1.0
    v[:, :, 11] = 0.0
    if m.compact:
        mask = raw[:, 0] > 1.0e-12
        if not mask.all():
            v = v[mask]
    m.batches["skin"].append(v.reshape(-1, 12))


def face(m, blink, smile, gaze, raiseb):
    R = m.rot
    t = m.pos
    _head_v(m, R, t, blink, smile, raiseb)
    for sign in [-1, 1]:
        eye = _HEYE * [sign, 1, 1]
        eye_rot = ry(gaze - 3 * sign) @ rx(12 - 13 * ease((gaze + 4) / 9))
        emit(m, _EYE_T, R @ eye_rot, t + R @ eye)
    emit(m, _HAT_T, R, t)


def coat(m):
    # Fleece collar, half-open duck canvas jacket with quilted panels, flannel insert.
    jacket = "404c61"
    dark = "32394a"
    edge = "62697a"
    fur = "d1b492"
    m.lathe(
        O,
        [
            (-0.28, 0.18, 0.141),
            (-0.01, 0.189, 0.153),
            (0.122, 0.193, 0.144),
            (0.214, 0.218, 0.142),
            (0.303, 0.235, 0.127),
            (0.338, 0.213, 0.107),
            (0.374, 0.091, 0.065),
            (0.39, 0.014, 0.01),
        ],
        jacket,
        "canvas",
        14,
        0.68,
        tile=(1.9, 1.25),
        power=0.8,
    )
    # Cut the shirt to the opening and wrap it around the chest.
    rows = [
        (0.106, 0.011, 0.157, 0.156),
        (0.16, 0.031, 0.166, 0.16),
        (0.24, 0.061, 0.172, 0.162),
        (0.302, 0.089, 0.157, 0.14),
        (0.331, 0.104, 0.148, 0.121),
        (0.354, 0.097, 0.129, 0.093),
        (0.375, 0.085, 0.105, 0.071),
        (0.382, 0.073, 0.075, 0.021),
        (0.379, 0.059, 0.025, -0.048),
    ]
    pts = []
    uv = []
    q = []
    for i, (y, w, z, side) in enumerate(rows):
        for j, u in enumerate(np.linspace(-1, 1, 9)):
            k = len(pts)
            pts.append([u * w, y, mix(z, side, u * u)])
            uv.append([u * w * 5 + 0.26, (y - 0.11) * 5])
            if i * j:
                q.append([k - 10, k - 9, k, k - 1])
    m.mesh(pts, q, uv, "d4c59c", "plaid", 0.79)
    m.tube([[0, y, z] for y, w, z, side in rows[:-5]], 0.005, "b56c53", "plaid", 6, 0.57, tile=(0.1, 1.4))
    for s in [-1, 1]:

        def path(q):
            return A(q) * [s, 1, 1]

        def seam(q, r, c):
            m.tube(
                path(q),
                r,
                c,
                "bread" if c == fur else "canvas",
                8 if c == fur else 5,
                0.52,
                tile=(0.4, 0.52),
            )

        seam(
            [
                (0.014, -0.12, 0.153),
                (0.012, 0.108, 0.152),
                (0.056, 0.24, 0.164),
                (0.104, 0.333, 0.128),
                (0.092, 0.38, 0.049),
            ],
            [0.013, 0.012, 0.014, 0.017, 0.015],
            dark,
        )
        seam(
            [(0.006, -0.12, 0.161), (0.008, 0.108, 0.165), (0.048, 0.24, 0.174), (0.094, 0.333, 0.137)],
            0.0035,
            "c59960",
        )
        seam(
            [
                (0.052, 0.237, 0.169),
                (0.076, 0.277, 0.164),
                (0.094, 0.309, 0.151),
                (0.107, 0.35, 0.116),
                (0.101, 0.377, 0.047),
                (0.073, 0.371, -0.046),
            ],
            [0.008, 0.022, 0.034, 0.042, 0.036, 0.032],
            fur,
        )
        # Wrap the undershirt to the collar; keep the shirt placket below the notch.
        for a, b in zip(
            [(0.31, 0.002, 0.162), (0.333, 0.017, 0.156), (0.356, 0.032, 0.143), (0.373, 0.044, 0.119)],
            [(0.333, 0.017, 0.156), (0.356, 0.032, 0.143), (0.373, 0.044, 0.119), (0.386, 0.055, 0.10)],
        ):
            y, w, z = a
            yy, ww, zz = b
            m.quad(
                path([(0, y, z + 0.002), (w, y, z), (ww, yy, zz), (0, yy, zz + 0.002)]),
                "c9bfa7",
                "canvas",
                (0.16, 0.075),
            )
        seam([(0, 0.386, 0.104), (0.029, 0.388, 0.1), (0.059, 0.396, 0.076)], 0.005, "c7b792")
        seam(
            [(0.0, 0.31, 0.164), (0.017, 0.333, 0.157), (0.03, 0.356, 0.144), (0.05, 0.386, 0.098)],
            0.005,
            "70251a",
        )
        m.quad(
            path(
                [
                    (0.026, 0.352, 0.151),
                    (0.057, 0.304, 0.167),
                    (0.083, 0.357, 0.127),
                    (0.054, 0.393, 0.082),
                ]
            ),
            "e7c5a4",
            "plaid",
            (0.3, 0.43),
        )
        seam([(0.026, 0.352, 0.151), (0.057, 0.304, 0.167), (0.083, 0.357, 0.127)], 0.002, "581d13")
        # folds and edging
        seam(
            [(0.007, 0.115, 0.16), (0.028, 0.169, 0.168), (0.049, 0.23, 0.173)],
            [0.0025, 0.002, 0.0025],
            "c5a782",
        )
        with m.at([0.119 * s, 0.17, 0.121], ry(s * 21)):
            m.box(O, [0.088, 0.089, 0.012], lit(jacket, 0.92), "canvas", 3)
            m.box([0, 0.039, 0.009], [0.097, 0.032, 0.012], edge, "canvas", 3)
            m.ball([0, 0.031, 0.019], [0.007, 0.007, 0.003], "94754a", sides=6, spec=0.4)
        seam([(0.118, 0.267, 0.134), (0.164, 0.269, 0.115), (0.214, 0.27, 0.081)], 0.003, edge)
    m.box([0.003, 0.106, 0.171], [0.014, 0.022, 0.008], "b78448", "iron", 5, 0.34)
    m.box([0.003, 0.088, 0.174], [0.009, 0.023, 0.004], "bd9b55", "iron", 5, 0.32, rot=rz(-9))
    for y, z in [(0.162, 0.171), (0.213, 0.176), (0.265, 0.171), (0.303, 0.161)]:
        m.ball([0.0, y, z], [0.005, 0.005, 0.0035], "ebc496", sides=6)


_COAT_T = capture(coat, compact=True)

_ARM_ROWS = [
    (-0.1, 0.043, 1.08),
    (0.06, 0.083, 1.08),
    (0.22, 0.088, 1.0),
    (0.39, 0.086, 1.07),
    (0.49, 0.081, 1),
    (0.52, 0.077, 0.81),
    (0.6, 0.082, 1.1),
    (0.78, 0.074, 0.94),
    (0.85, 0.079, 1.13),
    (0.94, 0.071, 0.81),
    (1, 0.068, 0.88),
    (1.13, 0.074, 1.03),
    (1.22, 0.075, 0.97),
    (1.27, 0.066, 0.85),
    (1.35, 0.074, 1.08),
    (1.56, 0.067, 1.0),
    (1.65, 0.063, 0.86),
    (1.73, 0.066, 1.08),
    (1.81, 0.06, 0.84),
    (1.85, 0.044, 0.8),
]
_ARM_U = A([u for u, r, l in _ARM_ROWS])
_ARM_R = A([r for u, r, l in _ARM_ROWS])
_ARM_LIGHT = [l for u, r, l in _ARM_ROWS]
_ARM_V = [u / 2 for u, r, l in _ARM_ROWS]
_ARM_CC = A([lit("404c61", l) for l in _ARM_LIGHT])
_ARM_ANG = np.arange(10) * 2 * pi / 10
_ARM_SIN = np.sin(_ARM_ANG)
_ARM_COS = np.cos(_ARM_ANG)
_ARM_RINGS = rings_static(len(_ARM_ROWS), 10, _ARM_CC, tile=(0.93, 1.4), v=_ARM_V)
_ARM_LE = _ARM_U <= 1.0
_ARM_GT = ~_ARM_LE
_ARM_ILE = np.nonzero(_ARM_LE)[0]
_ARM_IGT = np.nonzero(_ARM_GT)[0]
_ARM_WLE_A = (1 - _ARM_U[_ARM_LE])[:, None]
_ARM_WLE_E = _ARM_U[_ARM_LE][:, None]
_ARM_TGT = _ARM_U[_ARM_GT] - 1
_ARM_WGT_E = (1 - _ARM_TGT)[:, None]
_ARM_WGT_H = _ARM_TGT[:, None]
_ARM_X = ease((_ARM_U - 0.74) / 0.53)
_ARM_1MX = 1 - _ARM_X
_ARM_RAD = _ARM_R[:, None] * (1 + 0.041 * np.sin(3 * _ARM_ANG[None, :] + _ARM_U[:, None] * 5))
_ARM_RAD_SIN = _ARM_RAD * _ARM_SIN[None, :]
_ARM_RAD_COS = _ARM_RAD * _ARM_COS[None, :]
_CUFF_R = A([0.051, 0.053, 0.044, 0.035])
_CUFF_TILE = (1, 0.28)
_CUFF_V0 = np.linspace(0, 1, 6)
_CUFF_STATIC = rings_static(6, 10, "343747", tile=_CUFF_TILE, v=_CUFF_V0)
_CUFF_W0 = 1 - A([0.798, 0.83, 0.98, 1.0])
_CUFF_W1 = A([0.798, 0.83, 0.98, 1.0])


def _cuff_uv_plan():
    b, n = 6, 10
    idx = np.arange(b * n).reshape(b, n)
    i = idx[:-1].ravel()
    u = np.arange(n) / n
    a0 = np.stack(np.meshgrid(u, np.zeros(b)), axis=2)
    base_x = a0[:-1].reshape(-1, 2)[:, 0]
    quad = uvquad(1 / n, 1)
    ux4 = base_x[:, None] + quad[None, :, 0] * np.ones(len(i))[:, None]
    cy4 = np.broadcast_to(quad[None, :, 1], (len(i), 4))
    ux = np.concatenate([ux4[:, [0, 1, 2]], ux4[:, [0, 2, 3]]])
    cy = np.concatenate([cy4[:, [0, 1, 2]], cy4[:, [0, 2, 3]]])
    rows = np.repeat(np.arange(b - 1), n)
    row_tri = np.repeat(rows[:, None], 3, axis=1)
    row_idx = np.concatenate([row_tri, row_tri])
    ux = ux * _CUFF_TILE[0] + 0.0
    return ux, cy, row_idx


_CUFF_UX, _CUFF_CY, _CUFF_ROW = _cuff_uv_plan()


def _cuff_uv(v):
    dv = np.diff(v)
    vy = v[_CUFF_ROW] + _CUFF_CY * dv[_CUFF_ROW]
    uv = np.empty((100, 3, 2))
    uv[:, :, 0] = _CUFF_UX
    uv[:, :, 1] = vy * _CUFF_TILE[1] + 0.0
    return uv


def _cuff_emit(m, e, hand):
    pts = e[None, :] * _CUFF_W0[:, None] + hand[None, :] * _CUFF_W1[:, None]
    dy = norm_fast(np.diff(pts, axis=0))
    dy = norm_fast(np.vstack([dy[0], dy[:-1] + dy[1:], dy[-1]]))
    ring = []
    ref = Z
    for pos, y, rr in zip(pts, dy, _CUFF_R):
        rot = align_fast(y, ref)
        ref = rot[:, 2]
        ring.append(pos + rr * (_ARM_SIN[:, None] * rot[:, 0] + _ARM_COS[:, None] * ref))
    dd = np.diff(pts, axis=0)
    v = np.r_[0, np.cumsum(np.sqrt(np.sum(dd * dd, axis=1)))]
    v /= max(1e-7, v[-1])
    p = np.empty((6, 10, 3))
    p[0] = pts[0]
    p[1:5] = np.array(ring)
    p[5] = pts[-1]
    v = np.r_[0, v, 1]
    st = _CUFF_STATIC
    st.uv = _cuff_uv(v)
    emit_rings_dynamic(m, p, st, 0.44, "rib", compact=m.compact)


def arm(m, a, hand, bend):
    # Two-link sleeve solved against wrist, independent pole for each elbow
    a = A(a)
    hand = A(hand)
    bend = A(bend)
    axis = norm_fast(hand - a)
    pole = norm_fast(bend - axis * (axis @ bend))
    diff = hand - a
    d = np.sqrt(np.sum(diff * diff))
    along = (0.314**2 - 0.279**2 + d * d) / (2 * d)
    e = a + axis * along + pole * np.sqrt(max(0, 0.314**2 - along**2))
    pos = np.empty((len(_ARM_U), 3))
    pos[_ARM_ILE] = a[None, :] * _ARM_WLE_A + e[None, :] * _ARM_WLE_E
    pos[_ARM_IGT] = e[None, :] * _ARM_WGT_E + hand[None, :] * _ARM_WGT_H
    q = norm_fast(e - a)[None, :] * _ARM_1MX[:, None] + norm_fast(hand - e)[None, :] * _ARM_X[:, None]
    q = norm_fast(q)
    y = norm_fast(q)
    xaxis = norm_fast(cross_fast(y, X))
    zaxis = cross_fast(xaxis, y)
    rot = np.stack([xaxis, y, zaxis], axis=2)
    p = (
        pos[:, None, :]
        + _ARM_RAD_SIN[:, :, None] * rot[:, None, :, 0]
        + _ARM_RAD_COS[:, :, None] * rot[:, None, :, 2]
    )
    p[:, :, 1] = np.logaddexp(p[:, :, 1] * 170, -0.3) / 170
    emit_rings_dynamic(m, p, _ARM_RINGS, 0.55, "canvas", compact=m.compact)
    _cuff_emit(m, e, hand)


skin = "c98a5d"


def finger(m, pts, r):
    m.tube(pts, r, skin, "grain", 6, 0.78, tile=(0.27, 0.43))


def loose(m):
    # Palm-down left hand on the table. Local -X is forward.
    m.ball([-0.04, 0.035, 0], [0.065, 0.035, 0.05], skin, "grain", 10)
    for i in range(4):
        z = 0.034 - 0.022 * i
        x = -0.086 + 0.006 * i
        l = [0.076, 0.083, 0.077, 0.066][i]
        r = 0.013 - 0.00065 * i
        finger(
            m,
            [
                [x + 0.03, 0.048, z],
                [x, 0.052, z],
                [x - l * 0.47, 0.044, z * 1.17],
                [x - l * 0.83, 0.018, z * 1.19],
                [x - l, 0.012, z * 1.21],
                [x - l - 0.004, 0.011, z * 1.21],
            ],
            [r * 1.18, r * 1.12, r, r * 0.91, r * 0.75, 0.004],
        )
    finger(
        m,
        [
            [-0.026, 0.04, -0.021],
            [-0.065, 0.031, -0.051],
            [-0.094, 0.02, -0.072],
            [-0.126, 0.017, -0.078],
            [-0.135, 0.014, -0.077],
        ],
        [0.027, 0.024, 0.017, 0.013, 0.007],
    )


def hold(m):
    # Knuckles sit in front of a C handle. Thumb rests on the bridge.
    m.ball([-0.106, 0.054, -0.008], [0.034, 0.044, 0.041], skin, "grain", 10)
    for i in range(4):
        y = 0.08 - 0.019 * i
        x = -0.059 - 0.002 * i - 0.004 * max(i - 1, 0)
        r = 0.0111 - 0.00063 * i
        finger(
            m,
            [
                [-0.115, y - 0.002, 0.007],
                [-0.1, y, 0.029],
                [-0.082, y, 0.032],
                [x, y, 0.019],
                [x + 0.003, y, -0.006],
                [x - 0.003, y, -0.017],
                [x - 0.009, y, -0.022],
            ],
            [r * 1.28, r * 1.21, r * 1.05, r, r * 0.9, r * 0.77, r * 0.47],
        )
    finger(
        m,
        [
            [-0.113, 0.071, -0.017],
            [-0.1, 0.095, 0.0],
            [-0.082, 0.106, 0.009],
            [-0.059, 0.102, 0.013],
            [-0.054, 0.099, 0.012],
        ],
        [0.025, 0.02, 0.015, 0.013, 0.008],
    )
    m.ball([-0.065, 0.112, 0.014], [0.01, 0.003, 0.007], "dc9f79", sides=6)


_HOLD_T = capture(hold, compact=True)
_LOOSE_T = capture(loose, compact=True)


def _mug_body(m):
    ivory = "f6eada"
    green = "245043"
    m.lathe(
        O,
        [
            (0, 0.001),
            (0, 0.036),
            (0.006, 0.042),
            (0.013, 0.045),
            (0.096, 0.05),
            (0.104, 0.05),
            (0.106, 0.048),
            (0.105, 0.044),
            (0.099, 0.043),
            (0.028, 0.039),
            (0.027, 0),
        ],
        ivory,
        "grain",
        16,
        0.63,
        0.22,
        tile=(1, 0.5),
    )
    for y, h in [(0.015, 0.005), (0.024, 0.0025), (0.087, 0.003), (0.094, 0.006)]:
        r = 0.045 + 0.005 * (y - 0.013) / 0.083 + 0.0007
        m.lathe(O, [(y, r), (y + h, r + 0.0004)], green, "grain", 16, 0.66, 0.08)
    for i in range(-2, 2):
        p = []
        for j, y in [(i, 0.029), (i + 1, 0.029), (i + 1, 0.085), (i, 0.085)]:
            a = j * 0.31 - 0.36
            r = 0.045 + (y - 0.013) * 0.005 / 0.083 + 0.001
            p.append([r * sin(a), y, r * cos(a)])
        m.quad(p, "ffffff", "pine", (0.25, 1), ((i + 2) * 0.25, 0))
    m.tube(
        [
            [-0.041, 0.087, 0],
            [-0.071, 0.088, 0],
            [-0.086, 0.076, 0],
            [-0.086, 0.047, 0],
            [-0.075, 0.029, 0],
            [-0.04, 0.023, 0],
        ],
        0.0085,
        ivory,
        "grain",
        9,
        0.72,
        0.21,
    )


_MUG_T = capture(_mug_body, compact=False)


def mug(m, angle, drunk):
    emit(m, _MUG_T, m.rot, m.pos)
    # Ellipse with projected circle section remains level as cup rotates.
    with m.at([0, 0.094 + 0.00038 * angle - 0.004 * drunk, 0], rx(-angle)):
        m.lathe(O, [(0, 0.044, 0.044 / cos(rad(angle))), (0, 0, 0)], "422316", "grain", 18, 0.25, 0.45)


def action(t):
    def s(a, b):
        return ease((t - a) / (b - a))

    up = s(0.35, 1.62) - s(2.50, 3.76)
    sip = s(1.59, 2.17) - s(2.24, 2.55)
    turn = s(3.11, 3.85)
    blink = max(
        s(0.31, 0.38) - s(0.4, 0.54),
        s(1.48, 1.65) - s(2.51, 2.72),
        s(3.24, 3.31) - s(3.35, 3.46),
        s(4.68, 4.75) - s(4.76, 4.9),
    )
    yaw = -10 - 4 * up + 46 * turn + 1.5 * sin(t * 3)
    pitch = 12 - 5 * up - 9 * sip - 12 * turn + 2.6 * sin(pi * turn) + 1.4 * sin(t * 4)
    r = ry(yaw) @ rx(pitch) @ rz(-3 + turn * 5)
    lean = 0.06 * up
    lift = 0.004 * sin(3 * t) - 0.013 * up + 0.002 * turn
    center = A([0.003 * sin(t * 3) + 0.013 * turn, 0.531 + lift, 0.049 + lean])
    mouth = center + r @ [0, -0.068, 0.099]
    tilt = -3 * up - 22 * sip
    cr = ry(-10 + up * -3) @ rx(tilt)
    seated = A([-0.042, 0.001, 0.428])
    cup = mix(seated, mouth - cr @ [0, 0.105, -0.046], up) + [0, 0, 0.084 * sin(pi * up)]
    return dict(
        up=up, turn=turn, blink=blink, r=r, lean=lean, lift=lift, center=center, tilt=tilt, cr=cr, cup=cup
    )


_LOOSE_ROT = ry(24)
_LOOSE_POS = A([0.243, 0, 0.397])


def character(m, t, a):
    r = a["r"]
    cup = a["cup"]
    cr = a["cr"]
    up = a["up"]
    # head / face
    R_head = m.rot @ r
    t_head = m.pos + m.rot @ a["center"]
    gaze = -6 + 24 * ease((t - 3.01) / 0.19) - 10 * a["turn"]
    smile = 0.08 + 0.51 * ease((t - 3.33) / 0.77)
    raiseb = 0.24 * a["turn"]
    _head_v(m, R_head, t_head, a["blink"], smile, raiseb)
    for sign in [-1, 1]:
        eye = _HEYE * [sign, 1, 1]
        eye_rot = ry(gaze - 3 * sign) @ rx(12 - 13 * ease((gaze + 4) / 9))
        emit(m, _EYE_T, R_head @ eye_rot, t_head + R_head @ eye)
    emit(m, _HAT_T, R_head, t_head)
    # coat
    R, tt = combine(
        m,
        A([0, -0.007 + a["lift"] * 0.62, a["lean"] * 0.74]),
        ry(a["turn"] * 7 - 2) @ rx(2.7 * up),
    )
    emit(m, _COAT_T, R, tt)
    # mug hand
    R, tt = combine(m, cup, cr)
    emit(m, _HOLD_T, R, tt)
    wrist = cup + cr @ [-0.123, 0.053, -0.032]
    arm(m, [-0.184, 0.296 + a["lift"], 0.034 + a["lean"]], wrist, A([-0.63, -1.0, 0.38]))
    arm(m, [0.181, 0.296 + a["lift"], 0.028 + a["lean"]], A([0.243, 0.049, 0.397]), A([0.6, -1.0, 0.34]))
    R, tt = combine(m, _LOOSE_POS, _LOOSE_ROT)
    emit(m, _LOOSE_T, R, tt)


def animate(m, t):
    snow(m, t)
    a = action(t)
    with m.at(a["cup"], a["cr"]):
        mug(m, a["tilt"], ease((t - 2.03) / 0.36))
    actor = Mesh(compact=True)
    character(actor, t, a)
    for name, vertices in actor.pack().items():
        m.batches[name].append(vertices)
    return a


def environment(m, art):
    inside(m, art)
    outside(m, art)
