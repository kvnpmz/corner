"""Blocking and physical contacts. The two hands share one moving parcel."""

from acting import *
from villa import *


def owners(f):
    u = f - start["give"]
    return dict(
        bag="M",
        bagSingles=2,
        single="M" if u < 14 else "MD" if u < 27 else "D",
        double="G",
        bouquet="D",
        receipt="M",
        ring="trunk",
    )


def positions(f, rows):
    m, g, d = (rows[k] for k in "MGD")
    M, G, D = (r[:3] for r in (m, g, d))
    R, Q, V = (rot(*r[3:6]) for r in (m, g, d))
    u = f - start["give"]
    mid = A([-0.857, 1.218, 5.171]) + [0.002 * sin(u * 0.19), -0.011 * pulse(u, 22, 6), 0]
    offer = M + R @ [-0.193, -0.514 + 0.157 * ease(f, T("eat", -13), T("eat", 23)), 0.298]
    parcel = mix(offer, mid, ease(u, -12, 12))
    parcel = mix(parcel, D + V @ [0.114, -0.349, 0.324], ease(u, 29, 59))
    bag = M + R @ [0.131, -0.511 + 0.013 * sin(f * 0.103), 0.265]
    double = G + Q @ [
        0.047,
        -0.44
        + 0.088 * ease(f, T("here", 31), T("here", 57))
        - 0.074 * ease(f, start["axis"], start["held"] + 30),
        0.329,
    ]
    clear = ease(f, T("eat", -7), T("mint", 30))
    posy = D + V @ [
        -0.136 - 0.123 * clear,
        -0.351 - 0.074 * clear + 0.022 * sin(f * 0.045),
        0.293 + 0.135 * clear,
    ]
    return parcel, bag, double, posy


def single(b, P):
    a = np.linspace(-pi, pi, 23)
    q = []
    for y, r in [
        (-0.044, 0),
        (-0.043, 0.059),
        (-0.028, 0.071),
        (0.016, 0.071),
        (0.037, 0.062),
        (0.044, 0.031),
        (0.052, 0),
    ]:
        rad = r * (1 + 0.058 * np.cos(7 * a + y * 40))
        q.append(np.stack([rad * np.sin(a), y + 0.004 * np.cos(5 * a + 34 * y), rad * np.cos(a)], 1))
    b.grid(A(q) + P, [1.19] * 3, "singlePaper")


def bouquet(b, P):
    spray(b, P + [0, 0.134, 0], 0.124, 774, 9, True)
    tube(b, [P - [0, 0.097, 0], P + [0, 0.107, 0]], 0.022, ivory, "silk", res=7)
    for s in [-1, 1]:
        tube(
            b,
            [P + [0, 0.068, 0], P + [s * 0.063, 0.034, -0.023], P + [s * 0.03, -0.123, -0.031]],
            0.012,
            rose,
            "silk",
            res=5,
        )


def props(b, f, rows, show):
    parcel, bag, double, posy = positions(f, rows)
    if "M" in show:
        sack(b, bag, 0)
    if "D" in show:
        bouquet(b, posy)
    if set(show) & set(owners(f)["single"]):
        single(b, parcel)
    if "G" in show:
        burger(b, double, True, True, 0.44)


def elbow(S, W, s, R, dist=0.302):
    line = unit(W - S)
    pole = R @ [s * 0.37, -0.77, -0.79]
    h = np.sqrt(max(0.0004, dist**2 - (np.linalg.norm(W - S) * 0.5) ** 2))
    return (S + W) * 0.5 + unit(pole - line * (pole @ line)) * h


