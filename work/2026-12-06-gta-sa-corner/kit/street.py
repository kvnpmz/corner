"""street.py - the street as a component library and a scene description, emitted as forma.

Overcast rebuild, matching work/ref/top-downview.png.  That plan is a crossroads shot from
the south-west corner: a north-south main street between 4-5 storey terraces, a wide east-west
cross street, all four corners of the crossing chamfered, the hero car parked at the west kerb
of the main street just north of the crossing, and the man walking from the chamfered shop
corner to the car.  The camera lives in the cross street, looking north-east.

So the set is:
  * four blocks with a 45 deg chamfer at the crossing corner;
  * continuous 4-5 storey frontages on every block face: window grid, sills, string courses,
    balconies, shopfronts, awnings, blank sign bands;
  * the main street's carriageway x -5.2..5.2, pavements to the facades at x +/-8.55;
  * the cross street's carriageway y 54.0..65.25, pavements 52.5..54.0 and 65.25..68.0;
  * palms on both pavements; damp grey slabs; the hero's kerb bay kept clear.

Every facade is built by one generic `face()` from (origin, tangent, outward normal), so the
east-west faces of the crossing are the same code as the north-south ones.

Outputs:
    set.forma            geometry, one part per material
    cards.forma          the alpha-cut foliage
    scene/scene.json     blocks, depth bands, the hero's door and bay
    scene/lint.txt       floating / interpenetration / lane / density report

usage: python3 kit/street.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))

ROAD_HW = 4.2
KERB_W = 0.60
WALK_W = 2.20
FACADE_L = -7.00
FACADE_R = 7.00
Y0, Y1 = -46.0, 186.0

CROSS_Y0, CROSS_Y1 = 54.0, 65.25      # the cross street's carriageway
NORTH_FACE = 68.0                      # the north blocks' south facade line
SOUTH_FACE = 55.5                      # the south blocks' north facade line
CH = 2.0                               # the 45 deg corner cut, each way

# the hero: door on the west chamfer, car at the west kerb just north of the crossing
HERO_DOOR = (-7.35, 69.40)
HERO_PARK = (-3.30, 72.00)             # car centre; front bumper at y 69.93
CAR_L, CAR_W = 4.54, 1.80

PLACED = []
VEHICLES = []
CHAMFERS = []
CARDS = []
FOLIAGE = {"palm_frond", "shrub", "grass"}

_JIT = [0]


def box(sx, sy, sz, x, y, z, rot=None):
    _JIT[0] += 1
    n = _JIT[0]
    x += ((n * 37) % 11 - 5) * 0.0013
    y += ((n * 53) % 13 - 6) * 0.0013
    z += ((n * 29) % 7 - 3) * 0.0011
    sx *= 1 + ((n * 17) % 5 - 2) * 0.0002
    sy *= 1 + ((n * 23) % 7 - 3) * 0.0002
    sz *= 1 + ((n * 31) % 5 - 2) * 0.0002
    e = "box(%.3f, %.3f, %.3f)" % (sx, sy, sz)
    if rot:
        e += " | rot(%g, %g, %g)" % rot
    e += " | move(%.3f, %.3f, %.3f)" % (x, y, z)
    return e


def cyl(r, h, x, y, z, segs=8, axis="z"):
    return "cyl(%.3f, %.3f, segs=%d, z0=0, axis=%s) | move(%.3f, %.3f, %.3f)" % (
        r, h, segs, axis, x, y, z)


def cone(r0, r1, h, x, y, z, segs=7):
    return "cone(%.3f, %.3f, %.3f, segs=%d, z0=0) | move(%.3f, %.3f, %.3f)" % (
        r0, r1, h, segs, x, y, z)


def place(kind, name, x, y, z, sx, sy, sz, mat, prop=False, **extra):
    d = dict(kind=kind, name=name, x=x, y=y, z=z, sx=sx, sy=sy, sz=sz, mat=mat, prop=prop)
    d.update(extra)
    PLACED.append(d)


# (wall, storeys, ground use, awning, balconies)
STYLES = [
    ("stucco_lit",   5, "shop", True,  True),
    ("stucco_warm",  4, "shop", False, False),
    ("stucco_green", 5, "shop", True,  False),
    ("brick",        5, "plain", False, True),
    ("stucco_pink",  5, "shop", True,  True),
    ("clapboard",    4, "plain", False, False),
    ("brick",        4, "shop", False, True),
    ("stucco_lit",   5, "plain", False, False),
    ("stucco_green", 4, "shop", True,  True),
    ("stucco_warm",  5, "shop", False, False),
]
GROUND_H, STOREY_H = 4.0, 3.2


def block_height(storeys):
    return GROUND_H + (storeys - 1) * STOREY_H + 0.45


def face(B, ox, oy, ux, uy, nx, ny, length, style, tag, door=False):
    """One facade: a wall, cornice, plinth, window grid, balconies and a ground floor.

    `ux, uy` is the unit tangent along the face; `nx, ny` is the outward normal (the street
    side).  Boxes are laid in the face's own frame (x along the face, y into the wall) and
    rotated into place, so the crossing's east-west faces use the same code.
    """
    ang = math.degrees(math.atan2(uy, ux))
    wall, storeys, use, awn, bal = style
    H = block_height(storeys)

    def at(t, off, z):
        return (ox + ux * t + nx * off, oy + uy * t + ny * off, z)

    def b(mat, sx, sy, sz, t, off, z):
        x, y, zz = at(t, off, z)
        B[mat].append(box(sx, sy, sz, x, y, zz, rot=(0, 0, ang)))

    def card(mat, sx, sy, sz, t, off, z):
        x, y, zz = at(t, off, z)
        CARDS.append((mat, box(sx, sy, sz, x, y, zz, rot=(0, 0, ang))))

    # ---- mass + cornice + parapet + plinth
    b(wall, length, 5.0, H - 0.35, length / 2, -2.5, (H - 0.35) / 2)
    b("pavement", length + 0.18, 5.22, 0.32, length / 2, -2.5, H - 0.16)
    b("pavement", length + 0.28, 5.34, 0.18, length / 2, -2.5, H + 0.02)
    b("pavement", length, 0.22, 0.55, length / 2, -0.11, 0.275)
    place("block", tag, ox + ux * length / 2 - nx * 2.5, oy + uy * length / 2 - ny * 2.5,
          H / 2, 5.0, length, H, wall, storeys=storeys,
          face=[round(ox, 2), round(oy, 2)], angle=round(ang, 2))

    # ---- the upper storeys: a repeated window grid
    bays = max(2, int(round((length - 1.2) / 2.45)))
    bay_w = (length - 1.2) / bays
    for k in range(1, storeys):
        zc = GROUND_H + (k - 1) * STOREY_H + 1.80
        b("pavement", length + 0.06, 0.24, 0.16, length / 2, -0.12, GROUND_H + (k - 1) * STOREY_H)
        for i in range(bays):
            t = 0.6 + bay_w * (i + 0.5)
            b("pavement", 1.40, 0.20, 2.02, t, -0.02, zc)
            card("window_upper", 1.14, 0.06, 1.80, t, 0.08, zc)
            b("pavement", 1.56, 0.30, 0.10, t, 0.06, zc - 1.02)
            b("pavement", 1.44, 0.22, 0.09, t, 0.04, zc + 1.02)
        if bal and k == 2:
            for i in range(0, bays, 2):
                t = 0.6 + bay_w * (i + 0.5)
                b("pavement", 1.95, 0.85, 0.10, t, 0.42, zc - 1.10)
                b("metal", 1.95, 0.05, 0.045, t, 0.82, zc - 0.11)
                b("metal", 1.95, 0.05, 0.035, t, 0.82, zc - 0.56)
                for q in range(6):
                    b("metal", 0.035, 0.035, 0.98, t - 0.85 + q * 0.34, 0.82, zc - 0.60)

    # ---- the ground floor
    seg = length / max(1, int(round(length / 10.0)))
    for j in range(int(round(length / seg))):
        a = j * seg
        if use == "shop":
            n = max(3, int(round(seg / 1.05)))
            for i in range(n + 1):
                b("stucco_warm", 0.16, 0.24, 3.30, a + 0.08 + (seg - 0.16) * i / n, 0.10, 1.65)
            w = max(1.4, min(3.4, seg - 2.0))
            card("window_shop", w, 0.06, 2.50, a + seg * 0.62, 0.02, 1.48)
            door_t = a + seg * 0.20 if not (door and j == 0) else a + seg * 0.20
            card("door", 1.05, 0.07, 2.25, door_t, 0.02, 1.13)
            card("signband", seg - 0.4, 0.10, 0.62, a + seg / 2, 0.06, 3.55)
            b("metal", seg - 0.4, 0.14, 0.10, a + seg / 2, 0.10, 3.20)
            if awn:
                b("awning", w + 1.0, 1.55, 0.06, a + seg * 0.62, 0.80, 3.72,
                  )
                for by in (-(w + 1.0) / 2 + 0.25, (w + 1.0) / 2 - 0.25):
                    b("metal", 0.06, 0.60, 0.06, a + seg * 0.62 + by, 0.60, 3.30)
        else:
            n = max(2, int(round(seg / 1.05)))
            for i in range(n + 1):
                b("stucco_warm", 0.13, 0.16, 3.10, a + 0.08 + (seg - 0.16) * i / n, 0.07, 1.55)
            card("door", 1.05, 0.07, 2.30, a + 0.95, 0.02, 1.15)
            b("pavement", 1.6, 0.42, 0.18, a + 0.95, 0.21, 0.09)
            card("window_shop", max(1.2, seg - 2.6), 0.06, 2.20, a + seg * 0.68, 0.02, 1.45)
            card("signband", seg - 0.4, 0.10, 0.55, a + seg / 2, 0.06, 3.55)
    # a lamp over the frontage, a drainpipe at each end
    b("metal", 2.2, 0.30, 0.14, length / 2, 0.18, 3.10)
    for t in (0.12, length - 0.12):
        b("metal", 0.115, 0.115, H - 0.7, t, 0.09, 0.16 + (H - 0.7) / 2)


def chamfer_face(B, A, Bp, style, tag, nrm):
    """A 45 deg corner face from A to Bp; `nrm` is its outward normal."""
    ux = (Bp[0] - A[0])
    uy = (Bp[1] - A[1])
    L = math.hypot(ux, uy)
    ux, uy = ux / L, uy / L
    face(B, A[0], A[1], ux, uy, nrm[0], nrm[1], L, style, tag)
    CHAMFERS.append(dict(name=tag, a=list(A), b=list(Bp), width=round(L, 3),
                         normal=[round(nrm[0], 3), round(nrm[1], 3)], angle_to_street_deg=45.0))


def palm(B, x, y, height, lean, seed):
    B["bark"].append(cone(0.16, 0.09, height, x, y, 0.16))
    B["bark"].append(cyl(0.16, 0.38, x, y, 0.16 + height - 0.12, segs=8))
    tx, ty, tz = x + lean, y + lean * 0.35, 0.16 + height
    for i in range(28):
        az = i * (360.0 / 28.0) + (seed % 5) * 4.0 + (i % 3) * 4.0
        step = (i * 7 + seed) % 5
        tilt = 52.0 - step * 21.0
        ln = 1.72 + 0.14 * ((i * 13 + seed) % 4)
        rise = 0.16 if tilt > 10 else (-0.05 - 0.02 * step)
        CARDS.append(("palm_frond",
                      "box(%.3f, %.3f, 0.012) | move(%.3f, 0, 0) | rot(0, %g, %g) "
                      "| move(%.3f, %.3f, %.3f)"
                      % (ln, ln * 0.55, ln / 2 + 0.02, -tilt, az, tx, ty, tz + rise)))
    for i in range(9):
        az = i * (360.0 / 9.0) + (seed * 3) % 40
        CARDS.append(("palm_frond",
                      "box(1.18, 0.65, 0.012) | move(0.59, 0, 0) | rot(0, -70, %g) "
                      "| move(%.3f, %.3f, %.3f)" % (az, tx, ty, tz + 0.10)))
    place("palm", "palm%d" % seed, tx, ty, tz / 2, 0.32, 0.32, tz, "bark", prop=True,
          axis=[x, y], crown=tz)


def parked_car(B, x, y, tag, face=1):
    s = 1 if face > 0 else -1

    def c(sx, sy, sz, dx, dy, z, mat):
        B[mat].append(box(sx, sy, sz, x + dx, y + s * dy, z))
    c(1.72, 4.30, 0.66, 0, 0, 0.69, "car_paint")
    c(1.52, 2.35, 0.52, 0, 0.05, 1.28, "signband")
    c(1.46, 2.25, 0.09, 0, 0.05, 1.57, "car_paint")
    c(1.70, 0.14, 0.16, 0, 2.18, 0.50, "metal")
    c(1.70, 0.14, 0.16, 0, -2.18, 0.50, "metal")
    for wx in (-0.86, 0.86):
        for wy in (-1.42, 1.42):
            B["metal"].append(cyl(0.32, 0.20, x + wx, y + s * wy, 0.2994, segs=10, axis="x"))
    place("vehicle", tag, x, y, 0.8, 1.72, 4.30, 1.6, "car_paint", prop=True)
    VEHICLES.append(dict(name=tag, x=x, y=y, sx=1.72, sy=4.30, lane=False, parked=True))


def ground(B):
    # the main street north of the crossing, and the open plaza south of it (top-downview:
    # the two blocks stand north of the crossing; everything south is carriageway)
    B["asphalt"].append(box(ROAD_HW * 2, Y1 - NORTH_FACE, 0.40, 0,
                            (NORTH_FACE + Y1) / 2, -0.20))
    B["asphalt"].append(box(90.0, NORTH_FACE - 46.0, 0.40, 0,
                            (46.0 + NORTH_FACE) / 2, -0.20))
    B["asphalt"].append(box(ROAD_HW * 2, 46.0 - Y0, 0.40, 0, (Y0 + 46.0) / 2, -0.20))
    B["asphalt"].append(box(90.0, 54.0 - 30.0, 0.40, 0, (30.0 + 54.0) / 2, -0.20))
    # main-street pavements north of the crossing
    for s in (-1, 1):
        B["pavement"].append(box(WALK_W, Y1 - CROSS_Y1, 0.36,
                                 s * (ROAD_HW + KERB_W + WALK_W / 2),
                                 (CROSS_Y1 + Y1) / 2, -0.02))
        B["kerb"].append(box(KERB_W, Y1 - CROSS_Y1, 0.27,
                             s * (ROAD_HW + KERB_W / 2), (CROSS_Y1 + Y1) / 2, 0.035))
    # the crossing's north pavements, in front of the blocks either side of the main street
    for s in (-1, 1):
        B["pavement"].append(box(36.0, NORTH_FACE - CROSS_Y1, 0.36,
                                 s * (8.55 + 18.0), (CROSS_Y1 + NORTH_FACE) / 2, -0.02))
        B["kerb"].append(box(36.0, KERB_W, 0.27, s * (8.55 + 18.0),
                             CROSS_Y1 + KERB_W / 2, 0.035))
    # kerb returns at the two corners, turned to follow the chamfer
    for sx in (-1, 1):
        B["kerb"].append(box(1.55, 0.75, 0.27, sx * 5.95, CROSS_Y1 + 0.55, 0.033,
                             rot=(0, 0, sx * 45)))
    # markings: centre dashes up the main street, a stop line, a crosswalk south of the crossing
    y = CROSS_Y1 + 3.0
    while y < Y1 - 3.0:
        B["roadline"].append(box(0.15, 2.4, 0.012, 0, y, 0.006))
        y += 6.6
    B["roadline"].append(box(0.34, 4.3, 0.012, 2.4, CROSS_Y1 + 1.3, 0.006))
    for k in range(7):
        B["roadline"].append(box(1.1, 0.42, 0.012, -3.3 + k * 1.1, CROSS_Y1 - 1.8, 0.006))
    # a few markings in the plaza so the foreground is not a dead field
    for k in range(3):
        B["roadline"].append(box(0.15, 2.4, 0.012, 0, 40.0 + k * 6.6, 0.006))
    for (gx, gy) in ((-5.05, 80.0), (5.05, 86.0), (-5.05, 70.0), (5.05, 120.0)):
        B["metal"].append(box(0.44, 0.62, 0.03, gx, gy, 0.176))
        place("prop", "drain", gx, gy, 0.185, 0.44, 0.62, 0.03, "metal", prop=True)


def build():
    B = {k: [] for k in (
        "asphalt", "kerb", "pavement", "roadline", "dirt",
        "stucco_lit", "stucco_warm", "stucco_pink", "stucco_green", "brick",
        "clapboard", "corrugated", "window_upper", "window_shop", "door",
        "signband", "awning", "metal", "bark", "palm_frond", "shrub", "grass",
        "car_paint")}
    ground(B)

    # ---- the four blocks, each face a run of shopfronts.  Only ~70 m of each run is built:
    # beyond that the street is a haze and the geometry is wasted.
    runs = [
        # (origin, tangent, outward normal, length, style, tag)
        ((-7.00, -44.0), (0, 1), (1, 0), 74.0, 8, "SW_main"),
        ((-41.0, 30.0), (1, 0), (0, 1), 32.0, 9, "SW_north"),
        ((7.00, -44.0), (0, 1), (-1, 0), 74.0, 1, "SE_main"),
        ((9.0, 30.0), (1, 0), (0, 1), 32.0, 4, "SE_north"),
        ((-7.00, 70.0), (0, 1), (1, 0), 104.0, 0, "NW_main"),
        ((-9.00, 68.0), (-1, 0), (0, -1), 34.0, 3, "NW_south"),
        ((7.00, 70.0), (0, 1), (-1, 0), 104.0, 2, "NE_main"),
        ((43.0, 68.0), (-1, 0), (0, -1), 34.0, 5, "NE_south"),
    ]
    for (o, t, n, ln, si, tag) in runs:
        face(B, o[0], o[1], t[0], t[1], n[0], n[1], ln, STYLES[si], tag)

    # ---- the four chamfers.  Each tangent runs so that the normal points at the crossing.
    # a terrace across the far end of the main street: the sky is a slot, not a bay
    face(B, -16.0, 172.0, 1, 0, 0, -1, 32.0, STYLES[5], "END_north")
    face(B, -16.0, -44.0, 1, 0, 0, 1, 32.0, STYLES[3], "END_south")
    chamfer_face(B, (-7.00, 70.0), (-9.00, 68.0), STYLES[6], "NW_ch", (0.7071, -0.7071))
    chamfer_face(B, (9.00, 68.0), (7.00, 70.0), STYLES[2], "NE_ch", (-0.7071, -0.7071))

    # the hero's shopfront on the west chamfer: a recessed door, a window, a sign band
    ux, uy = -0.7071, -0.7071
    nx, ny = -uy, ux
    ang = 225.0

    def at(t, off):
        return (-7.00 + ux * t + nx * off, 70.00 + uy * t + ny * off)

    for (t, w, h, z, mat, kind) in ((0.55, 1.35, 2.50, 1.50, "window_shop", "card"),
                                    (1.95, 1.05, 2.30, 1.15, "door", "card"),
                                    (1.25, 2.45, 0.55, 3.45, "signband", "card")):
        x, y = at(t, 0.06)
        e = box(w, 0.08, h, x, y, z, rot=(0, 0, ang))
        if kind == "card":
            CARDS.append((mat, e))
    x, y = at(2.62, 0.10)                    # a projecting blade sign
    CARDS.append(("signband", box(0.55, 0.08, 0.42, x, y, 2.55, rot=(0, 0, 135))))

    # ---- palms, on the pavements, clear of the hero's bay and the walk
    for (px, py, ph, ln, sd) in (
            (-5.45, 88.0, 6.3, 0.10, 3), (-5.55, 55.0, 5.7, -0.12, 5),
            (5.40, 84.0, 6.6, -0.10, 7), (-5.40, 118.0, 6.8, 0.10, 11),
            (5.42, 122.0, 6.1, 0.06, 13), (5.40, 46.0, 5.9, -0.06, 17),
            (-5.45, 44.0, 6.0, 0.08, 19), (5.41, 100.0, 6.4, 0.05, 23),
            (-5.40, 140.0, 6.3, -0.06, 29), (5.38, 150.0, 6.0, 0.07, 31),
            (-5.44, 106.0, 6.5, 0.06, 37), (5.40, 158.0, 6.2, -0.07, 41),
            (-5.42, 30.0, 5.8, 0.05, 43), (-5.40, 20.0, 5.6, 0.04, 47),
            (5.38, 40.0, 5.9, -0.05, 49)):
        palm(B, px, py, ph, ln, sd)

    # ---- furniture: lamps on the east walk, bins, bollards, a bench, a sign pole
    for py in (76.0, 96.0, 118.0, 142.0, 166.0):
        B["metal"].append(cyl(0.07, 4.62, 5.65, py, 0.11, segs=6))
        B["metal"].append(box(1.10, 0.08, 0.08, 5.09, py, 4.70))
        B["metal"].append(box(0.50, 0.24, 0.13, 4.65, py, 4.62))
        place("prop", "lamp", 5.65, py, 2.47, 0.2, 0.2, 4.62, "metal", prop=True)
    for (bx, by) in ((-5.45, 82.0), (5.35, 66.0), (-5.40, 112.0), (5.38, 136.0)):
        B["metal"].append(cyl(0.27, 0.78, bx, by, 0.11, segs=8))
        B["metal"].append(cyl(0.30, 0.06, bx, by, 0.89, segs=8))
        place("prop", "bin", bx, by, 0.66, 0.6, 0.6, 1.0, "metal", prop=True)
    for (bx, by) in ((-4.95, 67.0), (4.95, 67.0), (-4.95, 52.9), (4.95, 52.9),
                     (-4.95, 92.0), (4.95, 92.0)):
        B["bark"].append(cyl(0.09, 0.95, bx, by, 0.16, segs=8))
        B["bark"].append(cyl(0.10, 0.06, bx, by, 1.10, segs=8))
        place("prop", "bollard", bx, by, 0.635, 0.2, 0.2, 0.95, "metal", prop=True)
    B["pavement"].append(box(0.45, 1.7, 0.10, 5.55, 108.0, 0.60))
    B["metal"].append(box(0.08, 1.5, 0.36, 5.55, 108.0, 0.42))
    place("prop", "bench", 5.55, 108.0, 0.41, 0.5, 1.7, 0.5, "pavement", prop=True)
    # crates outside the hero shop
    for (cx, cy, cz) in ((-6.60, 71.0, 0.37), (-6.60, 71.6, 0.37), (-6.60, 71.3, 0.80)):
        B["pavement"].append(box(0.55, 0.50, 0.42, cx, cy, cz))
        place("prop", "crate", cx, cy, cz, 0.55, 0.50, 0.42, "pavement", prop=True)
    for k in range(8):
        yy = 66 + k * 15.0
        s = 0.55 + 0.10 * (k % 3)
        CARDS.append(("shrub", "box(%.3f, 0.01, %.3f) | rot(0, %g, 0) | move(%.3f, %.3f, %.3f)"
                      % (s, s, (k * 37) % 180, 6.55 + 0.10 * ((k * 7) % 3), yy, s * 0.44)))
    return B


def add_vehicles(B):
    parked_car(B, 3.34, 58.0, "set_car_east", +1)
    parked_car(B, 3.34, 128.0, "set_car_east2", +1)
    VEHICLES.append(dict(name="hero_parked", x=HERO_PARK[0], y=HERO_PARK[1],
                         sx=1.72, sy=CAR_L, lane=False, parked=True,
                         door=[HERO_DOOR[0], HERO_DOOR[1]]))


HEADER = """# set.forma - GENERATED by kit/street.py.  Do not hand-edit: change the component library
# and re-run, so the street stays consistent with scene/scene.json and its lint.
# Forma-Pipe, Z up, metres: x lateral (+x = right-hand side), y down-street, z up.
# One part per MATERIAL, and the material's name IS its texture name (kit/textures.py).
# kit/uvbake.py gives every triangle world-scale UVs; src/textures.tsx binds the image and
# scales it by the metres in tex/manifest.json.
"""


def balanced(exprs):
    level = list(exprs)
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level) - 1, 2):
            nxt.append("add(%s, %s)" % (level[i], level[i + 1]))
        if len(level) % 2:
            nxt.append(level[-1])
        level = nxt
    return level[0]


def to_forma(B, with_cards=True):
    s = HEADER
    for mat in sorted(B):
        exprs = B[mat]
        for c in range(0, len(exprs), 8):
            chunk = exprs[c:c + 8]
            name = mat if len(exprs) <= 8 else "%s__%d" % (mat, c // 8)
            s += '\n%s = %s\n  | mat("%s", color=(1, 1, 1), roughness=1)\n' % (
                name, balanced(chunk), mat)
    if with_cards:
        for i, (mat, expr) in enumerate(CARDS):
            if mat in FOLIAGE:
                continue
            s += '\n%s__%03d = %s\n  | mat("%s", color=(1, 1, 1), roughness=1)\n' % (mat, i, expr, mat)
    return s


def cards_forma(foliage_only=True):
    s = HEADER.replace("set.forma", "cards.forma")
    for i, (mat, expr) in enumerate(CARDS):
        if foliage_only and mat not in FOLIAGE:
            continue
        s += '\n%s__%03d = %s\n  | mat("%s", color=(1, 1, 1), roughness=1)\n' % (mat, i, expr, mat)
    return s


def ground_top(x, y):
    ax = abs(x)
    if CROSS_Y0 - 0.001 <= y <= CROSS_Y1 + 0.001:
        return 0.0
    if ax <= ROAD_HW:
        return 0.0
    if ax <= ROAD_HW + KERB_W:
        return 0.17
    return 0.16


def lint(B):
    lines = []
    floating = []
    in_lane = []
    for p in PLACED:
        if p["kind"] in ("palm",):
            continue
        base = p["z"] - p["sz"] / 2.0
        g = ground_top(p["x"], p["y"])
        for q in PLACED:
            if q is p or not q.get("prop"):
                continue
            qtop = q["z"] + q["sz"] / 2.0
            if (abs(qtop - base) < 0.05 and abs(q["x"] - p["x"]) < (q["sx"] + p["sx"]) / 2
                    and abs(q["y"] - p["y"]) < (q["sy"] + p["sy"]) / 2):
                g = base
                break
        if p.get("prop") and abs(base - g) > 0.03:
            floating.append("%s base %.3f vs ground %.2f" % (p["name"], base, g))
        if (p.get("prop") and p["kind"] != "vehicle" and abs(p["x"]) < ROAD_HW - 0.05
                and not (CROSS_Y0 <= p["y"] <= CROSS_Y1)):
            in_lane.append("%s x %.2f" % (p["name"], p["x"]))
    zf = []
    for a in range(len(PLACED)):
        for b in range(a + 1, len(PLACED)):
            A, Bp = PLACED[a], PLACED[b]
            if A["mat"] != Bp["mat"] or "ch" in A["name"] or "ch" in Bp["name"]:
                continue
            ov = [abs(A["x"] - Bp["x"]) < (A["sx"] + Bp["sx"]) / 2 - 1e-3,
                  abs(A["y"] - Bp["y"]) < (A["sy"] + Bp["sy"]) / 2 - 1e-3,
                  abs(A["z"] - Bp["z"]) < (A["sz"] + Bp["sz"]) / 2 - 1e-3]
            if all(ov):
                zf.append("%s / %s" % (A["name"], Bp["name"]))
    props = {}
    for p in PLACED:
        if p.get("prop"):
            props[p["name"].rstrip("0123456789_")] = props.get(p["name"].rstrip("0123456789_"), 0) + 1
    lines.append("geometry: %d solids, %d materials" % (
        sum(len(v) for v in B.values()), len([k for k in B if B[k]])))
    lines.append("distinct prop kinds in the set: %d %s" % (len(props), sorted(props)))
    blocks = [p for p in PLACED if p["kind"] == "block"]
    lines.append("placed blocks: %d (min height %.2f m, max %.2f m)" % (
        len(blocks), min(b["sz"] for b in blocks), max(b["sz"] for b in blocks)))
    lines.append("floating parts: %d %s" % (len(floating), floating[:6]))
    lines.append("props in the traffic lane: %d %s" % (len(in_lane), in_lane[:6]))
    lines.append("same-material overlaps (z-fight risk): %d %s" % (len(zf), zf[:6]))
    lines.append("triangles (boxes only, before cards): %d" % (12 * sum(len(v) for v in B.values())))
    return "\n".join(lines), len(floating), len(zf) + len(in_lane)


def main():
    B = build()
    add_vehicles(B)
    os.makedirs(os.path.join(ROOT, "scene"), exist_ok=True)
    with open(os.path.join(ROOT, "set.forma"), "w") as f:
        f.write(to_forma(B, with_cards=True))
    with open(os.path.join(ROOT, "cards.forma"), "w") as f:
        f.write(cards_forma())
    with open(os.path.join(ROOT, "scene", "scene.json"), "w") as f:
        json.dump({"street": {"road_half_width": ROAD_HW, "y": [Y0, Y1],
                              "facade_x": [FACADE_L, FACADE_R]},
                   "cross": {"y0": CROSS_Y0, "y1": CROSS_Y1,
                             "north_face": NORTH_FACE, "south_face": SOUTH_FACE},
                   "hero": {"door": list(HERO_DOOR), "park": list(HERO_PARK)},
                   "chamfers": CHAMFERS,
                   "vehicles": VEHICLES,
                   "placed": PLACED,
                   "solids": {k: len(v) for k, v in B.items() if v}}, f, indent=1)
    txt, nbad, nzf = lint(B)
    with open(os.path.join(ROOT, "scene", "lint.txt"), "w") as f:
        f.write(txt + "\n")
    print(txt)
    return 0 if nbad == 0 and nzf == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
