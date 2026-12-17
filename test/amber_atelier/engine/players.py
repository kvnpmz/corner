from paint import repaint, eyes
import copy
from stage import *
from scipy.spatial import ConvexHull


def clamp(x):
    return np.clip(x, 0, 1)


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def bell(x):
    return np.exp(-x * x)


skin = {"M": [0.976, 0.676, 0.528], "D": [0.99, 0.668, 0.503], "G": [0.645, 0.398, 0.292]}
fabric = {"M": [0.155, 0.144, 0.17], "D": [0.314, 0.161, 0.234], "G": [0.93, 0.876, 0.774]}
pivot = A([0.007, 0.77, 0.061])


half_arc = np.r_[
    np.linspace(0, 0.69, 11),
    0.76,
    0.812,
    0.92,
    1.01,
    1.135,
    1.22,
    1.3,
    1.48,
    1.63,
    1.75,
    1.92,
    2.07,
    2.18,
    2.34,
    2.5,
    2.63,
    2.76,
    2.89,
    3.02,
    pi,
]
fringe_angles = np.r_[-half_arc[:0:-1], half_arc]


def brush(p):
    center = A([0.009, 0.817, 0.037])
    x, y, z = p.T
    hull = p[(y > 0.72) & (abs(x - 0.009) < 0.085) & (z < 0.144)].copy()
    x, y, z = hull.T
    x -= (x - 0.005) * (0.054 * smooth((y - 0.847) / 0.031) + 0.066 * smooth((y - 0.803) / 0.064))
    z -= 0.006 * bell((x - 0.005) / 0.083) * smooth((y - 0.847) / 0.031) * smooth((z - 0.042) / 0.068)
    y -= 0.006 * smooth((y - 0.847) / 0.031) + 0.008 * smooth((y - 0.875) / 0.05)
    planes = ConvexHull(hull).equations
    # Use most of the rings at the fringe and the square temple corners.
    a = fringe_angles[None, :]
    u = np.abs(a)
    v = np.linspace(0, 1, 10)[:, None]
    hem = np.interp(
        u,
        [0, 0.36, 0.58, 0.69, 0.76, 0.812, 0.92, 1.01, 1.135, 1.22, 1.3, 1.48, 1.75, 1.92, 2.18, 2.5, pi],
        [
            0.872,
            0.873,
            0.874,
            0.875,
            0.87,
            0.849,
            0.846,
            0.834,
            0.804,
            0.803,
            0.812,
            0.821,
            0.815,
            0.791,
            0.762,
            0.741,
            0.73,
        ],
    )
    th = np.broadcast_to(np.pi * 0.5, v.shape[:-1] + a.shape[1:]).copy()

    def sample(t):
        ray = np.stack([np.sin(t) * np.sin(a), np.cos(t), np.sin(t) * np.cos(a)], 2)
        dist = np.min(
            -(planes[:, -1] + planes[:, :3] @ center) / np.maximum(0.00001, ray @ planes[:, :3].T), 2
        )
        return ray, dist

    for _ in range(6):
        ray, dist = sample(th)
        th = np.arccos(np.clip((hem - center[1]) / dist, -0.97, 0.98))
    ray, dist = sample(v * th)
    q = center + ray * dist[:, :, None]
    top = smooth((q[:, :, 1] - 0.828) / 0.054)
    crest = bell((v - 0.73) / 0.32) * bell((a - 0.26) / 1.13)
    wave = 0.0015 * np.sin(17 * a - 5 * v) + 0.0009 * np.sin(28 * a + 8 * v)
    pad = 0.0035 + 0.0038 * top + 0.0057 * crest + wave * v * (0.5 + 0.5 * top)
    q += ray * pad[:, :, None]
    q[:, :, 1] += (1 - v**3) * (0.004 + 0.014 * crest) + 0.000615 * np.sin(a * 18 + v * 5) * v
    q[:, :, 0] += 0.008 * top * (1 - v**2)
    q[:, :, 2] += 0.004 * crest * (1 - v**3)
    # Roll the leading edge back towards skin, step at temples and part.
    h = smooth((v - 0.84) / 0.16)
    q -= ray * ((0.001 + 0.006 * crest) * h)[:, :, None]
    q[:, :, 1] += h * (
        0.0021 * np.sin(9 * a + 0.7)
        - 0.0013 * bell((a - 0.38) / 0.17)
        + 0.00086 * np.sin(31 * a + 4)
        + 0.0006 * np.sin(57 * a)
        - 0.003 * bell((a + 0.51) / 0.14)
    )
    q[:, :, 1] -= 0.003 * top * bell((a + 0.61 - 0.7 * (1 - v)) / 0.102) * v
    q[:, :, 2] -= 0.004 * crest * v
    q = np.concatenate([q, q[-1:] - ray[-1:] * 0.011])
    q[-1, :, 1] += 0.0025
    radius = np.vstack([v * th, th[-1:]]) * 0.189
    uv = np.stack((0.50 + np.sin(a) * radius, 0.52 + np.cos(a) * radius), 2)
    n = unit(np.cross(np.gradient(q, axis=0), np.gradient(q, axis=1)))
    n[0] = [0, 1, 0]
    return q, n, uv


