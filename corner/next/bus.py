"""A city bus built for Hard Boiled. Metres. +Z forward, +X the bus's left, Y up, floor at y = 0.

The cabin is 2.4 m wide with a 0.6 m aisle. Paired seats stand at a 0.75 m pitch with their
cushions 0.45 m off the floor. The hero row is at z = 0. Nothing stands in front of it but the
standing bay beside the middle doors, so a camera there sees knees, feet and hands. Outside, only
the door-side flank is built: that is all the curb ever shows.
"""

from functools import lru_cache

import numpy as np
from model import A, Mesh, rx, ry

HALF = 1.2  # inside half width
SKIN = 1.27  # outside half width
FLOOR = 0.36  # cabin floor above the road
SILL, HEAD = 0.92, 1.78  # window opening
CEIL = 2.08
ROOF = 2.52  # top of the body above the cabin floor
REAR, NOSE = -4.55, 7.15
PITCH = 0.75
CUSHION = 0.45
AISLE_SEAT, WINDOW_SEAT = 0.525, 0.975
ROWS = [-3.0, -2.25, -1.5, -0.75, 0.0, 2.85, 3.6, 4.35, 5.1]
BENCH = -3.85
DOOR = (0.75, 2.05)  # middle doors, in the right-hand wall
FRONT_DOOR = (5.78, 6.98)
PARTITION = 5.62
BAY, BAY_SHIFT, PILLAR = 1.5, -0.40, 0.12  # pillars stand at BAY * k + BAY_SHIFT, as in afternoon.glsl
RAIL_X, RAIL_Y = 0.42, 1.87
STRAPS = [(s * RAIL_X, z) for s in (-1, 1) for z in (0.5, 0.95, 1.4, 1.85, 2.3)]
AXLES = (-2.35, 4.55)
WHEEL = 0.48
SIGN = (0.78, 2.02, 2.07, 2.225)  # route sign over the middle doors: z0, z1, y0, y1
FRONT_SIGN = (-0.78, 0.78, 2.12, 2.315)  # the same words across the front: x0, x1, y0, y1
LAMPS = [(6.86, 0.60), (3.3, 0.40), (-0.6, 0.40), (-4.25, 0.60), (6.9, 2.3), (-4.3, 2.3), (2.24, 2.148), (0.56, 2.148)]

WALL, COVE, CEILING, FLOORING = "c4c9cf", "d6dadd", "e3e5e6", "474b55"
SHELL, FABRIC, FLECK = "7a828e", "2b7a72", "38938a"
STEEL, RED, EDGE = "aeb4bb", "c63a2c", "d9b23a"
CREAM, TEAL, SKIRT, RUBBER, GLASS = "ece9de", "2c8d8b", "39434f", "1b1c20", "27323f"
INSIDE, OUTSIDE, LIT, BODY, PANE, AMBER, LED = -21, -22, -23, -24, -25, -26, -27

