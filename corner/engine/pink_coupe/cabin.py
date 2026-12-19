"""A separate brown cabin. Door cards share the exterior hinges."""

import itertools
from collections import defaultdict

import numpy as np
from model import A, Mesh, O, X, Z, rx, ry, rz
from .shell import mat

SEAT_X = 0.37
HIP = A([SEAT_X, 0.378, -0.239])
HUB = A([SEAT_X, 0.879, 0.318])
TILT = 23
RADIUS = 0.174
FLOOR = 0.203
HIDE, SADDLE, CORD, DARK = "693b31", "a16648", "db9d69", "38232a"
BLACK = "211c26"
WOOD = "9b5035"


def hide(color=HIDE):
    return {"c": color, "tex": "cloth", "spec": 56}


def pipe(m, pts, radius=0.004, color=CORD, **kw):
    m.tube(pts, radius, c=color, tex="grain", sides=6, spec=57, **kw)


def pad(m, center, size, color, tilt=0, piping=False, power=0.43):
    """Squarish leather cushion with welt around the perimeter."""
    w, h, d = A(size) * 0.5
    a = np.linspace(0, 2 * np.pi, 17)
    u, v = [np.sign(t) * abs(t) ** power for t in [np.sin(a), np.cos(a)]]
    with m.at(center, rx(tilt)):
        m.lathe(
            O,
            [
                (h * y, w * s, d * s)
                for y, s in [
                    (-1, 0),
                    (-0.99, 0.83),
                    (-0.79, 0.974),
                    (-0.53, 1),
                    (0.5, 1),
                    (0.82, 0.978),
                    (0.99, 0.85),
                    (1, 0),
                ]
            ],
            power=power,
            sides=16,
            soft=0.71,
            **hide(color),
            tile=(2, 1),
        )
        if piping:
            pipe(m, np.stack([u * w * 0.976, u * 0 + h * 0.82, v * d * 0.976], 1), 0.0036, cap=False)


def seat(m, x):
    # Front of the backrest follows the jacket slope. The central pad ends
    # just under the thighs. The small head restraint sits behind the hair.
    pad(m, [x, 0.252, -0.067], [0.525, 0.087, 0.541], HIDE, piping=True)
    pad(m, [x, 0.292, -0.072], [0.347, 0.042, 0.5], SADDLE)
    pad(m, [x, 0.635, -0.471], [0.515, 0.702, 0.137], HIDE, -12, True)
    pad(m, [x, 0.636, -0.414], [0.356, 0.578, 0.055], SADDLE, -12)
    for s in (-1, 1):
        pad(m, [x + s * 0.218, 0.293, -0.059], [0.091, 0.114, 0.49], "814232", -4, True)
        pad(m, [x + s * 0.213, 0.613, -0.422], [0.105, 0.609, 0.143], "874732", -12, True)
        m.tube([[x + s * 0.09, 0.935, -0.542], [x + s * 0.09, 1.091, -0.556]], 0.009, **mat("chrome"))
    for v in np.arange(0.424, 0.914, 0.068):
        z = -0.384 - (v - 0.636) * 0.212
        pipe(m, [[x - 0.161, v, z - 0.008], [x, v, z], [x + 0.161, v, z - 0.008]], 0.003, "633327")
    pad(m, [x, 1.08, -0.543], [0.32, 0.187, 0.133], "904f38", -6, True)
    pad(m, [x, 1.08, -0.484], [0.241, 0.133, 0.032], SADDLE, -6)


