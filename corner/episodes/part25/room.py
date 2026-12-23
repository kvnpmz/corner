"""Marv's bedroom in the rented flat, rebuilt from Part 22's bed and quilt views, with a door to
a lit hall. Metres. Floor at y=0. Marv works out along +Z with his head toward the laptop.
The door is in the -X wall and swings into the room."""
import numpy as np
from model import A, Mesh, rx, ry, rz

# Room bounds and fittings. The door is in the north wall, hinged on its west jamb.
WEST, EAST, SOUTH, NORTH = -2.2, 2.05, -2.1, 2.3
DOOR_X, DOOR_W, DOOR_H = -0.52, 0.84, 2.04
HINGE = A([DOOR_X - DOOR_W / 2, 0.0, NORTH - 0.03])
BED_X, BED_Z, BED_L = EAST - 0.66, NORTH - 1.1, 2.1
LAMP = A([-0.86, 1.18, SOUTH + 0.24])   # on the chest of drawers
HALL_LIGHT = A([DOOR_X, 1.85, NORTH + 0.85])
# Tags: -21 carpet, -19 plaster, -22 quilt, -10 wood and fittings, -24 hall, -26 lamp glow,
# -27 door leaf.


def box(m, pos, size, color, tex="grain", tag=-10, scale=2.6, rot=None):
    m.box(pos, size, color, tex, scale=scale, spec=tag, rot=rot)


def rail(m, pos, size, color, rot=None):
    box(m, pos, size, color, "elm", rot=rot)


def quilt(m, origin, width, depth):
    """Part 22's diagonal-stitched teal quilt with two satin hem bands, laid at `origin`."""
    x, z = np.meshgrid(np.linspace(-width / 2, width / 2, 49), np.linspace(-depth / 2, depth / 2, 57))
    seam = np.abs(np.sin(15 * (x + z)) * np.sin(15 * (x - z)))
    h = -0.009 + 0.014 * seam**0.55 + 0.008 * np.sin(28 * x + np.sin(5 * z))
    # Drape over the side facing the room.
    over = np.clip((-x - (width / 2 - 0.16)) / 0.16, 0, 1)
    h = h - 0.30 * over**1.6
    xx = x - 0.04 * over
    grid = np.stack((xx, h, z), -1) + origin
    n0, n1 = x.shape
    i = np.arange(x.size).reshape(x.shape)[:-1, :-1].ravel()
    from model import col
    tint = (seam.ravel()[:, None] * 0.26 + 0.8) * col("418891")
    m.mesh(grid.reshape(-1, 3), i[:, None] + [0, n1, n1 + 1, 1], np.stack((x, z), -1).reshape(-1, 2) * 2.6,
           tint, "cloth", 0.56, -22)
    for zz in (-depth / 2 + 0.33, -depth / 2 + 0.36):
        box(m, origin + [-0.02, 0.016, zz], [width - 0.05, 0.004, 0.012], "deaa68", tag=-22)


def lamp(m, at):
    x, y, z = at
    m.lathe([x, y - 0.33, z], [(0, 0.075), (0.02, 0.075), (0.03, 0.02), (0.3, 0.016), (0.31, 0.0)],
            "6d3b24", "metal", 12, spec=-10)
    m.lathe([x, y, z], [(-0.09, 0.12), (0.1, 0.075), (0.105, 0.0)], "ffbf65", "rib", 14, spec=-26)
    for a, r in [(-0.09, 0.121), (0.095, 0.077)]:
        m.lathe([x, y, z], [(a, r), (a + 0.008, r)], "995025", spec=-10)