def hair(w, p):
    if w == "M" and not os.getenv("OLD_CAST"):
        return brush(p)
    d = w == "D"
    g = w == "G"
    center = A([0.01, 0.822, 0.075 if d else 0.033])
    top = p[
        (p[:, 1] > 0.709)
        & (p[:, 2] < (0.178 if d else 0.143))
        & (abs(p[:, 0] - 0.009) < (0.099 if d else 0.085))
    ]
    planes = ConvexHull(top).equations
    a = np.linspace(-pi, pi, 37)[None, :]
    u = np.abs(a)
    hem = np.interp(
        u,
        [0, 0.28, 0.55, 0.76, 0.95, 1.02, 1.17, 1.26, 1.39, 1.7, 2, 2.45, pi],
        [0.871, 0.875, 0.87, 0.859, 0.85, 0.815, 0.786, 0.795, 0.821, 0.825, 0.79, 0.749, 0.73],
    ) + (d * 0.009)
    if d:
        hem = np.interp(
            u,
            [0, 0.4, 0.68, 0.87, 1, 1.25, 1.7, 2.15, pi],
            [0.875, 0.884, 0.864, 0.84, 0.79, 0.758, 0.73, 0.731, 0.733],
        )
    v = np.linspace(0.005, 1, 11)[:, None]
    th = v * np.arccos(clamp((hem - center[1]) / 0.226 + 0.5) * 2 - 1)
    ray = np.stack([np.sin(th) * np.sin(a), np.cos(th), np.sin(th) * np.cos(a)], 2)
    dist = np.min(-(planes[:, -1] + planes[:, :3] @ center) / np.maximum(0.00001, ray @ planes[:, :3].T), 2)
    q = center + ray * dist[:, :, None]
    wave = np.sin(13 * a + 2 * v) + 0.56 * np.sin(24 * a - 3 * v)
    pad = 0.008 + 0.004 * (1 - v) + (0.006 if d else 0) + 0.0013 * wave * v
    pad += 0.004 * bell((u - 1.64) / 0.34) * v
    if g:
        pad += 0.009 * bell((v - 0.68) / 0.21) * bell((a + 0.42) / 0.68)
        pad -= 0.0003 * v * bell((u - 1.52) / 0.5)
    q += ray * pad[:, :, None]
    q[:, :, 1] += (1 - v**2) * (0.009 if g else 0.014) + 0.012 * bell((v - 0.57) / 0.24) * bell(
        (a - 0.28) / 1.1
    )
    q[:, :, 0] += (1 - v**2) * (-0.006 if g else 0.013)
    q[:, :, 2] -= (1 - v) ** 2 * 0.016
    if d:
        q[:, :, 1] -= 0.018 * (1 - v) ** 1.3
        q[:, :, 0] += 0.003 * np.sin(a) * v
        q[:, :, 1] -= 0.004 * bell((u - 0.34) / 0.28) * v**2
    else:
        q[:, :, 1] -= (0.007 if g else 0.004) * (1 - v)
        q[:, :, 1] += 0.007 * bell((v - 0.75) / 0.17) * bell((a + 0.31) / 0.97)
        if g:
            q[:, :, 1] -= 0.006 * bell((a - 0.44) / 0.52) * bell((v - 0.88) / 0.2)
            q[:, :, 0] -= 0.001 * bell((v - 0.48) / 0.42)
    if not d:
        q[:, :, 0] += (-0.004 if g else 0.004) * bell((v - 0.56) / 0.21) * bell((a + 0.16) / 1.04)
        q[:, :, 1] += (-0.005 if g else -0.004) * bell((v - 0.2) / 0.32)
        q[:, :, 1] -= 0.004 * bell((a - (0.58 if g else -0.59)) / 0.166) * bell((v - 0.69) / 0.36)
        q[:, :, 2] += 0.0023 * np.sin(20 * a + v * 4) * bell(a / 0.98) * v
        q[:, :, 1] += 0.002 * np.cos(21 * a + 3 * v) * bell(a / 0.92) * v
        q[:, :, 1] -= 0.007 * bell((u - 1.13) / 0.1) * v**4
    if not d:
        q[:, :, 1] -= (0.012 if g else 0.014) * smooth((q[:, :, 1] - 0.872) / 0.06)
        q[:, :, 0] = 0.009 + (q[:, :, 0] - 0.009) * (1 - 0.058 * smooth((q[:, :, 1] - 0.798) / 0.073))
        q[:, :, 2] -= 0.006 * bell(a / 0.84) * bell((v - 0.62) / 0.36)
        q[:, :, 1] += 0.0045 * bell(a / 0.68) * v**4 + 0.002 * np.sin(18 * a + v * 3) * v**3
        q[:, :, 1] += 0.008 * bell((u - 1.12) / 0.28) * v**3
    else:
        q[:, :, 1] -= 0.007 * smooth((q[:, :, 1] - 0.883) / 0.067)
        q[:, :, 1] += 0.003 * bell((a + 0.34) / 0.42) * v**2
        q[:, :, 1] -= 0.006 * bell((a - 0.54) / 0.29) * v**3
        q[:, :, 2] -= 0.006 * bell(a / 0.78) * v**4
        q[:, :, 1] += 0.0045 * bell((a + 0.18) / 0.14) * v**4
    q = np.concatenate([q, q[-1:] - ray[-1:] * 0.018])
    U = np.broadcast_to(0.5 + a / (2 * pi), q.shape[:2])
    V = np.tile(np.r_[v.ravel(), 1.02][:, None], (1, q.shape[1]))
    uv = np.stack(
        (
            U + (0.13 if g else -0.116 if not d else 0.04) * V * bell(a / 1.37) + 0.04 * V * np.sin(a + 0.65),
            V * 0.94,
        ),
        2,
    )
    n = unit(np.cross(np.gradient(q, axis=0), np.gradient(q, axis=1)))
    return q, n, uv