def door_card(m, side):
    # A formed backing, then a wood fillet, padded armrest, pull and latch.
    contour = [(-0.47, 0.944), (-0.414, 0.438), (-0.344, 0.353), (0.514, 0.353), (0.575, 0.42), (0.577, 0.924)]
    inside = A([[side * 0.799, y, z] for z, y in contour])
    back = inside + side * 0.054 * X
    for i, p in enumerate(inside):
        m.quad([p, inside[i - 1], back[i - 1], back[i]], **hide(DARK))
        m.quad([p, inside[i - 1], inside.mean(0), inside.mean(0)], **hide(HIDE))
        m.quad([back[i - 1], back[i], back.mean(0), back.mean(0)], **hide(DARK))
    pad(m, [side * 0.791, 0.658, 0.066], [0.044, 0.384, 0.832], "874832")
    pad(m, [side * 0.79, 0.886, 0.055], [0.06, 0.095, 0.985], DARK)
    m.box([side * 0.762, 0.819, 0.071], [0.021, 0.054, 0.833], WOOD, "elm", 3, 59)
    for y in [0.788, 0.85]:
        pipe(m, [[side * 0.75, y, -0.348], [side * 0.75, y, 0.485]], 0.004)
    pad(m, [side * 0.755, 0.569, 0.023], [0.082, 0.076, 0.643], HIDE, piping=True)
    m.tube(
        [
            [side * 0.737, 0.573, 0.218],
            [side * 0.719, 0.63, 0.172],
            [side * 0.728, 0.774, 0.082],
            [side * 0.77, 0.788, 0.068],
        ],
        0.021,
        **hide(DARK),
    )
    m.box([side * 0.749, 0.737, 0.312], [0.047, 0.054, 0.151], **mat("trim"))
    m.box([side * 0.719, 0.742, 0.312], [0.016, 0.021, 0.111], **mat("chrome"))
    with m.at([side * 0.785, 0.487, 0.386], rz(90 * side)):
        m.lathe(O, [(0, 0.082), (0.014, 0.078), (0.014, 0)], sides=14, **mat("trim"))
        for i in range(-3, 4):
            m.box([0, 0.016, i * 0.016], [0.116 - 0.007 * abs(i), 0.004, 0.004], **mat("disc"))


def helm(m):
    with m.at(HUB, rx(TILT)):
        a = np.linspace(0, 2 * np.pi, 33)
        path = RADIUS * np.stack([np.cos(a), np.sin(a), a * 0], 1)
        m.tube(path, 0.016, **hide("33232a"), sides=8, soft=0.78, cap=False, tile=(1, 4))
        for angle in [7, 173, -90]:
            with m.at(O, rz(angle)):
                m.box([0.098, 0, 0], [0.14, 0.037, 0.018], **mat("chrome"))
                m.box([0.102, 0, -0.009], [0.127, 0.026, 0.008], **hide(DARK))
        pad(m, O, [0.161, 0.109, 0.068], DARK)
        m.ball([0, 0, -0.036], [0.023, 0.023, 0.007], **mat("gold"), sides=10)


def dashboard(m):
    pad(m, [0, 0.818, 0.677], [1.469, 0.225, 0.343], DARK)
    pad(m, [0, 0.905, 0.705], [1.396, 0.054, 0.304], "512e2a")
    m.box([0, 0.825, 0.496], [1.47, 0.071, 0.032], WOOD, "elm", 2.4, 59)
    for y in [0.78, 0.866]:
        pipe(m, [[-0.717, y, 0.489], [0.717, y, 0.489]])
    m.tube([HUB + rx(TILT) @ Z * 0.035, HUB + rx(TILT) @ Z * 0.236], 0.044, **hide(BLACK))
    pad(m, [SEAT_X, 0.915, 0.555], [0.465, 0.182, 0.206], BLACK)
    for x, r in [(SEAT_X, 0.068), (SEAT_X - 0.126, 0.05), (SEAT_X + 0.126, 0.05)]:
        with m.at([x, 0.918, 0.453], rx(-90)):
            m.lathe(O, [(0, r), (0.008, r), (0.008, r * 0.91)], sides=16, **mat("chrome"))
            m.lathe(O, [(0.007, r), (0.007, 0)], sides=16, **mat("cavity"))
            for a in range(-116, 125, 24):
                with m.at(O, ry(a)):
                    m.box([0, 0.009, r * 0.76], [0.004, 0.002, 0.011], "f9d290", "flat", spec=58)
            with m.at(O, ry(-43 if x == SEAT_X else 17)):
                m.box([0, 0.011, r * 0.32], [0.004, 0.002, r * 0.82], "ff4b2b", "flat", spec=58)
    for x in [-0.633, -0.079, 0.067, 0.662]:
        m.box([x, 0.865, 0.469], [0.132, 0.091, 0.026], **mat("trim"))
        for j in [-2, -1, 0, 1, 2]:
            m.box([x, 0.865 + j * 0.015, 0.451], [0.112, 0.004, 0.013], **mat("disc"))
    m.box([0, 0.607, 0.569], [0.242, 0.38, 0.21], **hide(DARK))
    m.box([0, 0.739, 0.45], [0.227, 0.092, 0.055], **mat("trim"))
    m.box([0, 0.746, 0.421], [0.125, 0.039, 0.006], "4e9388", "flat", spec=58)
    for k in (-1, 1):
        m.ball([k * 0.088, 0.744, 0.419], [0.015, 0.015, 0.012], **mat("chrome"), sides=8)
        for i in range(3):
            m.box([k * (0.021 + 0.037 * i), 0.664, 0.451], [0.028, 0.012, 0.04], **mat("disc"))
    pad(m, [0, 0.349, 0.074], [0.182, 0.288, 0.869], DARK)
    m.box([0, 0.494, 0.154], [0.154, 0.018, 0.353], WOOD, "elm", 3, 59)
    m.tube([[0, 0.502, 0.163], [0, 0.643, 0.11]], [0.029, 0.014], **mat("chrome"))
    m.ball([0, 0.648, 0.108], [0.038, 0.036, 0.044], **hide(BLACK))
    pad(m, [0, 0.477, -0.213], [0.191, 0.079, 0.312], HIDE, piping=True)


