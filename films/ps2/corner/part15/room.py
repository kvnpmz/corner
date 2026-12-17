"""A table for two against a wall, in the materials and light of the study's saloon.

Metres, Y up.  The men sit on the bench facing +Z with the table in front of them.  Everything
here carries the room's material tag, which `characters/episode.glsl` lights.
"""

import numpy as np

from model import A, O, ease, pi

TOP = 0.766          # table top
EDGE = 0.318          # the edge of the table nearest the men
DEPTH = 1.01 - EDGE
HALF = 0.98          # half the table's width
TABLE_Z = EDGE + DEPTH / 2
BENCH_Z = -0.07
APRON = 0.678        # low edge, above the seated knee envelope
PAD = 0.457          # loaded cushion under both seats
WALL_Z = -0.50
SEATS = dict(M=-0.355, G=0.355)
MUGS = dict(M=A([-0.07, TOP, 0.745]), G=A([0.11, TOP, 0.688]))
TAG = -10

DEFINES = "".join(
    f"#define {name} {value:.4f}\n"
    for name, value in dict(TABLE_TOP=TOP, TABLE_Z=TABLE_Z, TABLE_HALF=HALF, BENCH_Z=BENCH_Z).items()
)


def wood(m, p, size, c="75412b", tex="elm", scale=1.5, **kwargs):
    m.box(p, size, c, tex, scale=scale, spec=TAG, **kwargs)


def make(m):
    """The fixed set: plank floor, plaster over a dark wainscot, a bench and the table."""
    for i in range(-9, 24):
        wood(m, [0, -0.023, i * 0.189], [9, 0.046, 0.188], "8c553b", scale=1.24, ofs=(0, i * 0.353))
    with m.at([0, 0, WALL_Z]):
        wood(m, [0, 1.8, -0.095], [12, 3.8, 0.15], "9d755c", "plaster", 1.26)
        for i in range(-20, 21):
            wood(m, [i * 0.214, 0.434, 0], [0.212, 0.869, 0.043], "4a3b33", "panel", 0.74, ofs=(i * 0.123, 0))
        for y, h, c in [(0.054, 0.108, "2a2422"), (0.827, 0.074, "2e2623"), (0.876, 0.038, "8c5738"), (0.902, 0.012, "d29658"), (2.35, 0.122, "583930")]:
            wood(m, [0, y, 0.031], [12, h, 0.065], c)
        for x in (-2.36, -1.64, -1.37, 1.37, 1.64, 2.36):
            wood(m, [x, 1.63, 0.012], [0.045, 1.44, 0.05], "694131", scale=0.35)
        for y,h,c in [(1.86,.014,"cc9451"),(1.92,.102,"5a332a"),(1.99,.032,"8a5038")]:
            wood(m, [0, y, .018], [12,h,.071], c, scale=.8)
    # Bench: seat, cushion and a railed back.
    for x in (-HALF + 0.06, 0.0, HALF - 0.06):
        wood(m, [x, 0.4785, BENCH_Z - 0.205], [0.05, 0.957, 0.05], "543028", scale=0.32)
        wood(m, [x, 0.2175, BENCH_Z + 0.19], [0.05, 0.435, 0.05], "543028", scale=0.32)
    wood(m, [0, 0.396, BENCH_Z], [2 * HALF, 0.06, 0.46])
    wood(m, [0, PAD - 0.018, BENCH_Z], [2 * HALF - 0.01, 0.036, 0.458], "5a3033", "cloth", 2.4)
    for y in (0.63, 0.805, 0.914):
        wood(m, [0, y, BENCH_Z - 0.205], [2 * HALF - 0.05, 0.082, 0.043], "733a28")
    # Table: four legs, an apron and a slatted top with a brass edge.
    for sx in (-1, 1):
        for sz in (-1, 1):
            wood(m, [sx * (HALF - 0.075), 0.347, TABLE_Z + sz * (DEPTH / 2 - 0.07)], [0.063, 0.698, 0.064], "51352d", scale=0.32)
    wood(m, [0, (APRON + .708)/2, TABLE_Z], [2 * HALF - 0.14, .708 - APRON, DEPTH - 0.13], "643925")
    wood(m, [0, 0.726, TABLE_Z], [2 * HALF, 0.05, DEPTH], "8f5031")
    wood(m, [0, 0.742, TABLE_Z], [2 * HALF + 0.003, 0.008, DEPTH + 0.003], "dfa665", "metal")
    slat = DEPTH / 5
    for i in range(5):
        wood(m, [0, 0.758, TABLE_Z + (i - 2) * slat], [2 * HALF, 0.016, slat - 0.0005], "bd7748", ofs=(0.14 * i, i * 0.28))
    for key, at in MUGS.items():
        mug(m, at, 1 if key == "M" else -1)


