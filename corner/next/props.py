"""The small things of Hard Boiled: eggs, the paper bag, the ticket, the wipers and the burst.

Everything here appends to a mesh the caller owns, in the caller's coordinates. Tag -28 is a
matte prop lit by the place, tag -29 an unlit speck.
"""

from math import cos, pi, sin, sqrt

import numpy as np
from model import A, O, align, mix, norm, rx, ry

PROP, SPECK = -28, -29
EGG = 0.055  # length of an egg, metres
GIRTH = 0.0208  # its widest radius
WHITE, SHELL, YOLK = "fdfcf6", "f1e6d2", "f2b21c"
KRAFT, KRAFT_DARK = "c79a63", "6f5136"
CUT = 0.22  # a bitten egg ends here, on an axis running -1 at the round end to +1 at the point

# The windscreen of the coupe, in car space (measured from next/media/exterior.npz).
GLASS_UP = norm(A([0.0, 0.484, -0.875]))
GLASS_OUT = norm(A([0.0, 0.875, 0.484]))


def _radius(t):
    return GIRTH * sqrt(max(0.0, 1 - t * t)) * (1 - 0.15 * t)


def _on_shell(way):
    """The point of the shell that lies in direction `way` from the egg's centre, egg space."""
    half = EGG / 2
    ts = np.linspace(-1, 1, 81)
    lean = np.arctan2([_radius(t) for t in ts], half * ts)  # pi at the round end down to 0 at the point
    t = float(np.interp(np.arctan2(np.hypot(way[0], way[2]), way[1]), lean[::-1], ts[::-1]))
    r = _radius(t) + 0.0006
    turn = np.arctan2(way[0], way[2])
    return [r * sin(turn), half * t, r * cos(turn)]


def egg(m, at, axis=(0, 1, 0), kind="peeled", roll=0.0, face=None):
    """One egg centred at `at`, its pointed end along `axis`.

    kind  peeled   smooth and white
          bitten   the pointed end gone, a yolk disc in the white
          shell    the same ovoid in its matt shell
          cracked  the shell with a dark crack line across the side that faces `face`
    """
    half = EGG / 2
    colour = SHELL if kind in ("shell", "cracked") else WHITE
    turn = align(A(axis, dtype=float)) @ ry(roll)
    with m.at(A(at, dtype=float), turn):
        top = CUT if kind == "bitten" else 1.0
        ts = np.linspace(-1, top, 9 if kind == "bitten" else 11)
        profile = [(half * t, _radius(t)) for t in ts]
        tints = [colour] * len(profile)
        if kind == "bitten":
            y, r = half * CUT, _radius(CUT)
            profile += [(y, r * 0.98), (y, r * 0.60), (y, r * 0.60), (y - 0.0006, 0.0)]
            tints += [WHITE, WHITE, YOLK, "e9a516"]
        from model import col
        m.lathe(O, profile, A([col(c) for c in tints]), "flat", 12, 0.85, PROP)
        if kind == "cracked":
            # A dark, uneven line across the struck side, with two short branches.
            d = norm(turn.T @ A(face, dtype=float)) if face is not None else norm(A([-0.34, -0.2, 0.92]))
            u = norm(np.cross(d, [0.0, 1.0, 0.0] if abs(d[1]) < 0.9 else [1.0, 0.0, 0.0]))
            v = np.cross(d, u)
            rng = np.random.default_rng(1812)
            steps = np.linspace(-1, 1, 15)
            wander = [0.11 * sin(i * 1.9) + rng.uniform(-0.09, 0.09) for i in range(len(steps))]
            m.tube([_on_shell(d + 0.8 * s * u + w * v) for s, w in zip(steps, wander)], 0.00095, "3b2f26", "flat", 4,
                   spec=SPECK, cap=False)
            for start, lean in ((5, 0.45), (10, -0.4)):
                s, w = steps[start], wander[start]
                m.tube([_on_shell(d + (0.8 * s + 0.05 * k) * u + (w + lean * k / 3) * v) for k in range(4)], 0.0008,
                       "3b2f26", "flat", 4, spec=SPECK, cap=False)