def arms(b, w, f, row, rows):
    R = rot(*row[3:6])
    H = row[:3]
    tr = lambda p: H + R @ p
    c = skin[w]
    parcel, bag, double, posy = positions(f, rows)
    u = f - start["give"]
    reach = clip("D", "Reach", int(34 * ease(u, -12, 15))) if w == "D" else None
    result = []
    female = w in women
    for s in [-1, 1]:
        S = tr([(0.158 if female else 0.204 if w in "XJ" else 0.19) * s, -0.163, -0.019])
        amp = sin(pi * (f - 31) / 16) * (1 - ease(f, 150, 182)) if w == "G" else 0.18 * sin(f * 0.06 + ord(w))
        W = tr([s * (0.208 if female else 0.234), -0.678, 0.076 + 0.127 * amp * s])
        handR = R @ rot(171, 77 * s)
        custom = False
        style = "loose"
        if w == "M" and s == 1:
            W = grip(b, bag, 1, c)
            custom = True
        if w == "M" and s == -1:
            loose = ease(u, 22, 35)
            move = ease(u, 26, 52)
            P = mix(
                parcel + [0.035 * loose, -0.018 * loose, -0.04 * loose], tr([-0.192, -0.614, 0.244]), move
            )
            W = parcel_hand(b, P, 1, c, loose)
            custom = True
        if w == "G" and s == -1:
            W = support(b, double - [0, 0.053, 0], c)
            custom = True
        if w == "G" and s == 1:
            q = pulse(f, T("how", -38), 15)
            W = mix(W, tr([0.174, -0.338, 0.144]), q)
            handR = R @ rot(171 - 167 * q, 76 - 105 * q, 26 * q)
        if w == "D" and s == -1:
            W = grip(b, posy, 1, c, 0.016, 0.018)
            custom = True
        if w == "D" and s == 1:
            if u >= -38:
                loose = 1 - ease(u, 6, 17)
                P = mix(
                    tr([0.198, -0.593, 0.165]) + [0.099, 0.041, 0.049],
                    parcel + [-0.043 * loose, 0.012 * loose, 0.032 * loose],
                    ease(u, -25, 12),
                )
                P += R @ ((reach[5] - clip("D", "Reach", 0)[5]) * 0.08) * (1 - ease(u, -15, 8))
                W = parcel_hand(b, P, -1, c, loose)
                custom = True
            else:
                q = (
                    ease(f, start["sisters"] - 14, start["sisters"] + 24)
                    - ease(f, T("look", -29), T("look", 6))
                    + ease(f, start["straighten"] - 22, start["straighten"] + 9)
                    - ease(f, T("once", 17), T("once", 42))
                )
                mark = rows["B"][:3] + rot(*rows["B"][6:9]) @ [0.042, 0.122, 0.063]
                W = mix(tr([0.198, -0.593, 0.165]), mark + [0.134, -0.027, 0.005 + 0.026 * sin(f * 0.202)], q)
                handR = rot(169 - 160 * q, -73 + 65 * q, 76 * q)
                style = "touch"
        if w == "C" and s == -1:
            q = pulse(f, 112, 23)
            W = mix(tr([-0.22, -0.493, 0.245]), A([1.698, 1.831, 3.639]), q)
            handR = rot(38, 11, -78 * q)
            style = "wave"
        if w == "S" and s == 1:
            W = A([2.65 + 0.058 * sin(0.134 * f), 1.016, 9.129 + 0.016 * sin(0.61 * f)])
            handR = rot(-133, 18, 17)
            style = "grip"
            tube(b, [W + [0.035, -0.091, -0.052], W + [-0.049, 0.052, -0.068]], 0.006, brass, res=6)
        if w in "PVNKAFEIOR" and s == (1 if w in "PNFEI" else -1):
            t = f * 0.069 + ord(w)
            W = tr([s * (0.178 + 0.048 * cos(t)), -0.324 + 0.052 * sin(t), 0.323])
            handR = R @ rot(49, 16 * s, 39 * s)
            style = "touch"
            if w in "VFKI":
                handR = R @ rot(69, 24 * s, 25 * s)
                style = "grip"
                v = W + R @ [s * 0.01, 0.012, 0.057]
                tube(b, [v - [0, 0.041, 0], v + [0, 0.066, 0]], 0.0048, ivory, m=7, res=6)
                ball(b, v - [0, 0.041, 0], [0.029, 0.004, 0.029], ivory, m=7, res=7)
                tube(
                    b,
                    [v + [0, 0.051, 0], v + [0, 0.064, 0], v + [0, 0.15, 0]],
                    [0.009, 0.023, 0.03],
                    [1.18, 0.817, 0.376],
                    m=7,
                    res=9,
                )
            if w == "P":
                handR = R @ rot(95, -28, 46)
                style = "grip"
                box(
                    b,
                    W + R @ [-0.057, 0.041, 0.054],
                    [0.075, 0.088, 0.019],
                    oak,
                    "wood",
                    R=R @ rot(-34, 0, 12),
                )
                Q = R @ rot(-34, 0, 12)
                book = W + R @ [-0.057, 0.041, 0.054]
                box(b, book, [0.072, 0.081, 0.015], ivory, R=Q)
                for dy, dx, dy2 in [(0.003, 0.004, 0.041), (0.015, 0.024, 0.004)]:
                    box(b, book + Q @ [0, dy, 0.02], [dx, dy2, 0.0013], brass, m=7, R=Q)
        if w == "X" and s == -1:
            # Smooth a cuff while waiting, motion ends as his eyes come up.
            q = ease(f, start["axis"] - 10, start["axis"] + 43) - ease(
                f, start["meet"] - 20, start["meet"] + 23
            )
            W = mix(W, tr([-0.114, -0.403, 0.263]), q)
            handR = R @ rot(171 - 75 * q, -77 + 70 * q, -67 * q)
        if w == "X" and s == 1:
            q = ease(f, start["axis"] + 6, start["axis"] + 54) - ease(
                f, start["meet"] - 22, start["meet"] + 18
            )
            W = mix(W, tr([0.023, -0.369, 0.26]), q)
            handR = R @ rot(171 - 164 * q, 77 - 73 * q, 87 * q)
        if w == "L":
            q = ease(f, start["axis"] - 5, start["axis"] + 6) - ease(
                f, start["axis"] + 91, start["axis"] + 104
            )
            W = tr([0.253 * s, -0.658, 0.052 + 0.113 * q * s * cos(f * pi / 16)])
        E = elbow(S, W, s, R, 0.278 if female else 0.3)
        if female:
            ball(b, S, [0.057, 0.058, 0.055], c, "hide", res=8)
            tube(
                b,
                [S, E * 0.57 + S * 0.43, E, E * 0.78 + W * 0.22, W],
                [0.054, 0.048, 0.04, 0.042, 0.028],
                c,
                "hide",
                res=9,
            )
            if w == "D":
                tube(b, [W * 0.88 + E * 0.12, W * 0.84 + E * 0.16], 0.034, gold, m=7, res=9)
            if not custom:
                hand(b, W, handR, c, style, s)
        else:
            sleeve(b, w, S, E, W, handR, s, "custom" if custom else style)
        result.append([S, E, W])
    return A(result)


