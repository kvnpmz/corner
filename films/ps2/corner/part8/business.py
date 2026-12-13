from diner import *
from tailor import *
from scipy.spatial.transform import Rotation


def bagpos(t):
    return keys(
        t,
        [
            (-198, 1.44, 1.048, 0.01),
            (-181, 1.051, 1.047, 0.016),
            (-173, 1.031, 1.039, 0.016),
            (-165, 0.844, 1.037, 0.032),
            (-153, 0.451, 0.948, 0.074),
            (-149, 0.382, 0.913, 0.076),
            (-138, -0.108, 0.888, 0.113),
            (-131, -0.345, 0.824, 0.14),
            (-119, -0.425, 0.702, 0.156),
            (-117, -0.425, 0.707, 0.156),
            (-113, -0.425, 0.703, 0.156),
        ],
    )


def meal(t):
    return keys(
        t,
        [
            (-40, 1.44, 1.052, 0.019),
            (-26, 1.009, 1.023, 0.016),
            (-20, 0.994, 1.021, 0.015),
            (-9, 0.732, 0.996, 0.063),
            (2, 0.577, 0.893, 0.087),
            (54, 0.57, 0.879, 0.083),
            (78, 0.434, 0.97, 0.097),
            (99, 0.431, 0.975, 0.095),
            (117, 0.535, 0.899, 0.079),
            (180, 0.534, 0.891, 0.076),
            (241, 0.534, 0.875, 0.074),
            (350, 0.544, 0.864, 0.069),
        ],
    )


def ticket(t, H, R):
    P = bagpos(t) + [0, 0.016, -0.066]
    # Affixed to the inward face. The gripping corner travels behind the lapel.
    inside = H + R @ [-0.106, -0.313, 0.047]
    target = H + R @ [-0.115, -0.192, 0.153]
    pos = mix(P, [-0.399, 0.922, 0.084], ease(t, -112, -92))
    pos[2] -= 0.019 * pulse(t, -104, 5)
    pos = mix(pos, [-0.399, 0.946, 0.169], ease(t, -93, -78))
    pos = mix(pos, target, ease(t, -77, -61))
    q = mix(pos, inside, ease(t, -60, -46))
    q[2] = mix(pos, inside, ease(t, -53, -46))[2]
    return q


def ticket_mesh(b, P, t):
    u, v = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, 1, 13))
    curl = (0.012 * np.sin(v * 2.65) + 0.006 * u**2) * ease(t, -113, -98) * (1 - ease(t, -95, -82))
    amt = ease(t, -62, -46)
    q = np.stack([-u * 0.041, -v * 0.064, curl - 0.002 * u * u], 2)
    q[:, :, 2] -= 0.093 * np.clip((v + amt * 2.2 - 0.7) * 1.6, 0, 1) * ease(t, -64, -59)
    q = q @ rot(12 * ease(t, -110, -98) * (1 - ease(t, -81, -71))).T + P
    b.grid(q, [1.18] * 3, "till")
    b.grid(q + [0, 0, 0.00023], cream, "kraft", flip=True)


def sack(b, P, t):
    base = A([[-1, -1], [0, -1], [1, -1], [0.82, 0], [1, 1], [0, 1], [-1, 1], [-0.82, 0], [-1, -1]])
    rings = []
    for i, (y, w, d) in enumerate(
        [
            (-0.129, 0.082, 0.059),
            (-0.115, 0.086, 0.063),
            (-0.035, 0.086, 0.061),
            (0.014, 0.087, 0.062),
            (0.053, 0.084, 0.059),
            (0.093, 0.081, 0.038),
            (0.108, 0.082, 0.013),
            (0.122, 0.082, 0.014),
            (0.119, 0.081, 0.018),
            (0.101, 0.082, 0.018),
        ]
    ):
        x, z = base.T
        stress = ease(t, -182, -174) - ease(t, -126, -114)
        rings.append(
            np.stack(
                [
                    w * x,
                    y + 0.003 * np.cos(6 * x + i * z) + 0.009 * stress * x * max(0, y / 0.122),
                    d * z + 0.002 * np.sin(4 * x + 3 * i),
                ],
                1,
            )
        )
    b.grid(A(rings) + P, [1.1, 0.769, 0.468], "kraft")
    box(b, P + [0, -0.125, 0], [0.081, 0.003, 0.058], buff, "kraft")
    for s in [-1, 1]:
        panel(b, P + [0, -0.002, 0.064 * s], 0.073, 0.029, rot(0, 90 - 90 * s), "logo", m=10)
        for y in [-0.09, -0.081]:
            box(b, P + [0, y, 0.063 * s], [0.083, 0.002, 0.001], red)
    # Closed pack keeps the three wrapped singles stacked on its base.
    for i in range(3):
        box(b, P + [0, -0.089 + i * 0.067, 0], [0.069, 0.032, 0.054], cream, "paper")