def bag(m, at, rot=None, eggs=0, crush=0.0, kinds=("shell", "peeled")):
    """A small paper bag standing on `at`, its mouth open. `eggs` lie inside, tops showing."""
    from model import col
    rot = np.eye(3) if rot is None else rot
    with m.at(A(at, dtype=float), rot):
        w, d, h = 0.064, 0.041, 0.185 - 0.02 * crush
        outside = [(0.0, 0.0, 0.0), (0.0, w * 0.93, d * 0.93), (0.05, w * 0.97, d * 0.97), (h * 0.62, w, d),
                   (h * 0.86, w * 1.04, d * (1.06 - 0.25 * crush)), (h, w * 1.07, d * (1.1 - 0.3 * crush))]
        inside = [(h, w * 1.03, d * (1.04 - 0.3 * crush)), (h * 0.8, w * 0.97, d * 0.95), (0.055, w * 0.9, d * 0.88),
                  (0.05, 0.0, 0.0)]
        tints = [col(KRAFT)] * len(outside) + [col(KRAFT) * 0.86, col(KRAFT_DARK), col(KRAFT_DARK) * 0.8,
                                              col(KRAFT_DARK) * 0.7]
        m.lathe(O, outside + inside, A(tints), "plaster", 16, 0.3, PROP, tile=(3, 3), phase=pi / 16, power=0.42)
        # A soft fold line down each narrow side.
        for s in (-1, 1):
            m.tube([[s * w * 0.99, 0.01, 0], [s * w * 1.0, h * 0.6, 0], [s * w * 0.93, h * 0.97, 0]], 0.0018,
                   "a57c4a", "plaster", 4, spec=PROP, cap=False)
        spots = [(-0.021, 0.008), (0.023, -0.006), (0.0, 0.012)]
        for i in range(eggs):
            x, z = spots[i % 3]
            egg(m, [x, h * 0.90 + 0.006 * i, z], [0.25 * (i - 0.5), 1, 0.1], kinds[i % len(kinds)])


def ticket(m, base, up, out, flutter=0.0):
    """A parking ticket under a wiper: a pale slip with an orange head and three grey lines."""
    side = norm(np.cross(up, out))
    w, h = 0.115, 0.24

    def point(u, v):
        bend = flutter * 0.03 * (v / h) ** 2
        return A(base) + side * u + up * v + out * (0.0015 + bend)

    def slip(u0, u1, v0, v1, colour, lift=0.0):
        m.quad([point(u0, v0) + out * lift, point(u1, v0) + out * lift, point(u1, v1) + out * lift,
                point(u0, v1) + out * lift], colour, "flat", spec=PROP)

    for v0, v1 in ((-0.03, 0.06), (0.06, 0.13), (0.13, h - 0.03)):
        slip(-w / 2, w / 2, v0, v1, "fffdf2")
    slip(-w / 2, w / 2, h - 0.075, h - 0.03, "f2792a", 0.0007)
    for v in (0.035, 0.07, 0.105):
        slip(-w / 2 + 0.014, w / 2 - 0.024, v, v + 0.011, "8c8478", 0.0007)


def glass(x, s=0.0, lift=0.0):
    """A point on the coupe's windscreen: `x` across, `s` metres up the glass from its foot."""
    foot = A([x, 0.995 - 0.02 * x * x, 0.922 - 0.42 * x * x])
    return foot + GLASS_UP * s + GLASS_OUT * lift


