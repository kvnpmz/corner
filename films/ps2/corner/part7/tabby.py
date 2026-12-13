"""A little ginger shorthair. Pose origin on the surface under its belly."""

from stage import A, ball, tube, rot, np, unit
from motion import mix, ease

ginger = A([1.08, 0.542, 0.216])
rust = A([0.656, 0.245, 0.134])
sock = A([1.12, 1.025, 0.836])
ink = [0.183, 0.093, 0.071]
nose = [0.724, 0.279, 0.248]


def cat(b, origin, heading=0, look=0, sit=1, lift=0, eyes=0, pace=0):
    body = rot(0, heading)

    def tr(v):
        return A(v) @ body.T + origin

    def lump(p, r, c=ginger, n=8, ang=0):
        ball(b, tr(p), r, c, "tee", res=n, R=body @ rot(0, ang))

    # Hocks, socks and two little paws tucked under the chin.
    for s in (-1, 1):
        for k in (-1, 1):
            y = 0.011 + (1 - sit) * 0.018 * max(0, s * k * np.sin(pace))
            z = k * (0.071 - 0.031 * sit) + s * 0.023 * (1 - sit) * np.cos(pace)
            x = s * (0.036 + 0.002 * sit)
            tube(
                b,
                tr([[x, 0.085 - 0.026 * sit, k * 0.066], [x, y + 0.028, z - 0.008], [x, y, z]]),
                [0.028, 0.019, 0.013],
                ginger,
                "tee",
                res=6,
            )
            lump([x, y, z + 0.015], [0.019, 0.014, 0.03], sock, 6)
    c = 0.105 - 0.046 * sit
    lump([-0.015 * sit, c, -0.019], [0.069 + 0.018 * sit, 0.065, 0.119 - 0.022 * sit], ginger, 12)
    lump([-0.015 * sit, c - 0.013, 0.057], [0.056, 0.054, 0.049], sock)
    lump([-0.02 * sit, c - 0.013, -0.071], [0.071, 0.068, 0.07], ginger * 0.93, 8)
    # Tapering saddle stripes, following the expanding rib cage.
    for z in [-0.064, -0.03, 0.003, 0.029]:
        a = np.linspace(-1.33, 1.3, 9)
        r = np.sqrt(1 - ((z + 0.019 + 0.009 * np.cos(2 * a)) / (0.119 - 0.022 * sit)) ** 2) * 0.98
        path = np.stack(
            [
                (0.069 + 0.018 * sit) * r * np.sin(a) - 0.015 * sit,
                c + 0.064 * r * np.cos(a),
                z + 0.009 * np.cos(2 * a),
            ],
            1,
        )
        tube(b, tr(path), 0.001 + 0.0065 * np.cos(a), rust, "tee", res=4, axis=body[:, 2])
    # Tail settles in a loop around the back and comes to rest near the paws.
    tail = mix(
        [
            [0, 0.092, -0.12],
            [-0.019, 0.132, -0.17],
            [-0.032, 0.204, -0.203],
            [-0.02, 0.258, -0.185],
            [0.009, 0.278, -0.171],
            [0.029, 0.264, -0.157],
            [0.036, 0.244, -0.151],
        ],
        [
            [-0.02, 0.055, -0.104],
            [-0.077, 0.043, -0.104],
            [-0.108, 0.03, -0.043],
            [-0.107, 0.027, 0.024],
            [-0.069, 0.023, 0.078],
            [-0.042, 0.026, 0.104],
            [0.014, 0.03, 0.105],
        ],
        sit,
    )
    # Transport one profile down the curve. Adjacent bands share a ring.
    tangent = unit(np.gradient(tail, axis=0))
    normal = []
    axis = np.array([1.0, 0.0, 0.0])
    for direction in tangent:
        axis = unit(axis - direction * np.dot(axis, direction))
        normal.append(axis)
    a = np.linspace(0, 2 * np.pi, 8)[None, :, None]
    normals = A(normal)[:, None] * np.cos(a) + np.cross(tangent, normal)[:, None] * np.sin(a)
    tail_rings = tr(tail[:, None, :] + normals * A([0.018] * 6 + [0.013])[:, None, None])
    for i, col in enumerate((ginger, rust, ginger, rust, ginger, sock)):
        b.grid(tail_rings[i : i + 2], col, "tee", n=normals[i : i + 2] @ body.T)
    lump(tail[-1], 0.013, sock, 6)
    center = tr([0.015 * sit, c + 0.024 + lift * 0.046, 0.09 - 0.028 * sit])
    H = body @ rot(10 - 20 * lift, look, -9 * sit * (1 - lift))

    def face(v):
        return A(v) @ H.T + center

    def dot(p, r, col, n=6):
        ball(b, face(p), r, col, "tee", res=n, R=H)

    dot([0, 0, 0], [0.068, 0.057, 0.058], ginger, 12)
    for s in (-1, 1):
        ear = rot(-6 + 20 * lift, 0, -s * (27 - 20 * lift))

        def tip(v):
            return face(A(v) @ ear.T + [s * 0.04, 0.032, -0.007])

        for depth, scale, col in [(0, 1, ginger), (0.004, 0.68, [0.818, 0.328, 0.225])]:
            pts = tip(
                A([[-0.029, 0, 0.023], [0.029, 0, 0.023], [0.003 * s, 0.065, 0.001], [0, 0.012, -0.025]])
                * scale
                + [0, 0.007 * (1 - scale), depth + 0.010 * (1 - scale)]
            )
            for i, j, k in [(0, 1, 2), (0, 2, 3), (1, 3, 2)]:
                tri = pts[[i, j, k]]
                normal = unit(np.cross(tri[1] - tri[0], tri[2] - tri[0]))
                b.add(tri, np.tile(normal, (3, 1)), np.zeros((3, 2)), [[0, 1, 2]], col)
        dot([s * 0.015, -0.015, 0.051], [0.024, 0.019, 0.014], sock, 8)
        dot([s * 0.026, 0.008, 0.053], [0.011, 0.002 + 0.011 * eyes, 0.004], ink, 8)
        if eyes > 0.32:
            dot([s * 0.026, 0.009, 0.057], [0.006, 0.008 * eyes, 0.002], [0.643, 0.791, 0.454])
            dot([s * 0.026, 0.009, 0.059], [0.003, 0.009 * eyes, 0.0014], ink)
            dot([s * 0.026 - 0.002, 0.014, 0.061], 0.0026, sock, 4)
        for j in (-1, 1):
            tube(
                b,
                face(
                    [
                        [s * 0.024, -0.016, 0.065],
                        [s * 0.053, -0.014 + 0.008 * j, 0.064],
                        [s * 0.091, -0.017 + 0.016 * j, 0.055],
                    ]
                ),
                [0.0017, 0.0012, 0.0004],
                sock,
                res=3,
            )
        for j in (0, 1):
            tube(
                b,
                face(
                    [
                        [s * 0.061, 0.003 - j * 0.009, 0.022],
                        [s * 0.051, -0.002 - j * 0.01, 0.038],
                        [s * 0.04, -0.004 - j * 0.01, 0.046],
                    ]
                ),
                [0.003, 0.004, 0.0007],
                rust,
                res=4,
            )
    for j in [-1, 0, 1]:
        tube(
            b,
            face(
                [
                    [j * 0.019, 0.048, 0.024],
                    [j * 0.016, 0.039, 0.04],
                    [j * 0.012, 0.02 + 0.008 * abs(j), 0.055],
                ]
            ),
            [0.003, 0.005, 0.0005],
            rust,
            res=4,
        )
    dot([0, -0.008, 0.066], [0.009, 0.006, 0.005], nose)
    dot([0, -0.03, 0.047], [0.017, 0.01, 0.013], sock)


def pose(f, noon):
    # Paws cover the distance across the quilt, tuck, then spring to the far side.
    d = f - noon
    stride = ease(d, -5, 17)
    sit = ease(d, 11, 24)
    alert = ease(d, 35, 43)
    exit = ease(d, 43, 61)
    blink = (1 - ease(d, 15, 21)) + ease(d, 34, 37)
    center = A(
        [
            -0.07 + 0.031 * stride - 0.62 * exit,
            0.916
            + 0.036 * stride
            + 0.008 * (1 - stride) * np.sin(0.91 * d)
            + 0.003 * np.cos(0.279 * d)
            + 0.133 * np.sin(np.pi * exit)
            - 0.25 * exit,
            0.617 - 0.403 * stride - 0.026 * exit,
        ]
    )
    heading = 175 - 72 * ease(d, 9, 23) + 165 * ease(d, 41, 56)
    return (center, heading, -39 - 11 * sit + 19 * alert, sit * (1 - ease(d, 44, 56)), alert, blink, 0.61 * d)