def bedroom():
    m = Mesh()
    # Warm ribbed carpet and terracotta plaster, as in Part 22.
    box(m, [0, -0.035, 0], [8, 0.07, 8], "bb8960", "rib", -21)
    box(m, [0, 1.5, SOUTH - 0.05], [EAST - WEST + 0.4, 3.0, 0.1], "b06649", "plaster", -19)
    box(m, [EAST + 0.05, 1.5, 0], [0.1, 3.0, NORTH - SOUTH + 0.4], "b06649", "plaster", -19)
    box(m, [WEST - 0.05, 1.5, 0], [0.1, 3.0, NORTH - SOUTH + 0.4], "b06649", "plaster", -19)
    # North wall with the doorway.
    left, right = DOOR_X - DOOR_W / 2, DOOR_X + DOOR_W / 2
    for x0, x1 in ((WEST - 0.2, left - 0.06), (right + 0.06, EAST + 0.2)):
        box(m, [(x0 + x1) / 2, 1.5, NORTH + 0.05], [x1 - x0, 3.0, 0.1], "b06649", "plaster", -19)
    box(m, [DOOR_X, (DOOR_H + 0.06 + 3.0) / 2, NORTH + 0.05], [DOOR_W + 0.12, 3.0 - DOOR_H - 0.06, 0.1], "b06649", "plaster", -19)
    # Architrave and the reveal through the wall.
    for x in (left - 0.03, right + 0.03):
        rail(m, [x, DOOR_H / 2, NORTH - 0.012], [0.06, DOOR_H + 0.06, 0.03], "874230")
        rail(m, [x + (0.03 if x < DOOR_X else -0.03), DOOR_H / 2, NORTH + 0.05], [0.012, DOOR_H, 0.12], "a15a37")
    rail(m, [DOOR_X, DOOR_H + 0.03, NORTH - 0.012], [DOOR_W + 0.18, 0.06, 0.03], "874230")
    rail(m, [DOOR_X, 0.006, NORTH + 0.05], [DOOR_W, 0.012, 0.12], "6b3423")
    # Skirting on every wall.
    for y, h, c in ((0.06, 0.12, "573027"), (0.13, 0.02, "874230")):
        rail(m, [0, y, SOUTH + 0.005], [EAST - WEST, h, 0.03], c)
        rail(m, [EAST - 0.005, y, 0], [0.03, h, NORTH - SOUTH], c)
        rail(m, [WEST + 0.005, y, 0], [0.03, h, NORTH - SOUTH], c)
        rail(m, [(WEST + left) / 2, y, NORTH - 0.005], [left - WEST, h, 0.03], c)
        rail(m, [(right + EAST) / 2, y, NORTH - 0.005], [EAST - right, h, 0.03], c)
    box(m, [0, 3.0, 0], [8, 0.05, 8], "d9a976", "plaster", -19)
    # The bed against the east wall, head to the north: frame, mattress, quilt and pillows.
    bx, bz, length = BED_X, BED_Z, BED_L
    box(m, [bx, 0.2, bz], [1.25, 0.3, length], "452738", "elm")
    rail(m, [bx - 0.63, 0.24, bz], [0.06, 0.34, length + 0.02], "573027")
    for z in (bz - length / 2, bz + length / 2):
        rail(m, [bx, 0.34 if z < bz else 0.62, z], [1.3, 0.68 if z < bz else 1.24, 0.07], "733c24")
    for x in (bx - 0.6, bx + 0.6):
        for z in (bz - length / 2, bz + length / 2):
            rail(m, [x, 0.1, z], [0.07, 0.2, 0.07], "5b392b")
    box(m, [bx, 0.43, bz], [1.2, 0.16, length - 0.06], "e9dcc2", "cloth", -10)
    quilt(m, A([bx, 0.525, bz - 0.12]), 1.32, length - 0.3)
    for s in (-1, 1):
        m.ball([bx + 0.27 * s, 0.6, bz + length / 2 - 0.27], [0.25, 0.08, 0.15], "ffebc3", "cloth", 14, spec=-10)
    # Bedside table at the head of the bed; the one lamp stands on the chest of drawers.
    tx, tz = BED_X - 0.88, NORTH - 0.26
    box(m, [tx, 0.25, tz], [0.42, 0.5, 0.38], "6b3423", "elm")
    rail(m, [tx, 0.505, tz], [0.45, 0.025, 0.41], "874230")
    lamp(m, LAMP)
    # A chest of drawers on the south wall and a framed print, for depth behind him.
    box(m, [-0.4, 0.42, SOUTH + 0.26], [1.1, 0.84, 0.48], "5a2f22", "elm")
    for j in range(3):
        rail(m, [-0.4, 0.15 + 0.26 * j, SOUTH + 0.505], [1.02, 0.22, 0.02], "874230")
        for s in (-1, 1):
            m.ball([-0.4 + 0.3 * s, 0.15 + 0.26 * j, SOUTH + 0.52], 0.018, "cc9142", "metal", 8, spec=-10)
    for d, w, h, c in [(0, 0.62, 0.8, "6c361f"), (0.012, 0.56, 0.74, "ecb883"), (0.016, 0.44, 0.6, "42707a")]:
        box(m, [-0.4, 1.55, SOUTH + 0.02 + d], [w, h, 0.02], c)
    # A rug edge under the workout so the floor has a contact line.
    box(m, [0, 0.004, -0.25], [1.4, 0.008, 2.4], "9b4b2c", "cloth", -21)
    for x in (-0.66, 0.66):
        box(m, [x, 0.006, -0.25], [0.04, 0.006, 2.4], "d59854", "cloth", -21)
    return m