class Actor:
    def __init__(s, w, repair=True, deepen=True):
        s.role = w
        s.skin = A([0.645, 0.398, 0.292] if w == "G" else skin[w])
        s.lip = A(
            [0.76, 0.325, 0.273] if w == "D" else [0.469, 0.214, 0.162] if w == "G" else [0.703, 0.36, 0.292]
        )
        if w == "G" and deepen:
            s.skin *= [0.88, 0.865, 0.87]
            s.lip *= [0.91, 0.90, 0.905]
        s.w = w
        s.d = w == "D"
        s.r = Cast(w)
        s.hair = hair(w, s.r.geo[0][0])
        s.orig = s.r.geo[0][0]
        for k in [0, 2, 3, 6]:
            im = s.r.im[k]
            if k == 0:
                a = repaint(A(im).astype(float), w, repair)
                a[:, :, :3] *= dict(M=[1.065, 0.935, 0.836], G=[1.084, 0.925, 0.785], D=[1.01, 0.915, 0.83])[
                    w
                ]
                if w == "G" and deepen:
                    a[:, :, :3] *= [0.886, 0.871, 0.88]
                if w == "G" and os.getenv("OLD_CAST"):
                    a[:, :, :3] *= A([1.23, 1.06, 0.94]) / [1.084, 0.925, 0.785]
                    skin[w] = [0.71, 0.457, 0.349]
                im = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))

            register(w + str(k), eyes(w) if k in (2, 3) else im)
        b, z = s.r.pose("Idle")
        s.legs = s.r.deform(6, z)
        s.base = b["head"][:3, 3]

    def head(s, b, H, R, jaw=0, smile=0, blink=0, brow=0, gaze=(0, 0), hiss=0, sway=0, rounding=0, wide=0):
        w = s.w
        d = s.d

        def world(p):
            return (p - pivot) @ R.T + H

        p, n, uv, j, wt, f = s.r.geo[0]
        p = p.copy()
        x, y, z = p.T.copy()
        f = f[(y[f].min(1) > 0.669)]
        eye = 0.810 if d else 0.816
        my = 0.741 if d else 0.745
        mx = 0.007 if d else 0.005
        mz = 0.174 if d else 0.155
        dx = x - mx
        dy = y - my
        mouth = smooth((z - mz + 0.063) / 0.04) * bell((dx / 0.044) ** 2)
        pull = bell(dy / 0.023) * mouth
        p[:, 1] += smile * 0.008 * pull * bell((abs(dx) - 0.026) / 0.014)
        p[:, 0] += (smile * 0.24 + 0.15 * wide - 0.22 * rounding) * pull * dx
        p[:, 2] += 0.005 * rounding * pull
        p[:, 1] -= jaw * 0.013 * mouth * smooth((0.001 - dy) / 0.006)
        p[:, 2] -= jaw * 0.005 * mouth * smooth((-dy) / 0.014)
        p[:, 1] += (
            smile
            * 0.004
            * bell((abs(dx) - 0.043) / 0.02)
            * bell((dy - 0.033) / 0.024)
            * smooth((z - 0.082) / 0.02)
        )
        if w == "G":
            p[:, 0] += 0.084 * dx * bell((y - 0.723) / 0.035) * smooth((abs(dx) - 0.02) / 0.032)
            p[:, 1] -= 0.003 * bell((y - 0.707) / 0.019)
        if d:
            p[:, 0] -= 0.087 * dx * bell((y - 0.731) / 0.036)
            p[:, 2] -= 0.0045 * bell((y - 0.78) / 0.021) * bell(dx / 0.017)
            p[:, 1] += 0.004 * bell((y - 0.693) / 0.019) * smooth((z - 0.096) / 0.035)
            p[:, 1] += 0.002 * bell((y - 0.782) / 0.017) * smooth((z - 0.13) / 0.03)
            blink = 0.12 + 0.88 * blink
        e = y - eye + 0.051 * dx
        lid = bell((abs(dx) - 0.031) / 0.017) * smooth((z - 0.086 - 0.022 * d) / 0.027)
        p[:, 1] -= blink * lid * np.clip(e / 0.006, -1, 1) * 0.0081 * bell(e / 0.016)
        p[:, 1] += brow * 0.0072 * lid * bell((e - 0.024) / 0.014) * (1 - 0.47 * np.sign(dx))
        col = 1 - 0.22 * bell((y - 0.675) / 0.036) - 0.13 * bell((y - 0.868) / 0.021)
        col += (
            0.081 * bell((abs(dx) - 0.044) / 0.018) * bell((y - 0.788) / 0.016)
            - 0.075 * bell((y - 0.809) / 0.009) * bell((abs(dx) - 0.038) / 0.023)
            - 0.06 * bell((abs(dx) - 0.054) / 0.022) * bell((y - 0.754) / 0.017)
        ) * smooth((z - 0.07) / 0.035)
        neck = smooth((0.728 - y) / 0.046) * (1 - smooth((z - 0.088) / 0.035))
        p[:, 0] = mx + (p[:, 0] - mx) * (1 - 0.85 * neck)
        p[:, 2] = 0.037 + (p[:, 2] - 0.037) * (1 - 0.85 * neck)
        scalp = smooth((y - 0.847) / 0.031)
        p[:, 0] -= 0.054 * dx * scalp
        p[:, 1] -= 0.006 * scalp
        if not d:
            p[:, 0] -= 0.066 * dx * smooth((y - 0.803) / 0.064)
            p[:, 1] -= 0.008 * smooth((y - 0.875) / 0.05)
            p[:, 2] -= 0.006 * bell(dx / 0.083) * scalp * smooth((z - 0.042) / 0.068)
        else:
            p[:, 1] += 0.007 * smooth((0.728 - y) / 0.045)
            p[:, 0] += dx * 0.033 * bell((y - 0.762) / 0.041)
        p[:, 1] += 0.0025 * bell((y - 0.706) / 0.017) * smooth((z - 0.066) / 0.035)
        b.add(world(p), n @ R.T, uv, f, np.repeat(col[:, None], 3, axis=1), s.role + "0", 1)
        for k in (2, 3):
            pp, nn, uu, _, _, ff = s.r.geo[k]
            ct = pp.mean(0)
            pos = pp - ct
            uu = (pos[:, [0, 1]] - [gaze[0] * 0.00034, gaze[1] * 0.000224 - 0.0002]) * [28, -28] + 0.5
            if not d:
                # Centre the iris within the lid aperture without moving the globe.
                uu[:, 0] -= 28 * (0.0011 if k == 2 else -0.00165)
            # Rounded lid aperture narrows into a short, bowed crease.
            lid_curve = 1.0 - 0.21 * np.minimum(1.0, (pos[:, 0] / 0.014) ** 2)
            pos[:, 1] *= (1 - 0.98 * blink) * lid_curve
            pos[:, 1] -= 0.0011 * blink * lid_curve
            pos[:, 2] -= 0.003 * blink
            b.add(world(pos + ct), nn @ R.T, uu, ff, [1, 0.86, 0.84], s.role + str(k), 2)
        a = np.linspace(-1, 1, 17)
        kiss = rounding
        x = (
            a
            * (1 - 0.32 * kiss + 0.18 * wide)
            * (0.0218 + 0.0049 * smile + 0.0016 * hiss - 0.0027 * jaw * (1 - hiss))
        )
        y = my + smile * 0.0076 * a * a - 0.00037 * a * a + 0.0005
        z = mz + 0.001 + 0.007 * kiss - (0.0105 if d else 0.0107) * a * a
        curve = (1 - a * a) ** 0.66
        cupid = bell((abs(a) - 0.255) / 0.19)
        height = (0.00030 + 0.014 * jaw + 0.00068 * max(smile, 0)) * curve
        upper = y + 0.12 * height + 0.00065 * cupid
        lower = y - height - 0.00023

        def strip(y0, y1, z0, z1, c0, c1, mode=2):
            def row(yy, zz):
                return np.stack([x + mx, yy, z + zz], 1)

            col = np.stack([np.broadcast_to(c0, (len(x), 3)), np.broadcast_to(c1, (len(x), 3))])
            q = np.stack([row(y0, z0), row(y1, z1)])
            b.grid(world(q), col, m=mode, n=np.broadcast_to(R[:, 2], q.shape))

        strip(upper, lower, 0.0011, 0.0011, [0.106, 0.034, 0.026], [0.185, 0.041, 0.042])
        vis = float(smooth((jaw + max(0, smile) * 0.24 - 0.08) / 0.24))
        side = (0.72 + 0.28 * curve - 0.06 * np.maximum(0, np.cos(20 * a)) ** 4)[:, None]
        ivory = (A([0.14, 0.046, 0.034]) + A([0.655, 0.651, 0.583]) * vis) * side
        strip(
            upper - 0.018 * height,
            upper
            - height
            * (
                0.056
                + min(0.45, max(0, smile) * 0.17 + jaw * 0.214 + hiss * 0.31 + wide * 0.12 - 0.05 * rounding)
            )
            * (1 - 0.49 * a**2),
            0.00125,
            0.0015,
            ivory * 0.62,
            ivory,
        )
        strip(
            lower + height * jaw * 0.164, lower, 0.0016, 0.0014, [0.29, 0.085, 0.089], [0.255, 0.058, 0.048]
        )
        lip = s.lip
        outer = (0.0031 + 0.0014 * cupid + 0.00065 * d) * curve
        strip(upper + outer, upper, 0.0001, 0.0019, lip * 0.845, lip * 0.628, 0)
        strip(lower, lower - (0.00275 + 0.001 * d) * curve, 0.00185, 0.0025, lip * 0.805, lip * 1.104, 0)
        strip(
            lower - (0.00275 + 0.001 * d) * curve,
            lower - (0.0053 + 0.0012 * d) * curve,
            0.0025,
            -0.002,
            lip * 1.104,
            lip * 0.773,
            0,
        )
        q, n, uv = s.hair
        roots = np.ones_like(q)
        if w == "M":
            roots[-4:] *= A([0.98, 0.93, 0.88, 0.69])[:, None, None]
            edge = 0.04 + 0.16 * (0.5 + 0.5 * np.sin(np.arange(len(q[0])) * 8.54))
            roots[-2] *= 1 + edge[:, None] * [1.6, 1.32, 1.26]
        b.grid(world(q), roots, s.role + "hair", 3, n=n @ R.T, uv=uv)
        if not d:
            for ii in range(8):
                v = np.linspace(0, 1, 6 if w == "M" else 9)[:, None]
                u = np.linspace(-1, 1, 4)[None, :]
                I = (0.31 + 0.657 * v) * 10
                J = 18 + (ii - 3.5) * 1.19 + u * 0.77 + (-2.13 if w == "G" else 1.8) * (1 - v)
                if w == "M":
                    start = [-0.72, -0.55, -0.41, -0.24, -0.07, 0.18, 0.38, 0.58][ii]
                    u = np.linspace(-1, 1, 5)[None, :]
                    I = (len(q) - 2) * (0.12 + 0.875 * v)
                    angle = (
                        start + 0.74 * (1 - v) + 0.18 * np.sin(v * pi) + u * (0.13 + 0.082 * np.sin(v * pi))
                    )
                    J = np.interp(angle, fringe_angles, np.arange(q.shape[1]))
                i = I.astype(int)
                j = J.astype(int)

                def blend(g):
                    a = (I - i)[:, :, None]
                    d = (J - j)[:, :, None]
                    return (1 - a) * (g[i, j] * (1 - d) + g[i, j + 1] * d) + a * (
                        g[i + 1, j] * (1 - d) + g[i + 1, j + 1] * d
                    )

                normal = unit(blend(n))
                off = (0.0065 * (1 - u * u) + 0.002 * np.sin(ii * 4)) * (np.sin(v * pi)) - 0.0025
                if w == "M":
                    off = (0.0072 + 0.0015 * sin(ii * 7)) * (1 - u * u) * np.sin(v * pi) ** 0.65 - 0.00135
                    normal = unit(normal + 0.42 * u[:, :, None] * unit(np.gradient(blend(q), axis=1)))
                strand = blend(q) + normal * off[:, :, None]
                b.grid(
                    world(strand),
                    [0.949 + 0.052 * (ii % 4)] * 3,
                    s.role + "hair",
                    3,
                    uv=blend(uv),
                    n=normal @ R.T,
                )
        if d and s.role in "DSVI":
            a = np.linspace(0.87, 2 * pi - 0.87, 31)[None, :]
            v = np.linspace(0, 1, 10)[:, None]
            u = np.sin(a)
            cz = np.cos(a)
            front = np.maximum(0, cz)
            x = (
                0.011
                + (0.107 + 0.024 * v + 0.007 * np.sin(8 * v + 3 * a) + 0.004 * np.cos(15 * a + v * 5)) * u
            )
            y = 0.864 - v * (0.36 + 0.04 * cz + 0.011 * np.cos(a * 9))
            z = 0.066 + 0.13 * cz - 0.03 * v + 0.004 * np.cos(a * 11 - v * 5) + v**2 * front * 0.188
            q = np.stack([x, y, z], 2)
            q[:, :, 0] -= 0.031 * u * bell(v / 0.14)
            q[:, :, 2] -= 0.011 * cz * bell((v - 0.24) / 0.20)
            q[:, :, 2] -= 0.064 * cz * bell(v / 0.14)
            q[:, :, 1] += 0.015 * bell(v / 0.17)
            q = world(q)
            q[:, :, 0] += v * v * sway
            b.grid(q, [0.95, 0.95, 0.95], s.role + "hair", 3, flip=True)
            for sign in [-1, 1]:
                v = np.linspace(0, 1, 12)[:, None]
                u = np.linspace(-1, 1, 5)[None, :]
                X = 0.011 + sign * (
                    0.036
                    + 0.052 * np.sin(np.minimum(1, v * 3.8) * 1.55)
                    + 0.004 * np.sin(v * 10)
                    + 0.019 * v
                    + u * 0.021 * (1 - v**4)
                )
                Y = 0.912 - v * (0.37 + 0.012 * sign) + 0.014 * u
                Z = 0.121 + 0.016 * np.cos(v * 6 + sign) - 0.036 * v + 0.008 * (1 - u**2) - 0.015 * u
                Z += 0.061 * v**2
                q = world(np.stack(np.broadcast_arrays(X, Y, Z), 2))
                q[:, :, 0] += sway * v * v
                b.grid(
                    q,
                    [1.25, 1.16, 1.11],
                    s.role + "hair",
                    3,
                    uv=np.stack(np.broadcast_arrays(0.25 + 0.063 * u, v), 2),
                    flip=sign == 1,
                )
                ear = world(A([0.012 + 0.086 * sign, 0.767, 0.076]))
                tube(b, [ear, ear + [0, -0.028, 0]], 0.0016, [1, 0.74, 0.3], m=7, res=6)
                ball(b, ear + [0, -0.029, 0], 0.005, [1, 0.83, 0.51], m=7, res=8)