def mug(m, at, handle):
    """The study's enamel mug, turned so each man's handle is to his outside hand."""
    with m.at(at):
        m.lathe(O, [(0, 0.037), (0.007, 0.048), (0.109, 0.049), (0.113, 0.045), (0.094, 0.043)], "dac898", "grain", 14, 0.67, TAG)
        m.lathe(O, [(0.105, 0.050), (0.114, 0.05), (0.115, 0.045), (0.111, 0.044)], "16424d", "metal", 14, 0.7, TAG)
        m.lathe(O, [(0.016, 0.0487), (0.021, 0.0488)], "23646e", "grain", 14, 0.6, TAG)
        m.lathe(O, [(0.096, 0.045), (0.096, 0)], "472524", "grain", 14, 0.5, TAG)
        a = np.linspace(0, pi, 9)
        p = np.stack([-handle * (0.044 + 0.039 * np.sin(a)), 0.060 + 0.036 * np.cos(a), a * 0], 1)
        m.tube(p, 0.009, "d6bf95", "grain", 6, 0.72, TAG)


def hooks(pose):
    """Keep sleeves, cuffs and hands on top of the table."""

    def press(world):
        # Support a full span of the sleeve before the lip. A vertex just
        # behind the lip may share a long triangle with the resting wrist.
        on = ease((world[:, 2] - EDGE + 0.110) / 0.035) * ease((HALF + 0.012 - np.abs(world[:, 0])) / 0.024)
        world[:, 1] += on * np.maximum(0, TOP + 0.002 - world[:, 1])

    def press_coat(world, faces):
        press(world)
        # Sparse forearm triangles can span 16 cm. Extrapolate from the
        # lower vertex through the table lip to the required height at its
        # opposite endpoint, and keep the largest lift at each shared point.
        i = faces.ravel()
        j = np.roll(faces, 1, axis=1).ravel()
        lip = EDGE - .0015
        floor = TOP + .0007
        y, z = world[:, 1], world[:, 2]
        crosses = (z[i] < lip) != (z[j] < lip)
        i, j = i[crosses], j[crosses]
        a, b = np.where(z[i] < lip, i, j), np.where(z[i] < lip, j, i)
        low = y[a] < floor
        a, b = a[low], b[low]
        np.maximum.at(y, b, floor + (floor - y[a]) * (z[b] - lip) / (lip - z[a]))

    def touch(side, q):
        over = (q[:, 2] > EDGE - 0.004) & (np.abs(q[:, 0]) < HALF)
        q[over, 1] = np.maximum(q[over, 1], TOP + 0.0005)

    def seat(q):
        # Ease the back of each thigh onto the already compressed pad.
        inside = (q[:, 2] < .25) & (q[:, 1] > .30)
        q[inside, 1] = np.maximum(q[inside, 1], PAD)

    pose.update(press=press, press_coat=press_coat, touch=touch, cushion=seat, seat_key=PAD)
    return pose


def uniforms(poses):
    """Room uniforms for a frame: the mugs and where each wrist rests."""
    values = dict(mugA=MUGS["M"], mugB=MUGS["G"])
    names = iter("ABCD")
    for p in poses:
        for side in "LR":
            w = p["P"]["wrist." + side]
            values["rest" + next(names)] = (*w, 0.34)
    for name in names:
        values["rest" + name] = (0.0, 9.0, 0.0, 0.0)
    return values
