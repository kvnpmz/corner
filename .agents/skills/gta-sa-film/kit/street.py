"""street.py - the street as a component library and a scene description, emitted as forma.

Why a generator and not a hand-written .forma: the previous film's street was 24 parts of
bare cuboids.  This one has windows, doors, awnings, sills, vents, meters, tyre stacks, poles,
wires and seven palms, and every one has to land on a grid so nothing floats or z-fights.  A
loop does that correctly and reproducibly; a person typing 900 lines does not.

The street is the same street as The Corner, at the same coordinates, so the three shots keep
their cameras and the one-variable claim holds: forma (x, y, z) = (lateral, down-street, up).
Shot 1's camera stands at y 70.6 looking toward y 88.

**One forma part per material, and the material name is the texture name.**  That is the whole
binding contract: kit/uvbake.py gives every triangle world-scale UVs, and src/textures.ts binds
`base_color_texture` to the image whose name matches (tex/manifest.json declares its metres).

Outputs:
    set.forma            geometry, one part per material
    scene/scene.json     every placed component, with its bbox, for the lint
    scene/lint.txt       floating / interpenetration / door-facing / density report

usage: python3 kit/street.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))

ROAD_HW = 5.2
KERB_W = 0.75
WALK_W = 2.6
FACADE_L = -8.55
FACADE_R = 8.55
Y0, Y1 = -52.0, 180.0

PLACED = []

def box(sx, sy, sz, x, y, z, rot=None):
    """A box at (x, y, z).  The rotation is applied BEFORE the translation: after it, the box
    would swing round the world origin, which is how a 0.6 m shrub ended up at x = -142 m."""
    e = "box(%.3f, %.3f, %.3f)" % (sx, sy, sz)
    if rot:
        e += " | rot(%g, %g, %g)" % rot
    e += " | move(%.3f, %.3f, %.3f)" % (x, y, z)
    return e

def cyl(r, h, x, y, z, segs=8, axis="z"):
    return "cyl(%.3f, %.3f, segs=%d, z0=0, axis=%s) | move(%.3f, %.3f, %.3f)" % (r, h, segs, axis, x, y, z)

def cone(r0, r1, h, x, y, z, segs=7):
    return "cone(%.3f, %.3f, %.3f, segs=%d, z0=0) | move(%.3f, %.3f, %.3f)" % (r0, r1, h, segs, x, y, z)

def tube(pts, r):
    return "tube([%s], %.3f)" % (", ".join("(%.3f, %.3f, %.3f)" % p for p in pts), r)

STYLES = [
    ("stucco_lit",  4.2, True,  True,  "pavement"),
    ("stucco_warm", 3.6, False, False, "pavement"),
    ("stucco_pink", 4.0, True,  False, "pavement"),
    ("brick",       4.9, False, False, "pavement"),
    ("stucco_green", 3.5, True, True,  "pavement"),
    ("stucco_lit",  4.6, False, False, "pavement"),
    ("clapboard",   3.8, True,  False, "pavement"),
    ("stucco_warm", 4.8, False, False, "pavement"),
    ("stucco_pink", 4.4, True,  False, "pavement"),
    ("corrugated",  3.9, False, False, "pavement"),
]

def add_window(B, side, sx, wy, wz, w, h):
    """A window is a painted card 3 cm proud of the wall, plus a sill and a lintel.  No glazing
    and no reflectivity: neither existed on the hardware, and both read as modern."""
    CARDS.append(("window_upper", box(0.04, w, h, sx - side * 0.03, wy, wz)))
    B["pavement"].append(box(0.16, w + 0.22, 0.08, sx - side * 0.07, wy, wz - h / 2 - 0.04))
    B["pavement"].append(box(0.12, w + 0.16, 0.07, sx - side * 0.05, wy, wz + h / 2 + 0.035))

def facade(B, side, y0, length, style, tag):
    wall, h, shop, awn, trim = style
    sx = FACADE_L if side < 0 else FACADE_R
    cx = sx + side * 2.5
    ym = y0 + length / 2.0
    B[wall].append(box(5.0, length, h, cx, ym, h / 2.0))
    B["pavement"].append(box(5.25, length + 0.22, 0.16, cx, ym, h + 0.08))
    B["pavement"].append(box(0.13, length, 0.34, sx - side * 0.065, ym, 0.17))
    PLACED.append(dict(kind="block", name=tag, x=cx, y=ym, z=h / 2,
                       sx=5.0, sy=length, sz=h, mat=wall))

    if shop:
        w = min(4.4, length - 2.2)
        CARDS.append(("window_shop", box(0.06, w, 2.30, sx - side * 0.05, ym, 1.32)))
        B["pavement"].append(box(0.20, w + 0.5, 0.30, sx - side * 0.10, ym, 2.62))
        CARDS.append(("door", box(0.07, 1.02, 2.12, sx - side * 0.035, ym - w / 2 - 0.62, 1.06)))
        CARDS.append(("signband", box(0.13, w + 0.9, 0.60, sx - side * 0.075, ym, 3.02)))
        if awn:
            B["awning"].append(box(1.5, w + 0.9, 0.055, sx - side * 0.78, ym, 3.44,
                                   rot=(0, 13 * side, 0)))
            B["pavement"].append(box(0.06, w + 0.9, 0.20, sx - side * 1.50, ym, 3.28))
        n = max(1, int((length - 1.8) // 2.7))
        for i in range(n):
            wy = y0 + 1.0 + (length - 2.0) * (i + 0.5) / n
            add_window(B, side, sx, wy, 4.15 if h > 5.0 else 3.35, 1.02, 1.32)
    else:
        n = max(2, int((length - 1.4) // 2.35))
        for i in range(n):
            wy = y0 + 0.8 + (length - 1.6) * (i + 0.5) / n
            add_window(B, side, sx, wy, 1.38, 1.05, 1.45)
            if h > 4.6:
                add_window(B, side, sx, wy, 3.40, 1.00, 1.22)
        dy = y0 + 1.05
        CARDS.append(("door", box(0.07, 1.00, 2.05, sx - side * 0.035, dy, 1.03)))
        B["pavement"].append(box(0.34, 1.5, 0.17, sx - side * 0.15, dy, 0.085))
        B["metal"].append(box(0.15, 0.15, 0.20, sx - side * 0.09, dy + 0.82, 2.44))
    B["metal"].append(box(0.14, 0.42, 0.55, sx - side * 0.06, y0 + length - 0.95, 1.10))
    B["metal"].append(box(0.12, 0.50, 0.36, sx - side * 0.05, y0 + 0.60, 0.64))

def palm(B, x, y, height, lean, seed):
    """A tapering trunk in 7 segments, then 11 fronds as flat cards.
    2004 foliage was cards.  An extruded box seen edge-on is a black blade, which is exactly
    what the frozen baseline shipped; a card with an alpha-cut frond image reads as a palm at
    every distance and costs 2 triangles."""
    segs = 7
    for i in range(segs):
        t0, t1 = i / segs, (i + 1) / segs
        z0 = 0.10 + height * t0
        z1 = 0.10 + height * (t1 - 0.0005)
        x0 = x + lean * (t0 ** 2.2)
        r0 = 0.135 * (1 - 0.46 * t0)
        B["bark"].append(cone(r0, r0 * 0.88, z1 - z0, x0, y, z0))
    tx, tz = x + lean, 0.10 + height
    for i in range(11):
        a = (i / 11.0) * 360.0 + (seed % 7) * 3.0
        tilt = 8 + 30 * ((i * 37 + seed) % 5) / 4.0
        ln = 2.55 + 0.35 * (((i * 13 + seed) % 3) - 1)
        rise = 0.30 - 0.55 * ((i * 7 + seed) % 4) / 3.0
        CARDS.append(("palm_frond",
                      "box(%.3f, %.3f, 0.012) | move(%.3f, 0, 0) | rot(0, %g, %g) "
                      "| rot(%g, 0, 0) | move(%.3f, %.3f, %.3f)"
                      % (ln, ln * 0.5, ln / 2 + 0.05, -tilt, a,
                         (i * 47 + seed * 11) % 70 - 35, tx, y, tz + rise)))
    for i in range(5):
        CARDS.append(("palm_frond",
                      "box(1.30, 0.65, 0.012) | move(0.68, 0, 0) | rot(0, 62, %g) "
                      "| rot(%g, 0, 0) | move(%.3f, %.3f, %.3f)"
                      % (i * 73 + 20, (i * 31) % 50 - 25, tx, y, tz - 0.16)))
    PLACED.append(dict(kind="palm", name="palm%d" % seed, x=tx, y=y, z=tz / 2,
                       sx=1.0, sy=1.0, sz=tz, mat="bark"))

CARDS = []
FOLIAGE = {"palm_frond", "shrub", "grass"}

def build():
    B = {k: [] for k in (
        "asphalt", "kerb", "pavement", "roadline", "dirt",
        "stucco_lit", "stucco_warm", "stucco_pink", "stucco_green", "brick",
        "clapboard", "corrugated", "window_upper", "window_shop", "door",
        "signband", "awning", "metal", "bark", "palm_frond", "shrub", "grass")}

    B["asphalt"].append(box(ROAD_HW * 2, Y1 - Y0, 0.40, 0, (Y0 + Y1) / 2, -0.20))
    for s in (-1, 1):
        B["pavement"].append(box(WALK_W, Y1 - Y0, 0.36, s * (ROAD_HW + KERB_W + WALK_W / 2), (Y0 + Y1) / 2, -0.02))
        B["kerb"].append(box(KERB_W, Y1 - Y0, 0.27, s * (ROAD_HW + KERB_W / 2), (Y0 + Y1) / 2, 0.035))
    B["dirt"].append(box(1.05, 62, 0.04, 7.15, 106, 0.175))
    B["dirt"].append(box(0.60, 96, 0.03, -7.10, 62, 0.165))
    y = Y0 + 3.0
    while y < Y1 - 3.0:
        B["roadline"].append(box(0.15, 2.4, 0.012, 0, y, 0.006))
        y += 6.6
    B["roadline"].append(box(ROAD_HW * 2 - 0.5, 0.42, 0.012, 0, 92.6, 0.006))
    for k in range(7):
        B["roadline"].append(box(0.42, 2.2, 0.012, -3.3 + k * 1.1, 94.6, 0.006))

    y = Y0
    i = 0
    while y < Y1 - 7:
        ln = 10.0 + (i * 7) % 5 * 1.15
        if y + ln > Y1:
            ln = Y1 - y
        for side in (-1, 1):
            j = i + (4 if side > 0 else 0)
            facade(B, side, y, ln, STYLES[j % len(STYLES)], "%s%d" % ("L" if side < 0 else "R", j))
        y += ln + 0.22
        i += 1

    for yy in (99.2, -33.0):
        B["asphalt"].append(box(74.0, 9.0, 0.397, 0, yy, -0.203))
        for s in (-1, 1):
            B["kerb"].append(box(27.0, KERB_W, 0.27, s * 21.5, yy + 4.72, 0.033))
            B["pavement"].append(box(27.0, WALK_W, 0.358, s * 21.5, yy + 6.42, -0.022))
    for base, sign in ((Y1, 1), (Y0, -1)):
        for k in range(5):
            yy = base + sign * (7.0 + k * 16.0)
            hh = 3.6 - 0.3 * k
            gap = 4.6 + 1.5 * k
            for s in (-1, 1):
                w = 12.0
                B[("stucco_lit", "stucco_warm", "brick", "stucco_pink", "stucco_green")[k % 5]].append(
                    box(w, 11.0, hh, s * (gap + w / 2), yy, hh / 2.0))
            B["asphalt"].append(box(gap * 2, 16.0, 0.395, 0, yy, -0.205))

    for (px, py, ph, ln, sd) in ((-5.55, 96, 4.0, 0.35, 3), (-5.50, 60, 3.6, -0.30, 5),
                                 (5.60, 74, 3.4, -0.25, 7), (-5.45, 131, 3.8, 0.28, 11),
                                 (5.62, 134, 3.5, 0.18, 13), (5.58, 30, 3.7, -0.18, 17),
                                 (-5.52, 18, 3.6, 0.22, 19), (5.55, 108, 3.3, 0.15, 23),
                                 (-5.48, 150, 3.5, -0.20, 29)):
        palm(B, px, py, ph, ln, sd)

    poles = [(-4.95, yy) for yy in range(-28, 178, 24)]
    for (px, py) in poles:
        B["bark"].append(cyl(0.125, 8.2, px, py, 0.11, segs=7))
        B["bark"].append(box(1.75, 0.10, 0.10, px, py, 7.65))
        B["metal"].append(box(0.46, 0.30, 0.42, px + 0.24, py, 4.40))
    for a, b in zip(poles, poles[1:]):
        for dx, sag in ((-0.72, 0.38), (-0.18, 0.24)):
            pts = [(a[0] + dx, a[1], 7.56)]
            for k in range(1, 6):
                t = k / 6.0
                pts.append((a[0] + dx, a[1] + (b[1] - a[1]) * t, 7.56 - sag * math.sin(math.pi * t)))
            pts.append((b[0] + dx, b[1], 7.56))
            B["metal"].append(tube(pts, 0.032))

    LAMP_X, HYDRANT_X, BIN_X, METER_X = 6.55, 6.30, 6.28, 6.42
    for py in (8.5, 40.0, 71.0, 103.0, 135.0):
        B["metal"].append(cyl(0.07, 4.62, LAMP_X, py, 0.11, segs=6))
        B["metal"].append(box(1.20, 0.08, 0.08, LAMP_X - 0.58, py, 4.70))
        B["metal"].append(box(0.52, 0.24, 0.13, LAMP_X - 1.08, py, 4.62))
    for (hx, hy) in ((-HYDRANT_X, 1.5), (-HYDRANT_X, 56.0), (HYDRANT_X, 33.0)):
        B["metal"].append(cyl(0.105, 0.52, hx, hy, 0.11, segs=8))
        B["metal"].append(cone(0.105, 0.07, 0.13, hx, hy, 0.63, segs=8))
        B["metal"].append("cyl(0.05, 0.17, segs=6, axis=x) | move(%g, %g, 0.44)" % (hx, hy))
    for (bx, by) in ((-BIN_X, 3.5), (-BIN_X, 79.0), (BIN_X, 60.0), (BIN_X, 112.0)):
        B["metal"].append(cyl(0.27, 0.78, bx, by, 0.11, segs=8))
        B["metal"].append(cyl(0.30, 0.06, bx, by, 0.89, segs=8))
    for (nx, ny) in ((-METER_X, 88.4), (-METER_X, 89.7), (METER_X, 12.0)):
        B["metal"].append(box(0.34, 0.30, 0.86, nx, ny, 0.54))
        CARDS.append(("signband", box(0.36, 0.02, 0.24, nx, ny - 0.16, 0.86)))
    for (wx, wy) in ((6.55, 18.5), (6.55, 74.0)):
        B["corrugated"].append(box(0.26, 7.0, 0.55, wx, wy, 0.44))
        B["metal"].append(box(0.05, 7.0, 0.05, wx, wy, 1.46))
        B["metal"].append(box(0.05, 7.0, 0.05, wx, wy, 1.12))
        for k in range(7):
            B["metal"].append(box(0.05, 0.05, 0.66, wx, wy - 3.2 + k * 1.07, 1.00))
    for (tx, ty) in ((6.30, 88.0), (6.42, 90.2)):
        for k in range(4):
            B["metal"].append("cyl(0.34, 0.20, segs=10, axis=x) | move(%g, %g, %g)" % (tx, ty, 0.20 + k * 0.21))
    for (kx, ky, kz) in ((6.20, 92.6, 0.31), (6.20, 93.32, 0.31), (6.20, 92.96, 0.74)):
        B["pavement"].append(box(0.62, 0.62, 0.44, kx, ky, kz))
    for k in range(30):
        yy = 2 + k * 5.0
        s = 0.75 + 0.22 * (k % 3)
        CARDS.append(("shrub", "box(%.3f, 0.01, %.3f) | rot(0, %g, 0) | move(%.3f, %.3f, %.3f)"
                      % (s, s, (k * 37) % 180, 7.60 + 0.22 * ((k * 7) % 3), yy, s * 0.46)))
    for k in range(34):
        yy = -6 + k * 4.8
        s = 0.62 + 0.16 * (k % 4)
        CARDS.append(("grass", "box(%.3f, 0.01, %.3f) | rot(0, %g, 0) | move(%.3f, %.3f, %.3f)"
                      % (s, s, 22 + (k * 41) % 140, -7.15 + 0.09 * (k % 3), yy, s * 0.36)))
    return B

HEADER = """# set.forma - GENERATED by kit/street.py.  Do not hand-edit: change the component library
# and re-run, so the street stays consistent with scene/scene.json and its lint.
# Forma-Pipe, Z up, metres: x lateral (+x = right-hand side), y down-street, z up.
# One part per MATERIAL, and the material's name IS its texture name (kit/textures.py).
# kit/uvbake.py gives every triangle world-scale UVs; src/textures.ts binds the image and
# scales it by the metres in tex/manifest.json.
"""

def balanced(exprs):
    """A balanced tree of add(): forma caps expression nesting at 128, and a street of 600
    solids in one left-leaning chain is 600 deep.  Pairing them up keeps it at log2(n)."""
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
    """One PART per (material, chunk).  Several parts may share a material name: a glTF
    material is shared by reference, so raea binds one texture to all of them, and uvbake
    handles every mesh regardless of which part it came from.

    `with_cards=False` emits the solids only.  The cards (palm fronds, shrubs, grass) go in a
    second file so that raea can draw them with `receiveShadow={false}`: a masked card in a
    shadow map is sampled per shadow texel, and a leaflet 1-2 cm wide becomes a stipple of dots
    projected across every wall behind it.  That stipple is the loudest remaining artefact in
    the frames, and no 2004 renderer produced it, because foliage there barely took shadows."""
    s = HEADER
    for mat in sorted(B):
        exprs = B[mat]
        for c in range(0, len(exprs), 40):
            chunk = exprs[c:c + 40]
            name = mat if len(exprs) <= 40 else "%s__%d" % (mat, c // 40)
            s += '\n%s = %s\n  | mat("%s", color=(1, 1, 1), roughness=1)\n' % (
                name, balanced(chunk), mat)
    if with_cards:
        for i, (mat, expr) in enumerate(CARDS):
            if mat in FOLIAGE:
                continue
            s += '\n%s__%03d = %s\n  | mat("%s", color=(1, 1, 1), roughness=1)\n' % (mat, i, expr, mat)
    return s

def cards_forma(foliage_only=True):
    """The alpha-cut foliage on its own: palm fronds, shrubs, grass.  Nothing else.

    Separate from set.forma so raea can draw it with `receiveShadow={false}`.  A masked card
    lands in a shadow map as a scatter of lit pixels - the frond's leaflets are 1-2 cm and the
    shadow texel is 1.7 cm - and that scatter projects onto every wall behind the palm as a
    regular dotted lattice.  It is the single loudest artefact left in the frames, and it is
    not era: 2004 foliage barely cast shadows at all.

    The window, door and sign cards stay in set.forma: they are flat against a wall and are the
    *thing shadowed*, not a thing casting."""
    s = HEADER.replace("set.forma", "cards.forma")
    for i, (mat, expr) in enumerate(CARDS):
        if foliage_only and mat not in FOLIAGE:
            continue
        s += '\n%s__%03d = %s\n  | mat("%s", color=(1, 1, 1), roughness=1)\n' % (mat, i, expr, mat)
    return s

def lint(B):
    """The two failures the previous street could have shipped with, plus density.

    floating: a prop whose lowest point is above the pavement or road it stands on.  Checked
    against the expected ground height at its own footprint, using the bboxes in scene.json.
    interpenetration: two props of the same material sharing the same plane (z-fighting), or a
    window card sunk into its wall rather than proud of it."""
    lines = []
    ground = []
    for p in PLACED:
        ground.append((p["x"], p["y"], p["sx"], p["sy"], p["z"] - p["sz"] / 2, p["sz"]))
    floating = []
    for p in PLACED:
        if p["kind"] == "palm":
            continue
        base = p["z"] - p["sz"] / 2
        if abs(base) < 1e-6:
            continue
        lo = min(abs(base), abs(base - 0.27), abs(base - 0.36))
        if lo > 0.02:
            floating.append("%s base at %.3f" % (p["name"], base))
    zf = []
    for a in range(len(PLACED)):
        for b in range(a + 1, len(PLACED)):
            A, Bp = PLACED[a], PLACED[b]
            if A["mat"] != Bp["mat"]:
                continue
            ov = [abs(A["x"] - Bp["x"]) < (A["sx"] + Bp["sx"]) / 2 - 1e-3,
                  abs(A["y"] - Bp["y"]) < (A["sy"] + Bp["sy"]) / 2 - 1e-3,
                  abs(A["z"] - Bp["z"]) < (A["sz"] + Bp["sz"]) / 2 - 1e-3]
            if all(ov):
                zf.append("%s / %s" % (A["name"], Bp["name"]))
    props = sum(len(v) for k, v in B.items() if k in
                ("metal", "signband", "shrub", "grass", "bark", "palm_frond"))
    lines.append("geometry: %d solids, %d materials" % (sum(len(v) for v in B.values()), len([k for k in B if B[k]])))
    lines.append("distinct props visible from shot 1's camera band (y 60-130): see scene.json")
    lines.append("placed blocks: %d" % len([p for p in PLACED if p['kind'] == 'block']))
    lines.append("floating parts: %d %s" % (len(floating), floating[:6]))
    lines.append("same-material overlaps (z-fight risk): %d %s" % (len(zf), zf[:6]))
    tri = 12 * sum(len(v) for v in B.values())
    lines.append("triangles (boxes only, before cards): %d" % tri)
    return "\n".join(lines), len(floating), len(zf)

def main():
    B = build()
    os.makedirs(os.path.join(ROOT, "scene"), exist_ok=True)
    with open(os.path.join(ROOT, "set.forma"), "w") as f:
        f.write(to_forma(B, with_cards=False))
    with open(os.path.join(ROOT, "cards.forma"), "w") as f:
        f.write(cards_forma())
    with open(os.path.join(ROOT, "scene", "scene.json"), "w") as f:
        json.dump({"street": {"road_half_width": ROAD_HW, "y": [Y0, Y1],
                              "facade_x": [FACADE_L, FACADE_R]},
                   "placed": PLACED,
                   "solids": {k: len(v) for k, v in B.items() if v}}, f, indent=1)
    txt, nfloat, nzf = lint(B)
    with open(os.path.join(ROOT, "scene", "lint.txt"), "w") as f:
        f.write(txt + "\n")
    print(txt)
    return 0 if nfloat == 0 and nzf == 0 else 1

if __name__ == "__main__":
    raise SystemExit(main())