FONT = {
    "N": ["10001", "11001", "10101", "10101", "10011", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    " ": ["000"] * 7,
}
ROUTE = "NOT IN SERVICE"


def pillars(z0=REAR, z1=NOSE):
    k = np.arange(np.ceil((z0 - BAY_SHIFT) / BAY), np.floor((z1 - BAY_SHIFT) / BAY) + 1)
    return (BAY * k + BAY_SHIFT).tolist()


def sign_texture(text=ROUTE, dot=6):
    """Amber dot-matrix lettering on black, eight-bit RGB, top row first."""
    columns = []
    for ch in text:
        glyph = FONT[ch]
        columns.extend(["".join(row[i] for row in glyph) for i in range(len(glyph[0]))] + ["0" * 7])
    grid = np.array([[c == "1" for c in column] for column in columns[:-1]]).T
    grid = np.pad(grid, ((2, 2), (3, 3)))
    h, w = grid.shape
    y, x = (np.mgrid[: h * dot, : w * dot] % dot - (dot - 1) / 2) / dot
    glow = np.clip(1.15 - 2.6 * np.hypot(x, y), 0, 1)
    lit = np.kron(grid, np.ones((dot, dot)))
    image = (0.045 + 0.955 * lit) * glow
    return (np.clip(image[:, :, None] * [255, 168, 40], 0, 255)).astype(np.uint8)


def _wall(m, s, z0, z1, y0, y1, colour, tex="plaster", tag=INSIDE, x=HALF):
    m.quad([[s * x, y0, z0], [s * x, y0, z1], [s * x, y1, z1], [s * x, y1, z0]], colour, tex,
           tile=((z1 - z0) * 1.2, (y1 - y0) * 1.2), spec=tag)


def _seat(m, x, z):
    m.box([x, CUSHION - 0.045, z + 0.07], [0.43, 0.09, 0.44], FABRIC, "cloth", scale=7, spec=INSIDE)
    m.box([x, CUSHION - 0.012, z + 0.07], [0.33, 0.03, 0.34], FLECK, "cloth", scale=9, spec=INSIDE)
    m.box([x, CUSHION - 0.115, z + 0.07], [0.44, 0.05, 0.45], SHELL, "plaster", spec=INSIDE)
    with m.at([x, 0.43, z - 0.165], rx(-10)):
        m.box([0, 0.31, -0.036], [0.43, 0.63, 0.07], SHELL, "plaster", spec=INSIDE)
        m.box([0, 0.31, 0.012], [0.38, 0.52, 0.035], FABRIC, "cloth", scale=7, spec=INSIDE)
        m.box([0, 0.40, 0.03], [0.26, 0.2, 0.012], FLECK, "cloth", scale=9, spec=INSIDE)


def _pair(m, s, z):
    """Two seats on one frame, s = +1 on the bus's left."""
    for x in (AISLE_SEAT, WINDOW_SEAT):
        _seat(m, s * x, z)
    with m.at([s * AISLE_SEAT, 0.43, z - 0.165], rx(-10)):
        d = -s * 0.2
        m.tube([[d, 0.56, -0.036], [d, 0.72, -0.036], [d + s * 0.22, 0.72, -0.036], [d + s * 0.22, 0.62, -0.036]],
               0.014, STEEL, "metal", 6, spec=INSIDE)
    m.tube([[s * 0.36, 0, z + 0.1], [s * 0.36, 0.33, z + 0.1]], 0.022, SKIRT, "metal", 6, spec=INSIDE)
    m.box([s * 0.75, 0.31, z + 0.1], [0.9, 0.04, 0.06], SKIRT, "metal", spec=INSIDE)
    m.box([s * (HALF - 0.03), 0.2, z + 0.1], [0.06, 0.26, 0.3], SKIRT, "metal", spec=INSIDE)


def _pole(m, x, z, top=RAIL_Y, button=1.25):
    m.tube([[x, 0, z], [x, top, z]], 0.017, STEEL, "metal", 8, spec=INSIDE, tile=(1, 6))
    if button:
        m.box([x, button, z + 0.022], [0.05, 0.08, 0.03], RED, "flat", spec=INSIDE)
        m.box([x, button, z + 0.04], [0.026, 0.026, 0.012], "f1efe6", "flat", spec=INSIDE)


@lru_cache(None)
def interior():
    """Everything fixed inside the cabin, as packed vertex arrays."""
    m = Mesh()
    f = dict(spec=INSIDE)
    m.quad([[-HALF, 0, REAR], [HALF, 0, REAR], [HALF, 0, NOSE], [-HALF, 0, NOSE]], FLOORING, "metal",
           tile=(3, 14), **f)
    for s in (-1, 1):
        m.quad([[s * 0.31, 0.003, REAR], [s * 0.29, 0.003, REAR], [s * 0.29, 0.003, PARTITION],
                [s * 0.31, 0.003, PARTITION]], "70757e", "flat", **f)
    # Standing bay beside the middle doors: a worn yellow line on the floor.
    m.quad([[-HALF, 0.004, DOOR[0] - 0.12], [-0.42, 0.004, DOOR[0] - 0.12], [-0.42, 0.004, DOOR[0] - 0.06],
            [-HALF, 0.004, DOOR[0] - 0.06]], EDGE, "metal", **f)
    m.quad([[-HALF, 0.004, DOOR[1] + 0.06], [-0.42, 0.004, DOOR[1] + 0.06], [-0.42, 0.004, DOOR[1] + 0.12],
            [-HALF, 0.004, DOOR[1] + 0.12]], EDGE, "metal", **f)
    m.quad([[-0.48, 0.004, DOOR[0] - 0.12], [-0.42, 0.004, DOOR[0] - 0.12], [-0.42, 0.004, DOOR[1] + 0.12],
            [-0.48, 0.004, DOOR[1] + 0.12]], EDGE, "metal", **f)
    openings = {1: [], -1: [DOOR, FRONT_DOOR]}
    for s in (-1, 1):
        spans, z = [], REAR
        for a, b in openings[s]:
            spans.append((z, a))
            z = b
        spans.append((z, NOSE))
        for a, b in spans:
            _wall(m, s, a, b, 0, 0.24, SKIRT, "metal")
            _wall(m, s, a, b, 0.24, SILL, WALL)
            m.box([s * (HALF - 0.02), SILL, (a + b) / 2], [0.07, 0.035, b - a], STEEL, "metal", **f)
            _wall(m, s, a, b, HEAD, HEAD + 0.02, STEEL, "metal")
            for p in pillars(a, b):
                if a + 0.02 < p < b - 0.02:
                    m.box([s * (HALF + 0.01), (SILL + HEAD) / 2, p], [0.07, HEAD - SILL, PILLAR], WALL, "plaster", **f)
            for edge in (a, b):
                if REAR < edge < NOSE:
                    m.box([s * (HALF + 0.01), HEAD / 2 + 0.1, edge], [0.09, HEAD + 0.2, 0.08], SKIRT, "metal", **f)
        for a, b in openings[s]:
            _wall(m, s, a, b, 1.97, HEAD + 0.02, SKIRT, "metal")
        # Cove between the window heads and the ceiling, with a row of plain coloured cards.
        m.quad([[s * HALF, HEAD, REAR], [s * HALF, HEAD, NOSE], [s * 0.86, CEIL, NOSE], [s * 0.86, CEIL, REAR]],
               COVE, "plaster", tile=(1, 9), **f)
        for i, z in enumerate(np.arange(REAR + 0.7, PARTITION - 0.5, 1.5)):
            tint = ["d8a05a", "6f93b8", "c66a5a", "88a86c", "b9a7cf", "d8c46a", "5f9c97"][i % 7]
            m.quad([[s * 1.155, HEAD + 0.04, z], [s * 1.155, HEAD + 0.04, z + 1.02], [s * 0.905, CEIL - 0.04, z + 1.02],
                    [s * 0.905, CEIL - 0.04, z]], tint, "cloth", tile=(2, 1), **f)
            m.quad([[s * 1.13, HEAD + 0.075, z + 0.08], [s * 1.13, HEAD + 0.075, z + 0.5], [s * 1.05, HEAD + 0.15, z + 0.5],
                    [s * 1.05, HEAD + 0.15, z + 0.08]], "f3efe2", "flat", **f)
        # Ceiling rail with its hangers, and the strip lamp beside it.
        m.tube([[s * RAIL_X, RAIL_Y, REAR + 0.5], [s * RAIL_X, RAIL_Y, PARTITION - 0.2]], 0.016, STEEL, "metal", 8,
               tile=(1, 20), **f)
        for z in np.arange(REAR + 0.8, PARTITION - 0.3, 1.5):
            m.tube([[s * RAIL_X, RAIL_Y, z], [s * (RAIL_X + 0.05), CEIL, z]], 0.011, STEEL, "metal", 6, **f)
        m.box([s * 0.62, CEIL - 0.012, (REAR + PARTITION) / 2], [0.16, 0.02, PARTITION - REAR - 0.8], "fbf6e4", "flat",
              spec=LIT)
    m.quad([[-0.86, CEIL, REAR], [0.86, CEIL, REAR], [0.86, CEIL, NOSE], [-0.86, CEIL, NOSE]], CEILING, "plaster",
           tile=(2, 12), **f)
    for z in np.arange(REAR + 1.0, PARTITION, 1.5):
        m.box([0, CEIL - 0.004, z], [1.7, 0.006, 0.02], "b9bec4", "flat", **f)
    # A small loudspeaker over the standing bay.
    m.lathe([0.0, CEIL - 0.01, 1.0], [(0, 0.085), (-0.012, 0.08), (-0.014, 0.0)], "3b3f47", "metal", 12, **f)
    m.lathe([0.0, CEIL - 0.016, 1.0], [(0, 0.1), (-0.006, 0.098), (-0.004, 0.085)], "c9cdd2", "metal", 12, **f)
    # Rear wall and its window, and the bench across the back.
    m.quad([[-HALF, 0, REAR], [HALF, 0, REAR], [HALF, 1.0, REAR], [-HALF, 1.0, REAR]], WALL, "plaster", tile=(3, 1), **f)
    m.quad([[-HALF, 1.7, REAR], [HALF, 1.7, REAR], [HALF, CEIL, REAR], [-HALF, CEIL, REAR]], WALL, "plaster", **f)
    for x in (-HALF + 0.08, HALF - 0.08):
        m.box([x, 1.35, REAR], [0.16, 0.7, 0.05], WALL, "plaster", **f)
    for x in (-0.9, -0.45, 0.0, 0.45, 0.9):
        _seat(m, x, BENCH)
    for z in ROWS:
        for s in (-1, 1):
            if s < 0 and FRONT_DOOR[0] - 0.9 < z:
                continue
            _pair(m, s, z)
    # Poles at the doors and the standing bay. None stands in front of the hero row.
    for x, z in [(-0.97, DOOR[0] - 0.09), (-0.97, DOOR[1] + 0.09), (1.02, 2.45), (0.36, 2.72), (-0.36, 2.72),
                 (0.36, -1.62), (-0.36, -3.12), (0.36, 4.22), (-0.36, 5.0)]:
        _pole(m, x, z)
    m.tube([[HALF - 0.1, 0.95, 0.55], [HALF - 0.1, 0.95, 2.45]], 0.016, STEEL, "metal", 8, **f)
    m.tube([[1.02, 0.95, 2.45], [HALF - 0.1, 0.95, 2.45]], 0.016, STEEL, "metal", 8, **f)
    m.tube([[-0.36, RAIL_Y, 2.72], [0.36, RAIL_Y, 2.72]], 0.016, STEEL, "metal", 8, **f)
    # The driver's partition, far forward: dark, with the daylight of the windscreen beyond it.
    m.box([0.67, 1.0, PARTITION], [1.06, 2.0, 0.05], "15171c", "metal", **f)
    m.box([0.67, 1.45, PARTITION - 0.03], [0.9, 0.75, 0.012], "20262f", "flat", **f)
    m.box([0.12, 1.0, PARTITION + 0.5], [0.04, 2.0, 1.0], "15171c", "metal", **f)
    m.box([0.0, 1.55, NOSE - 0.02], [2.3, 0.95, 0.02], "fdf3dc", "flat", spec=LIT)
    m.box([0.0, 0.55, NOSE - 0.03], [2.4, 1.1, 0.04], SKIRT, "metal", **f)
    return m.pack()


def straps(m, swing):
    """Hanging loops in the standing bay. `swing` gives each strap's angle fore and aft in degrees."""
    for i, (x, z) in enumerate(STRAPS):
        a = swing(i)
        with m.at([x, RAIL_Y - 0.016, z], rx(a)):
            m.box([0, -0.085, 0], [0.026, 0.17, 0.006], "2f333b", "cloth", spec=INSIDE)
            ring = [[0, -0.17 - 0.052 + 0.052 * np.cos(t), 0.058 * np.sin(t)] for t in np.linspace(0, 2 * np.pi, 9)]
            m.tube(ring, 0.011, "d7d2c4", "plaster", 5, spec=INSIDE, cap=False)


def leaves(m, opened, span=DOOR, tag=INSIDE, x=-HALF - 0.03):
    """Two bi-fold leaves in a doorway of the right-hand wall. opened runs 0 shut to 1 folded back."""
    z0, z1 = span
    half = (z1 - z0) / 2
    w = half / 2
    a = 86 * opened
    for z, k in ((z0, 1), (z1, -1)):
        with m.at([x, 0, z], ry(k * a)):
            _leaf(m, k * w / 2, w, tag)
            with m.at([0, 0, k * w], ry(-2 * k * a)):
                _leaf(m, k * w / 2, w, tag)


def _leaf(m, zc, w, tag):
    m.box([0, 0.99, zc], [0.035, 1.94, w - 0.012], SKIRT, "metal", spec=tag)
    m.box([-0.004, 1.3, zc], [0.045, 1.05, w - 0.1], GLASS, "flat", spec=PANE if tag == BODY else tag)
    m.box([0, 0.45, zc], [0.05, 0.03, w - 0.03], EDGE, "metal", spec=tag)


@lru_cache(None)
def exterior():
    """The door-side flank as the curb sees it: coachwork, glass, wheels, lamps and the route sign."""
    m = Mesh()
    x = -SKIN
    low = -FLOOR + 0.3

    def panel(z0, z1, y0, y1, colour, tex="plaster", tag=BODY, out=0.0):
        m.quad([[x - out, y0, z0], [x - out, y0, z1], [x - out, y1, z1], [x - out, y1, z0]], colour, tex,
               tile=((z1 - z0) * 0.7, (y1 - y0) * 0.7), spec=tag)

    spans, z = [], REAR
    for a, b in (DOOR, FRONT_DOOR):
        spans.append((z, a))
        z = b
    spans.append((z, NOSE))
    for a, b in spans:
        panel(a, b, low, 0.2, SKIRT, "metal")
        panel(a, b, 0.2, 0.62, CREAM)
        panel(a, b, 0.62, 0.8, TEAL)
        panel(a, b, 0.8, SILL, CREAM)
        panel(a, b, SILL, HEAD, GLASS, "flat", PANE, 0.004)
        for p in pillars(a, b):
            if a + 0.05 < p < b - 0.05:
                panel(p - 0.03, p + 0.03, SILL, HEAD, "10141a", "flat", BODY, 0.008)
        panel(a, b, HEAD, ROOF - 0.12, CREAM)
    for a, b in (DOOR, FRONT_DOOR):
        panel(a, b, 1.97, ROOF - 0.12, CREAM)
        panel(a, b, low, 0.0, SKIRT, "metal")
        m.box([x + 0.16, -0.012, (a + b) / 2], [0.34, 0.03, b - a], EDGE, "metal", spec=BODY)
        m.box([x + 0.02, 1.0, a - 0.035], [0.1, 1.98, 0.07], SKIRT, "metal", spec=BODY)
        m.box([x + 0.02, 1.0, b + 0.035], [0.1, 1.98, 0.07], SKIRT, "metal", spec=BODY)
    # Rounded shoulder up to the roof, the roof itself and the two ends.
    m.quad([[x, ROOF - 0.12, REAR], [x, ROOF - 0.12, NOSE], [x + 0.2, ROOF, NOSE], [x + 0.2, ROOF, REAR]], CREAM,
           "plaster", tile=(8, 1), spec=BODY)
    m.quad([[x + 0.2, ROOF, REAR], [x + 0.2, ROOF, NOSE], [SKIN - 0.2, ROOF, NOSE], [SKIN - 0.2, ROOF, REAR]],
           "d9d6cc", "plaster", tile=(8, 2), spec=BODY)
    m.box([0, ROOF + 0.12, 1.2], [1.7, 0.24, 3.4], "cfccc2", "plaster", spec=BODY)
    for z in (REAR - 0.05, NOSE + 0.05):
        m.quad([[x, low, z], [SKIN, low, z], [SKIN, ROOF - 0.1, z], [x, ROOF - 0.1, z]], CREAM, "plaster",
               tile=(2, 2), spec=BODY)
    m.quad([[x - 0.01, 0.95, NOSE + 0.06], [SKIN, 0.95, NOSE + 0.06], [SKIN, 2.0, NOSE + 0.06], [x - 0.01, 2.0, NOSE + 0.06]],
           GLASS, "flat", spec=PANE)
    m.box([x + 0.05, low + 0.03, (REAR + NOSE) / 2], [0.1, 0.06, NOSE - REAR + 0.2], "20242b", "metal", spec=BODY)
    # Wheels in their arches.
    for z in AXLES:
        y = -FLOOR + WHEEL
        ring = [(WHEEL + 0.12) * np.array([0, np.sin(t), np.cos(t)]) for t in np.linspace(-0.1, np.pi + 0.1, 11)]
        for p, q in zip(ring, ring[1:]):
            m.quad([[x - 0.012, y + p[1], z + p[2]], [x - 0.012, y + q[1], z + q[2]], [x - 0.012, y, z + q[2] * 0.2],
                    [x - 0.012, y, z + p[2] * 0.2]], "0d0e12", "flat", spec=BODY)
        with m.at([x + 0.17, y, z]):
            profile = [(-0.15, 0.0), (-0.15, WHEEL * 0.62), (-0.13, WHEEL * 0.95), (-0.06, WHEEL), (0.1, WHEEL)]
            pts = [[A([h, r * np.sin(t), r * np.cos(t)]) for t in np.linspace(0, 2 * np.pi, 19)[:-1]] for h, r in profile]
            m.rings(A(pts), RUBBER, "grain", 0.5, BODY, tile=(6, 1))
            hub = [[A([h, r * np.sin(t), r * np.cos(t)]) for t in np.linspace(0, 2 * np.pi, 11)[:-1]]
                   for h, r in [(-0.152, 0.0), (-0.16, 0.2), (-0.15, 0.29)]]
            m.rings(A(hub), "9aa0a8", "metal", 0.4, BODY)
    # Hazard lamps, their housings, and the route sign over the middle doors.
    for z, y in LAMPS:
        m.box([x - 0.006, y, z], [0.03, 0.085, 0.2], "2a2d33", "flat", spec=BODY)
        m.box([x - 0.02, y, z], [0.02, 0.06, 0.16], "ffa21c", "flat", spec=AMBER)
    z0, z1, y0, y1 = SIGN
    m.box([x - 0.006, (y0 + y1) / 2, (z0 + z1) / 2], [0.03, y1 - y0 + 0.05, z1 - z0 + 0.06], "17181c", "flat", spec=BODY)
    m.quad([[x - 0.024, y0, z0], [x - 0.024, y0, z1], [x - 0.024, y1, z1], [x - 0.024, y1, z0]], "ffffff", "route",
           spec=LED, uv=A([[0, 0], [1, 0], [1, 1], [0, 1]]))
    front(m)
    return m.pack()


def front(m):
    """The face of the bus, seen only from ahead: screen, sign, lamps and bumper."""
    z = NOSE + 0.06
    low = -FLOOR + 0.3
    m.box([0, 1.475, z + 0.004], [0.05, 1.05, 0.012], "14171c", "flat", spec=BODY)
    m.box([0, 0.9, z + 0.01], [2 * SKIN + 0.02, 0.1, 0.03], "20242b", "metal", spec=BODY)
    m.box([0, low + 0.09, z + 0.05], [2 * SKIN + 0.06, 0.26, 0.14], "23272e", "metal", spec=BODY)
    m.box([0, 0.36, z + 0.012], [0.9, 0.2, 0.02], "2b3038", "metal", spec=BODY)
    for s in (-1, 1):
        m.box([s * 0.92, 0.36, z + 0.012], [0.34, 0.17, 0.03], "f6f1dc", "flat", spec=LIT)
        m.box([s * 1.14, 0.36, z + 0.012], [0.09, 0.17, 0.03], "ffa21c", "flat", spec=AMBER)
        m.box([s * 1.17, 2.2, z + 0.012], [0.1, 0.07, 0.03], "ffa21c", "flat", spec=AMBER)
        # A wiper parked on each half of the screen, and a mirror on its arm.
        m.tube([[s * 0.16, 0.98, z + 0.02], [s * 0.86, 1.2, z + 0.02]], 0.012, "0c0d10", "flat", 4, spec=BODY)
        m.tube([[s * SKIN, 1.86, z - 0.05], [s * (SKIN + 0.2), 1.9, z + 0.22], [s * (SKIN + 0.2), 1.62, z + 0.24]], 0.016,
               "1b1d22", "metal", 5, spec=BODY)
        m.box([s * (SKIN + 0.2), 1.5, z + 0.24], [0.15, 0.32, 0.05], "1b1d22", "metal", spec=BODY)
    x0, x1, y0, y1 = FRONT_SIGN
    m.box([(x0 + x1) / 2, (y0 + y1) / 2, z + 0.004], [x1 - x0 + 0.08, y1 - y0 + 0.07, 0.03], "17181c", "flat", spec=BODY)
    m.quad([[x0, y0, z + 0.022], [x1, y0, z + 0.022], [x1, y1, z + 0.022], [x0, y1, z + 0.022]], "ffffff", "route",
           spec=LED, uv=A([[0, 0], [1, 0], [1, 1], [0, 1]]))
