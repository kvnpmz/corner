"""The street of Hard Boiled, in road coordinates: asphalt at y = 0, +Z the way the traffic runs.

Part 17's road, painted trees, hedges and distant blocks return on a straight city street. New
here are the kerb, the pavement, the wall behind it, the yellow bus bay and the bus stop pole.
The bus sees it sliding past its windows, the curb stands on it and the coupe drives down it.
"""

from functools import lru_cache

import numpy as np
from model import A, Mesh, ry

from layout import KERB, KERB_X, PAVEMENT

TILE = 36.0
FAR_KERB = 6.5
ROAD, PAVING, SET, LEAF = -11, -13, -12, -15
ASPHALT, STONE, SLAB, WALL, CAP = "686876", "b9b3a8", "c2bbad", "cdbdaa", "e1d3ac"
YELLOW = "e6b233"


def card(m, x, y, z, w, h, ang, tex, tint="ffffff"):
    with m.at(A([x, y, z]), ry(ang)):
        m.quad([[-w / 2, 0, 0], [w / 2, 0, 0], [w / 2, h, 0], [-w / 2, h, 0]], tint, tex, spec=LEAF)


def flat(m, x1, x2, z1, z2, colour, y=0.0, tag=ROAD, tex="metal", scale=0.34):
    m.quad([[x1, y, z1], [x1, y, z2], [x2, y, z2], [x2, y, z1]], colour, tex,
           tile=((z2 - z1) * scale, (x2 - x1) * scale), spec=tag)