def fingers(b, paths, c, axis=None):
    for j, q in enumerate(paths):
        r = 0.0102 if j < 4 else 0.0145
        tube(b, q, np.linspace(1.12, 0.78, len(q)) * r, c, "hide", res=6, axis=axis)
        ball(b, q[-1], r * 0.82, c, res=7)


def grip(b, P, s, c, width=0.082, d=0.061, loose=0, below=0):
    # Local frame, four fingers around far edge and opposed thumb.
    def tr(x, y, z):
        return P + [s * x, y, z]

    p = tr(width + 0.021, -0.006, -0.014)
    w = tr(width + 0.036, -0.041, -0.049)
    ball(b, p, [0.025, 0.047, 0.045], c, "hide", res=8)
    tube(b, [w, p], [0.027, 0.031], c, "hide", res=8)
    paths = []
    for i in range(4):
        y = 0.029 - 0.019 * i
        paths.append(
            [
                tr(width + 0.021, y, 0.001),
                tr(width + 0.014, y, d - 0.014),
                tr(width + 0.006 + loose * 0.015, y, d + 0.006),
                tr(width - 0.014, y, d + 0.01 + loose * 0.023),
                tr(width - 0.026 + i * 0.002, y - 0.004, d + 0.008 + loose * 0.04),
            ]
        )
    paths.append(
        [
            tr(width + 0.021, 0.01, -0.018),
            tr(width + 0.019, 0.027, -d + 0.003),
            tr(width - 0.001, 0.04, -d - 0.012 - loose * 0.016),
            tr(width - 0.024, 0.028, -d - 0.011 - loose * 0.025),
        ]
    )
    fingers(b, paths, c, [0, 1, 0])
    return w


def pinch(b, P, s, c, spread=0):
    a = P + [s * 0.069, -0.029, 0.015]
    w = a + [s * 0.042, -0.036, -0.015]
    ball(b, a, [0.045, 0.034, 0.023], c, "hide", res=8)
    tube(b, [w, a], [0.026, 0.031], c, "hide", res=7)
    paths = []
    for i in range(4):
        y = -0.017 * i
        paths.append(
            [
                a + [s * -0.01, 0.022 + y, 0],
                P + [s * 0.036, y, 0.021],
                P + [s * 0.013, y, 0.011 + spread],
                P + [s * 0.003, y - 0.003, 0.009 + spread],
            ]
        )
    paths.append(
        [
            a + [0, 0.004, -0.01],
            P + [s * 0.049, 0.002, -0.014],
            P + [s * 0.023, 0.01, -0.016 - spread],
            P + [s * 0.005, 0.001, -0.012 - spread],
        ]
    )
    fingers(b, paths, c)
    return w


def support(b, P, c, loose=0):
    a = P + [-0.027, -0.023, 0]
    w = P + [-0.091, -0.041, -0.011]
    tube(b, [w, a], [0.028, 0.033], c, "hide", res=7)
    ball(b, a, [0.057, 0.027, 0.041], c, "hide", res=8)
    paths = []
    for i in range(4):
        z = 0.028 - 0.019 * i
        paths.append(
            [
                a + [0.014, 0, z],
                P + [0.037, -0.014, z],
                P + [0.065, -0.009, z],
                P + [0.079, 0.002 - loose * 0.023, z],
            ]
        )
    paths.append(
        [
            a + [-0.029, 0, -0.015],
            P + [-0.061, 0.007, -0.046],
            P + [-0.047, 0.028, -0.067 - loose * 0.009],
            P + [-0.031, 0.042, -0.071 - loose * 0.023],
        ]
    )
    fingers(b, paths, c)
    return w