def cabin():
    parts = defaultdict(Mesh)
    m = parts["tub"]
    m.box([0, FLOOR - 0.01, -0.054], [1.56, 0.02, 1.628], **hide(DARK))
    m.box([0, FLOOR - 0.01, 0.805], [1.08, 0.02, 0.09], **hide(DARK))
    m.box([0, 0.485, 0.849], [1.03, 0.586, 0.046], **hide(BLACK))
    for s, key in [(1, "L"), (-1, "R")]:
        seat(parts["seat_" + key], s * SEAT_X)
        door_card(parts["card_" + key], s)
        m.box([s * 0.776, 0.269, 0.022], [0.175, 0.118, 1.39], **hide(DARK))
        m.box([s * 0.801, 0.326, 0.04], [0.057, 0.011, 0.851], **mat("chrome"))
        m.box([s * 0.762, 0.585, -0.655], [0.134, 0.747, 0.335], **hide(HIDE))
        m.box([s * 0.746, 0.545, 0.684], [0.102, 0.667, 0.131], **hide(DARK))
        pipe(
            m,
            [
                [s * 0.712, 0.923, 0.609],
                [s * 0.614, 1.25, 0.185],
                [s * 0.63, 1.291, -0.4],
                [s * 0.648, 1.247, -0.637],
                [s * 0.699, 0.993, -1.147],
            ],
            0.029,
            DARK,
        )
    shelf = parts["shelf"]
    pad(shelf, [0, 0.642, -0.817], [1.37, 0.611, 0.124], HIDE, -9)
    pad(shelf, [0, 0.931, -1.01], [1.453, 0.071, 0.45], SADDLE)
    # A shallow carpeted luggage well under the opening liftback.
    shelf.box([0, 0.843, -1.608], [1.195, 0.036, 0.856], **hide(DARK))
    for s in (-1, 1):
        shelf.box([s * 0.585, 0.898, -1.595], [0.046, 0.116, 0.875], **hide(BLACK))
        shelf.ball([s * 0.419, 0.969, -1.04], [0.109, 0.019, 0.087], **mat("trim"), sides=12)
    shelf.box([0, 0.887, -2.022], [1.166, 0.119, 0.037], **hide(BLACK))
    for s in (-1, 1):
        shelf.box([s * 0.685, 0.88, -1.658], [0.186, 0.181, 0.046], **hide(DARK))
        shelf.box([s * 0.601, 0.912, -1.477], [0.036, 0.145, 0.619], **hide(DARK))
    roof = parts["headliner"]
    # The short liner follows the crown, leaving clear sight through both screens.
    ribs = [(-0.774, 1.338), (-0.562, 1.387), (-0.2, 1.417), (0.015, 1.409), (0.228, 1.363)]
    for (a, b), (z, h) in itertools.pairwise(ribs):
        for x, x1 in zip([-0.643, -0.46, 0, 0.46], [-0.46, 0, 0.46, 0.643]):

            def point(u, t, y):
                return [u, y - 0.023 - 0.153 * u * u, t]

            roof.quad([point(x, a, b), point(x1, a, b), point(x1, z, h), point(x, z, h)], **hide("865844"))
    for z, y in ribs[1:-1]:
        pipe(roof, [[x, y - 0.028 - 0.153 * x * x, z] for x in np.linspace(-0.62, 0.62, 7)], 0.007, HIDE)
    pad(roof, [0, 1.325, 0.119], [0.206, 0.049, 0.114], DARK)
    roof.box([0, 1.299, 0.119], [0.16, 0.006, 0.079], "dfb080", "grain", spec=58)
    roof.tube([[0, 1.321, 0.203], [0, 1.226, 0.233]], 0.012, **mat("trim"))
    pad(roof, [0, 1.222, 0.228], [0.256, 0.082, 0.044], BLACK)
    roof.box([0, 1.222, 0.205], [0.229, 0.061, 0.005], **mat("disc"))
    dashboard(parts["dash"])
    helm(parts["steering"])
    return parts