def hall():
    """The lit hall beyond the door: boards, a runner, wainscot and two warm wall lights."""
    m = Mesh()
    z0, depth = NORTH + 0.1, 1.5
    zc = z0 + depth / 2
    box(m, [DOOR_X, -0.018, zc], [5.0, 0.036, depth], "985738", "elm", -24)
    box(m, [DOOR_X, 0.004, zc], [4.2, 0.009, 0.82], "9a4230", "cloth", -24)
    box(m, [DOOR_X, 1.5, z0 + depth + 0.05], [5.0, 3.0, 0.1], "c48a59", "plaster", -24)
    box(m, [DOOR_X, 0.55, z0 + depth - 0.02], [5.0, 1.1, 0.04], "535751", "elm", -24)
    box(m, [DOOR_X, 2.6, zc], [5.0, 0.05, depth], "d9a976", "plaster", -24)
    for s in (-1, 1):
        box(m, [DOOR_X + 2.5 * s, 1.5, zc], [0.1, 3.0, depth], "c48a59", "plaster", -24)
        with m.at([DOOR_X + 0.85 * s, 1.78, z0 + depth - 0.02], ry(180)):
            m.lathe([0, 0, 0.11], [(-0.061, 0.094), (0.105, 0.059), (0.11, 0.002)], "ffbf65", "rib", 12, spec=-26)
            rail(m, [0, -0.088, 0], [0.089, 0.24, 0.027], "693d28")
    # A framed picture between the lights.
    for d, w, h, c in [(0, 0.5, 0.62, "6c361f"), (0.01, 0.44, 0.56, "e4c08f")]:
        box(m, [DOOR_X, 1.55, z0 + depth - 0.03 - d], [w, h, 0.02], c, tag=-24)
    return m


def door(m, angle):
    """The door leaf hinged on the west jamb. angle 0 is shut, positive swings it into the room."""
    with m.at(HINGE, ry(angle)):
        box(m, [DOOR_W / 2, DOOR_H / 2, 0.0], [DOOR_W - 0.02, DOOR_H - 0.02, 0.04], "793722", "elm", -27)
        for y in (0.52, 1.5):
            for s in (-1, 1):
                box(m, [DOOR_W / 2, y, s * 0.022], [DOOR_W - 0.22, 0.78, 0.008], "a15a37", "elm", -27)
        for s in (-1, 1):
            m.ball([DOOR_W - 0.08, 0.99, s * 0.04], 0.03, "cc9142", "metal", 10, spec=-10)