def worker(b, P, t, special):
    lo, hi = (-26, -20) if special else (-181, -173)
    r = ease(t, hi, hi + 12)
    q = mix(P, [1.69, 1.078, 0.04], r)
    col = [0.855, 0.539, 0.348]
    w = grip(
        b,
        q + [0, 0.05 if not special else 0.002, 0],
        1,
        col,
        0.082 if not special else 0.078,
        0.052 if not special else 0.043,
        r,
    )
    tube(
        b,
        [w, w + [0.084, 0.019, 0.02], w + [0.342, 0.006, 0.073], w + [0.553, 0.134, 0.061]],
        [0.032, 0.04, 0.064, 0.072],
        col,
        "hide",
    )
    tube(
        b,
        [
            w + [0.232, 0.011, 0.057],
            w + [0.244, 0.01, 0.057],
            w + [0.31, 0.006, 0.064],
            w + [0.73, 0.187, 0.04],
            w + [1.56, 0.552, -0.071],
        ],
        [0.068, 0.071, 0.076, 0.106, 0.147],
        red,
        "twill",
    )
    tube(b, [w + [0.249, 0.01, 0.057], w + [0.269, 0.01, 0.058]], 0.073, buff)


def props(b, t, H, R):
    if -198 <= t:
        P = bagpos(t)
        sack(b, P, t)
        if t < -45:
            ticket_mesh(b, ticket(t, H, R), t)
        if t < -160:
            worker(b, P, t, False)
    if t >= -40:
        P = meal(t)
        burger(b, P, openby=0.36 + 0.64 * ease(t, 40, 69))
        if t < -7:
            worker(b, P, t, True)


def card(t):
    return keys(
        t,
        [
            (-237, 0.804, 0.877, 0.098),
            (-232, 0.678, 0.702, 0.078),
            (-225, 0.769, 0.974, 0.067),
            (-217, 1.032, 0.948, 0.21),
            (-214, 1.033, 0.948, 0.21),
            (-202, 0.725, 0.946, 0.038),
            (-194, 0.627, 0.745, -0.031),
        ],
    )


def wheelwrist(s, steer):
    a = radians((144 if s == -1 else 23) + steer)
    return (
        A([0.42, 0.752, 0.205])
        + 0.221 * unit(A([cos(a), 0.91 * sin(a), 0.41 * sin(a)]))
        - 0.083 * unit(A([0, -0.41, 0.91]))
        - [0, 0.036, 0]
    )