def wipers(m, with_ticket=True, flutter=0.0):
    """Two parked wipers on the coupe, in car space, and the ticket under the kerb-side blade."""
    for pivot, tip in ((0.52, 0.03), (-0.03, -0.52)):
        xs = np.linspace(pivot, tip, 7)
        blade = [glass(x, 0.045 + 0.012 * abs(x - pivot), 0.014) for x in xs]
        m.tube(blade, 0.006, "15161a", "flat", 5, spec=PROP)
        arm = [glass(pivot + 0.02 * np.sign(pivot), -0.012, 0.012), glass((pivot + tip) / 2, 0.05, 0.024)]
        m.tube(arm, 0.0045, "2b2d33", "metal", 5, spec=PROP)
    if with_ticket:
        ticket(m, glass(-0.33, 0.035, 0.006), GLASS_UP, GLASS_OUT, flutter)


def flight(release, apex, t):
    """The tossed egg, t from 0 at the hand to 1 at the top of its arc: level at the top."""
    t = float(np.clip(t, 0, 1))
    p = mix(A(release), A(apex), t)
    p[1] = release[1] + (apex[1] - release[1]) * (1 - (1 - t) ** 2)
    return p


BURST_LIFE = 50  # frames the bits of egg stay in the air
PUFF_LIFE = 20  # frames the pale puff itself lasts


def burst(m, at, age):
    """A small white and yellow puff `age` frames after the egg broke at `at`."""
    if age < 0 or age > BURST_LIFE:
        return
    rng = np.random.default_rng(1813)
    t = age / 30
    n = 46
    way = rng.normal(size=(n, 3))
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    way[:, 1] = 0.55 * way[:, 1] + 0.25
    speed = rng.uniform(1.0, 3.3, n)
    size = rng.uniform(0.009, 0.023, n)
    yolk = rng.random(n) < 0.36
    drag = 3.0
    for i in range(n):
        reach = speed[i] * (1 - np.exp(-drag * t)) / drag
        p = A(at) + way[i] * reach + [0, -0.5 * 4.2 * t * t, 0]
        r = size[i] * (1 - 0.5 * min(1, age / BURST_LIFE))
        m.ball(p, [r, r * 0.8, r], YOLK if yolk[i] else WHITE, "flat", 4, 0.6, PROP if age > 2 else SPECK)
    # The puff itself: pale lobes that swell for a few frames, drift and thin away.
    if age <= PUFF_LIFE:
        swell = min(1.0, age / 6)
        thin = 1 - max(0.0, (age - 6) / (PUFF_LIFE - 6)) ** 1.5
        for i in range(8):
            d = way[i] * (0.03 + 0.17 * swell + 0.004 * age) + [0, -0.0012 * age, 0]
            r = (0.045 + 0.095 * swell) * thin * (0.7 + 0.5 * rng.random())
            if r > 0.004:
                m.ball(A(at) + d, [r, r, r], "fffbe9" if i % 3 else "f7cf58", "flat", 12, 0.8, SPECK)


def crumb_path(start, land, age, fall=34):
    """A crumb `age` frames into a fall from `start` to `land`: quick at first, then drifting."""
    t = float(np.clip(age / fall, 0, 1))
    k = t * t * (0.55 + 0.45 * t)
    p = mix(A(start), A(land), k)
    p[0] += 0.03 * sin(7 * t + start[0] * 40) * (1 - t)
    p[2] += 0.03 * cos(6 * t + start[2] * 40) * (1 - t)
    return p


def crumb(m, at, size=0.006, yolk=False):
    m.ball(at, [size, size * 0.7, size * 0.9], YOLK if yolk else WHITE, "flat", 4, 0.5, PROP)


def earpiece(m, p):
    """Marv's earpiece, in his right ear, and its coiled lead down into the collar."""
    with m.at(p["H"], p["R"]["head"]):
        m.ball([-0.082, -0.02, -0.003], [0.01, 0.021, 0.015], "1b1b2b", "metal", 8, spec=42)
        m.ball([-0.091, -0.019, -0.002], [0.004, 0.012, 0.008], "b8b3a5", "metal", 6, spec=44)
        m.ball([-0.094, -0.016, 0.002], [0.003, 0.003, 0.003], "6beeff", "flat", 6, spec=52)
        m.tube([[-0.082, -0.024, -0.006], [-0.086, -0.043, -0.021], [-0.077, -0.054, -0.057],
                [-0.049, -0.098, -0.084], [-0.045, -0.145, -0.097]], 0.0033, "302c35", "metal", 5, spec=42)