@lru_cache(None)
def tile(i):
    """Thirty-six metres of street as packed vertex arrays, its own z running 0 to 36."""
    m = Mesh()
    rng = np.random.default_rng(1811 + i)
    for z in range(0, 36, 6):
        flat(m, KERB_X, FAR_KERB, z, z + 6, ASPHALT)
        flat(m, -1.36, -1.25, z, z + 6, "f3e6cf", 0.009)
        if z % 12 == 0:
            flat(m, 1.87, 2.035, z, z + 3.8, "fff7e2", 0.009)
        for side in (-1, 1):
            kerb = KERB_X if side < 0 else FAR_KERB
            back = PAVEMENT if side < 0 else FAR_KERB + 2.6
            m.box([kerb + side * 0.09, KERB / 2, z + 3], [0.18, KERB, 5.985], STONE, "plaster", spec=PAVING)
            x1, x2 = sorted((kerb + side * 0.18, back))
            m.quad([[x1, KERB, z], [x1, KERB, z + 6], [x2, KERB, z + 6], [x2, KERB, z]], SLAB, "plaster",
                   tile=(4, (x2 - x1) / 1.5), spec=PAVING)
            for joint in (0.0, 3.0):
                flat(m, x1, x2, z + joint, z + joint + 0.02, "8f897f", KERB + 0.002, PAVING, "flat")
            wall = back + side * 0.17
            m.box([wall, KERB + 0.31, z + 3], [0.34, 0.62, 5.996], WALL, "plaster", spec=SET)
            m.box([wall, KERB + 0.66, z + 3], [0.42, 0.09, 6], CAP, "metal", spec=SET)
            x1, x2 = sorted((wall + side * 0.17, wall + side * 35))
            flat(m, x1, x2, z, z + 6, "95a04e", KERB - 0.1)
            if z % 12 == 0:
                card(m, wall + side * 0.75, KERB + 0.35, z + 6, 12.12, 2.0, 90, "hedge")
                for j in (0, 1):
                    height = rng.uniform(5.4, 9.3) * (1 + j * 0.35)
                    xx = wall + side * (rng.uniform(2.6, 4.4) + j * 9)
                    zz = z + 3 + 5 * j + rng.uniform(-2, 2)
                    angle = rng.uniform(-58, -26)
                    for k in range(2):
                        card(m, xx, KERB - 0.1, zz, height * 0.91, height, angle + k * 90,
                             "oak" + str((k + j + i + z // 12) % 3), ["fef4bd", "ccd4ac"][j])
        if z == 24:
            # A street lamp at the back of the pavement, its arm out over the kerb.
            m.box([PAVEMENT + 0.2, 3.6, z], [0.105, 7.2, 0.105], "475268", "metal", spec=SET)
            m.box([PAVEMENT + 1.1, 7.13, z], [1.84, 0.11, 0.11], "474154", "metal", spec=SET)
            m.box([PAVEMENT + 2.05, 7.09, z], [0.89, 0.16, 0.36], "d2b483", "metal", spec=SET)
    for side in (-1, 1):
        for j in range(3):
            x = side * rng.uniform(27, 41)
            z = 6 + j * 12
            h = rng.uniform(6, 19)
            m.box([x, h / 2 - 0.2, z], [10, h, 10], "ac9d89", "plaster", spec=SET)
            for y in np.arange(3, h - 1, 2.4):
                m.box([x - side * 5, y, z], [0.1, 1.5, 9.9], "475777", "metal", spec=SET)
            m.box([x, h, z], [10.5, 0.4, 10.5], "cf9974", "plaster", spec=SET)
    if i % 4 == 0:
        m.box([18, 12, 16], [3, 24, 3], "f3d9b0", "plaster", spec=SET)
        for y, w, h, c in [(20, 6, 0.58, "846f68"), (22, 5, 3, "616979"), (23.6, 6, 0.9, "fff6d8"),
                           (25, 0.22, 4, "484653")]:
            m.box([18, y, 16], [w, h, w], c, "metal", spec=SET)
    return m.pack()


def scene(distance, origin=(0, 0, 0), reach=3):
    """The street around a point `distance` metres along it, moved so that point sits at `origin`."""
    centre = int(distance // TILE)
    groups = {}
    for i in range(centre - reach, centre + reach + 1):
        shift = A([0, 0, i * TILE - distance]) + origin
        for name, v in tile(i).items():
            v = v.copy()
            v[:, :3] += shift
            groups.setdefault(name, []).append(v)
    return {name: np.vstack(blocks) for name, blocks in groups.items()}


def bay(m, z0, z1):
    """A yellow bus bay on the asphalt beside the kerb: outline, hatching and a yellow kerb."""
    x0, x1 = KERB_X + 0.02, -1.42
    y = 0.011
    for a, b in ((x0, x0 + 0.11), (x1 - 0.11, x1)):
        flat(m, a, b, z0, z1, YELLOW, y)
    for z in (z0, z1 - 0.11):
        flat(m, x0, x1, z, z + 0.11, YELLOW, y)
    for z in np.arange(z0 + 0.6, z1 - 2.4, 1.9):
        m.quad([[x0 + 0.11, y, z], [x0 + 0.11, y, z + 0.16], [x1 - 0.11, y, z + 2.0], [x1 - 0.11, y, z + 1.84]],
               YELLOW, "metal", spec=ROAD)
    m.box([KERB_X - 0.09, KERB / 2 + 0.002, (z0 + z1) / 2], [0.184, KERB, z1 - z0], "d9a92e", "plaster", spec=PAVING)


def pole(m, at):
    """The bus stop: a pole, a round blue sign with a white bus, and a no-waiting plate under it."""
    x, y, z = at
    m.tube([[x, y, z], [x, y + 2.75, z]], 0.032, "5b6472", "metal", 8, spec=SET, tile=(1, 8))
    m.lathe([x, y, z], [(0, 0.11), (0.03, 0.1), (0.05, 0.04)], "3c424d", "metal", 10, spec=SET)
    for face in (1, -1):
        with m.at([x, y + 2.42, z + face * 0.036], ry(0 if face > 0 else 180)):
            disc = [[0.27 * np.cos(a), 0.27 * np.sin(a), 0] for a in np.linspace(0, 2 * np.pi, 21)[:-1]]
            ring = [[0.235 * np.cos(a), 0.235 * np.sin(a), 0.002] for a in np.linspace(0, 2 * np.pi, 21)[:-1]]
            m.rings(A([[[0, 0, 0]] * 20, disc]), "f4f1e6", "flat", 0, SET)
            m.rings(A([[[0, 0, 0.002]] * 20, ring]), "2a5fa8", "flat", 0, SET)
            # The bus, drawn as three white blocks and two dark wheels.
            m.box([0, 0.01, 0.004], [0.3, 0.15, 0.002], "f6f3ea", "flat", spec=SET)
            m.box([0, 0.035, 0.006], [0.25, 0.055, 0.002], "2a5fa8", "flat", spec=SET)
            for wx in (-0.09, 0.09):
                m.box([wx, -0.075, 0.006], [0.05, 0.035, 0.002], "f6f3ea", "flat", spec=SET)
            m.box([0, -0.42, 0.002], [0.36, 0.2, 0.004], "f4f1e6", "flat", spec=SET)
            m.box([0, -0.42, 0.005], [0.31, 0.15, 0.002], "c63a2c", "flat", spec=SET)
            m.box([0, -0.42, 0.007], [0.25, 0.09, 0.002], "f4f1e6", "flat", spec=SET)
            m.box([0, -0.42, 0.009], [0.2, 0.03, 0.002], "c63a2c", "flat", spec=SET, rot=ry(0))


@lru_cache(None)
def stop(z0, z1, at):
    """The fixed extras of the curb, in road coordinates."""
    m = Mesh()
    bay(m, z0, z1)
    pole(m, at)
    return m.pack()