def footprints(w, f, row):
    if w in "MG":
        return step(w, f)[1]
    R = rot(0, row[4])
    p = A([row[0], 0, row[2]])
    if w == "L" and start["axis"] <= f < start["axis"] + 98:
        t = (f - start["axis"] - 2) / 16
        pts = []
        for i, s in enumerate([-1, 1]):
            j = int(np.floor((t - i) / 2)) * 2 + i
            u = t - j
            d = np.clip(mix(j - 0.5, j + 1.5, ease(u, 0.08, 0.95)), 0, 98 / 16) * 16 / 98
            pts.append(
                A([2.63 - 1.93 * d, 0.075 * sin(pi * min(1, u)) ** 2, 6.68 + 1.37 * d])
                + R @ [s * 0.118, 0, 0]
            )
        return A(pts)
    return A([p + R @ [0.113 * s, 0, 0.054 * s] for s in [-1, 1]])


def figure(b, w, f, rows, actor):
    r = rows[w]
    H = r[:3]
    R = rot(*r[3:6])
    Q = rot(*r[6:9])
    jaw, fric, rnd, wide, sm, bl, br, gx, gy = r[9:]
    head = H + R @ [0, 0.027, 0]
    actor.head(b, head, Q, jaw, sm, bl, br, (gx, gy), fric, 0.005 * sin(f * 0.072), rnd, wide)
    coiffure(b, w, head, Q)
    upper(b, w, H, R, f * 0.082 + ord(w))
    if w not in women:
        legs(b, w, H, rot(0, r[4] if w not in "MG" else 0), footprints(w, f, r))
    return arms(b, w, f, r, rows)