EAR = A([-0.0903, -0.015, 0.001])  # between the two finger pads on the receiver, head space


def belt(m, p, side):
    """A woven shoulder strap flat along the chest and back to the pillar. side +1 is the car's left."""
    from ensemble.suit import cast_on

    surface, _ = p["coat"]
    y = np.linspace(-0.345, 0.01, 17)
    xy = np.stack((side * (0.106 + 0.708 * y), y), axis=1)
    z = cast_on(xy, surface, p["chest_faces"])
    # When he leans, the lowest point can fall past the hem: carry the nearest part of the chest down.
    found = np.isfinite(z)
    assert found.sum() > len(z) // 2, z
    z = np.interp(np.arange(len(z)), np.flatnonzero(found), z[found])
    pts = np.column_stack((xy, z + 0.014)) @ p["C"].T + p["S"]
    pts = np.vstack(([0.174 * side, 0.42, -0.07], pts, [side * 0.522, 0.975, -0.21], [side * 0.54, 0.98, -0.31],
                     [side * 0.805, 1.067, -0.52]))
    p["strap"] = pts
    for a, b in zip(pts, pts[1:]):
        for ofs, w, tint in [(0, 0.026, "202335"), (-0.022, 0.0011, "595056"), (0.022, 0.0011, "524757")]:
            def v(q, dx):
                return q + A([side * (dx + ofs) * 0.83, -(dx + ofs) * 0.57, 0.0008 if ofs else 0])
            m.quad([v(a, -w), v(a, w), v(b, w), v(b, -w)], tint, "cloth", tile=(0.5, 2), spec=56)
    m.box(pts[0], [0.052, 0.07, 0.065], "5e3937", "metal", spec=57)
    m.box(pts[-1], [0.06, 0.08, 0.08], "272939", spec=42)


def chest_point(p, x, y, lift=0.0):
    """A point on the front of the jacket, from chest coordinates (x to his left, y up from the collar)."""
    from ensemble.suit import cast_on

    surface, _ = p["coat"]
    z = cast_on(A([[x, y]]), surface, p["chest_faces"])[0]
    if not np.isfinite(z):
        z = 0.12
    return A([x, y, z + lift]) @ p["C"].T + p["S"]


def breast_pocket(m, p, filled):
    """A welt over the bottom half of the egg, following the checked coat."""
    from ensemble.suit import cast_on

    x = np.linspace(.050, .118, 9)
    u = (x - .084) / .034
    y = -.133 + .005*u
    layers = ((-.034, .002), (-.016, .004), (-.014, .006), (-.002, .006), (0, .007))
    xy = np.vstack([np.column_stack((x, y+dy)) for dy,_ in layers])
    z = cast_on(xy, p["coat"][0], p["chest_faces"])
    z = z.reshape(len(layers), len(x))
    for depth in z:
        ok = np.isfinite(depth)
        assert ok.sum() >= 6
        depth[~ok] = np.interp(x[~ok], x[ok], depth[ok])
    z = z.ravel()
    # The welt bows over the shell. The lower edge blends back into the suit.
    z += np.concatenate([dz + filled * .023 * (1-u*u) * min(1., (dy+.034)/.018) for dy,dz in layers])
    rows = (np.column_stack((xy,z)) @ p["C"].T + p["S"]).reshape(len(layers),len(x),3)
    for low,high,tint in zip(rows,rows[1:],("502f2e","321a1b","603b39","976865")):
        for i in range(len(x)-1):
            m.quad([low[i],low[i+1],high[i+1],high[i]],tint,"cloth",tile=(.2,.2),spec=2)
