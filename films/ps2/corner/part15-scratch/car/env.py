"""Night courtyard dressing for the car lane.

Built in a local frame with the back wall at z = -4.65 (x across, y up) and
rotated about Y per still by render.py so the same set always sits behind the
car.  episode_car.glsl receives that yaw as `envRot` and inverse-rotates
world positions back into this frame to paint the wall, doors, windows,
timber, lanterns, plants and sky.

Tags (shared with episode_car.glsl):
    30 flagstone courtyard    31 stucco wall       32 plank garage doors
    33 roof timber/eave       34 lantern glass      35 foliage
    36 terracotta pots        37 ironwork/brackets  38 string-light bulbs
    39 night sky backdrop     40 stone base course
"""

from math import cos, pi, sin
from math import radians as rad

import numpy as np

from model import A, Mesh, O, rx, ry

FLOOR, WALL, DOOR, BEAM, LANTERN, LEAF, POT, IRON, BULB, SKY, STONE = range(30, 41)

WALL_Z = -4.65
LAMPS = [(1.30, 2.16, -4.15), (-1.30, 2.16, -4.15)]
POTS = [(-6.30, 0.36, 0.50), (-4.58, 0.42, 1.00), (-3.36, 0.30, 0.85),
        (3.36, 0.30, 0.85), (4.58, 0.42, 1.00), (6.30, 0.36, 0.50)]


def _box(m, center, size, spec, c="202020", rot=None):
    m.box(center, size, c, "flat", scale=1.0, spec=spec, rot=rot)


def make():
    m = Mesh()

    # --- ground and night sky -------------------------------------------------
    m.quad([[-15, 0, 15], [15, 0, 15], [15, 0, -15], [-15, 0, -15]],
           "6e6874", "flat", spec=FLOOR)
    m.quad([[-19, 0, -13], [19, 0, -13], [19, 17, -13], [-19, 17, -13]],
           "2a2f5a", "flat", spec=SKY)

    # --- stucco back wall and stone plinth -----------------------------------
    _box(m, [0, 1.68, WALL_Z - 0.13], [17.0, 3.36, 0.26], WALL, "b09a7d")
    _box(m, [0, 0.14, WALL_Z + 0.02], [17.0, 0.28, 0.30], STONE, "8c7a62")

    # --- timber eave, fascia, rafters ----------------------------------------
    _box(m, [0, 3.44, -4.38], [17.3, 0.20, 0.62], BEAM)
    _box(m, [0, 3.68, -4.72], [17.3, 0.14, 1.30], BEAM, rot=rx(14.0))
    for x in np.linspace(-7.7, 7.7, 9):
        _box(m, [float(x), 3.22, -4.36], [0.12, 0.18, 0.58], BEAM)
    for x in (-5.04, -1.12, 1.12, 5.04):
        _box(m, [x, 1.50, -4.55], [0.17, 2.54, 0.17], BEAM)
        _box(m, [x, 2.78, -4.55], [0.23, 0.16, 0.20], BEAM)
    for x in (-3.085, 3.085):
        _box(m, [x, 2.77, -4.555], [3.66, 0.13, 0.15], BEAM)
    # little corbels under the door headers
    for x in (-5.04, -1.12, 1.12, 5.04):
        _box(m, [x, 2.66, -4.44], [0.10, 0.10, 0.34], BEAM, rot=rx(-35.0))

    # --- two big plank garage doors ------------------------------------------
    for s in (-1.0, 1.0):
        _box(m, [s * 3.085, 1.46, -4.615], [3.76, 2.42, 0.07], DOOR, "3a2a1c")

    # --- hanging iron lanterns flanking the central window -------------------
    for (cx, cy, cz) in LAMPS:
        # glowing glass body
        _box(m, [cx, cy, cz], [0.215, 0.40, 0.215], LANTERN, "ffd28a")
        # iron cap, base, corner bars
        _box(m, [cx, cy + 0.225, cz], [0.29, 0.055, 0.29], IRON)
        _box(m, [cx, cy + 0.275, cz], [0.12, 0.06, 0.12], IRON)
        _box(m, [cx, cy - 0.215, cz], [0.255, 0.035, 0.255], IRON)
        for dx in (-0.104, 0.104):
            for dz in (-0.104, 0.104):
                _box(m, [cx + dx, cy, cz + dz], [0.018, 0.41, 0.018], IRON)
        # bracket arm from the wall
        _box(m, [cx, 2.56, -4.40], [0.05, 0.05, 0.56], IRON)
        _box(m, [cx, 2.49, cz], [0.04, 0.16, 0.04], IRON)
        _box(m, [cx, 2.56, WALL_Z + 0.02], [0.16, 0.26, 0.05], IRON)

    # --- string lights swagged across the yard --------------------------------
    wire = []
    for k in range(-13, 14):
        x = k * 0.62
        y = 2.82 + 0.42 * (abs(x) / 8.5) ** 1.7
        wire.append([x, y, -3.96])
        if k % 2 == 0 and abs(k) <= 12:
            m.ball([x, y - 0.075, -3.96], 0.058, "ffe4a8", "flat", sides=6, soft=0.8, spec=BULB)
    m.tube(wire, 0.013, "201812", "flat", sides=4, soft=0.4, spec=IRON)

    # --- terracotta pots with leaf clumps ------------------------------------
    for (px, pr, tall) in POTS:
        zp = -4.02
        prof = [(0.0, pr * 0.60), (0.05, pr * 0.68), (0.34, pr * 0.82),
                (0.38, pr * 0.88), (0.42, pr * 0.86), (0.42, pr * 0.72)]
        m.lathe(A([px, 0.0, zp]), prof, "b05c38", "flat", sides=8, soft=0.75, spec=POT)
        base_y = 0.40 + pr * 0.95
        m.ball([px, base_y, zp], pr * (1.15 + 0.35 * tall), "2f5a29", "flat",
               sides=6, soft=1.0, spec=LEAF)
        m.ball([px - pr * 0.72, base_y - pr * 0.45, zp + 0.12], pr * (0.78 + 0.20 * tall),
               "2f5a29", "flat", sides=6, soft=1.0, spec=LEAF)
        m.ball([px + pr * 0.70, base_y - pr * 0.25, zp + 0.04], pr * (0.82 + 0.18 * tall),
               "2f5a29", "flat", sides=6, soft=1.0, spec=LEAF)
        if tall > 0.7:
            m.ball([px + pr * 0.15, base_y + pr * 0.85, zp - 0.05], pr * 0.72, "2f5a29",
                   "flat", sides=6, soft=1.0, spec=LEAF)

    # --- a low bench/step beside the right door adds foreground weight -------
    _box(m, [6.05, 0.27, -4.05], [0.95, 0.10, 0.42], STONE, rot=ry(4.0))
    _box(m, [5.70, 0.13, -4.05], [0.12, 0.26, 0.36], STONE)
    _box(m, [6.40, 0.13, -4.05], [0.12, 0.26, 0.36], STONE)
    return m