def armature(b, w, s, t, H, R, steer, fantasy):
    c = skin[w]
    S = H + R @ [0.189 * s, -0.166, -0.022]
    x = -0.42 if w == "M" else 0.42
    rest = A([x + s * 0.159, 0.612, 0.037])
    W = rest
    P = bagpos(t)
    if w == "G":
        release = -242 if s == 1 else -171
        if s == 1 and -242 <= t < -237:
            W = driving_hand(b, s, steer, ease(t, -242, -237))
        elif t < release:
            W = driving_hand(b, s, steer)
        else:
            if s == 1:
                if t < -193:
                    target = card(t)
                    if t >= -232:
                        box(b, target, [0.041, 0.026, 0.0018], green)
                    if t >= -232:
                        box(b, target + [0.021, 0.004, -0.002], [0.008, 0.006, 0.001], gold)
                    W = pinch(b, target + [-0.027, 0, 0], -1, c)
                else:
                    target = keys(
                        t,
                        [
                            (-193, 0.616, 0.724, 0.018),
                            (-185, 0.87, 0.949, 0.026),
                            (-180, 1.044, 1.018, 0.016),
                        ],
                    )
                    target = mix(target, P + [0, -0.032, 0], ease(t, -185, -180))
                    if t <= -157:
                        W = grip(
                            b, target, -1, c, 0.086, 0.061, 1 - ease(t, -183, -176) + ease(t, -159, -155)
                        )
                    else:
                        q = keys(
                            t,
                            [
                                (-157, 0.521, 0.926, 0.023),
                                (-148, 0.709, 0.854, 0.027),
                                (-132, 0.71, 0.628, 0.047),
                                (-48, 0.71, 0.628, 0.047),
                                (-37, 0.867, 0.949, 0.017),
                            ],
                        )
                        q = mix(q, meal(t) + [0, -0.053, 0], ease(t, -37, -26))
                        W = support(b, q, c, 1 - ease(t, -34, -21))
            else:
                # Take the base, lower his palm, then withdraw behind Marv's fingers.
                q = mix([0.332, 0.909, 0.194], P + [0, -0.129, 0], ease(t, -171, -158))
                q = mix(q, [0.192, 0.632, 0.089], ease(t, -138, -123))
                q[1] -= 0.05 * pulse(t, -133, 3) * ease(t, -138, -133)
                if t < 120:
                    W = support(b, q, c, 1 - ease(t, -171, -158) + ease(t, -138, -127))
                else:
                    lap = H + R @ [-0.122, -0.204, 0.121]
                    touch = ease(t, 146, 182) - ease(t, 196, 218)
                    q = mix([0.212, 0.656, 0.089], lap + [0, 0.019 * pulse(t, 189, 5), 0], touch)
                    q[2] += 0.081 * np.sin(touch * pi)
                    W = pinch(b, q, -1, c, 0.01 * (1 - touch))
    else:
        q = mix(rest + [0.119 * -s, 0.041, 0.049], [-0.42 + s * 0.039, 0.87, 0.091], fantasy)
        q = mix(q, P + [s * 0.006, -0.043, 0], ease(t, -153, -137))
        q[1] -= 0.128 * pulse(t, -146, 3.8) if -153 < t < -137 else 0.0
        if t < -118:
            if t < -152:
                W = mix(rest, [-0.42 + s * 0.123, 0.84, 0.072], fantasy)
                hand(b, W, rot(89 - 21 * fantasy, -s * 40, s * (47 - 18 * fantasy)), c, "loose", s)
            else:
                if s < 0:
                    q = mix(rest + [0.119, 0.041, 0.049], q, ease(t, -144, -135))
                W = grip(b, q, s, c, 0.083, 0.061, 1 - ease(t, -145, -135))
        else:
            slip = ticket(t, H, R)
            pt = slip + [0.034 * s, 0.05 if s == 1 else 0.045 - 0.094 * ease(t, -98, -81), 0]
            q = mix(P + [s * 0.024, -0.019, -0.052], pt, ease(t, -118, -112))
            letgo = ease(t, -75, -60) if s < 0 else ease(t, -52, -35)
            q = mix(q, P + [s * 0.058, 0.008, -0.065], letgo)
            if s == 1:
                q[2] += 0.15 * ease(t, -53, -46) * (1 - ease(t, -46, -34))
            if s == -1:
                q[2] += 0.055 * pulse(t, -66, 5)
            W = pinch(b, q, s, c, 0.012 * pulse(t, -113, 4) + 0.018 * pulse(t, -48, 4))
    # Elbow pole vector points down and slightly outward. Blend into high sill contact.
    delta = W - S
    length = np.linalg.norm(delta)
    d = unit(delta)
    pole = A([s * 0.27, -1, -0.27])
    pole = unit(pole - d * np.dot(d, pole))
    E = S + delta * 0.51 + pole * np.sqrt(max(0.002, 0.264**2 - (length * 0.5) ** 2))
    if w == "G" and s == 1:
        E[1] = max(E[1], 0.637 + 0.237 * ease(W[0], 0.704, 0.916))
    sleeve(b, w, S, E, W, R, s, "custom")
    return [S, E, W]


def owners(t):
    # Before the window the food and printed slip are inside the kitchen.
    bag = (
        "kitchen"
        if t < -198
        else "worker"
        if t < -180
        else "worker+G"
        if t < -173
        else "G"
        if t < -137
        else "G+M"
        if t < -136
        else "M"
        if t < -119
        else "lap"
    )
    double = "kitchen" if t < -40 else "worker" if t < -26 else "worker+G" if t < -20 else "G"
    receipt = "bag" if t < -112 else "M" if t < -46 else "pocket"
    return dict(
        singles=3, double=double, bag=bag, receipt=receipt, card="G" if -232 <= t < -193 else "stowed"
    )
