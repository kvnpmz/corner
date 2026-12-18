"""Clip the actual decimated glTF triangles. All dimensions after import are metres."""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np
from model import A, Mesh, O, X, Y, Z, norm, normals, rx, ry, rz, tri

from kit import glb

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "car/decimation_tests/no_spoiler/white_mesh_no_spoiler_2500_vertices.glb"
PINK = [0.960, 0.571, 0.582]
# The study's material families shifted by 20 to leave 20..29 for dressed actors.
MATERIALS = {
    "paint": (40, "plaster", PINK),
    "glass": (41, "flat", "24304a"),
    "trim": (42, "grain", "29232e"),
    "tyre": (43, "grain", "1d1c24"),
    "rim": (44, "metal", "978e90"),
    "caliper": (45, "grain", "e08337"),
    "lens": (46, "flat", "f9e7c8"),
    "tail": (47, "flat", "de2932"),
    "chrome": (48, "metal", "d9c7b8"),
    "amber": (49, "flat", "ff893c"),
    "disc": (50, "metal", "55525f"),
    "cavity": (51, "flat", "0e0c19"),
    "lamp": (52, "flat", "fff3ce"),
    "plate": (53, "plate", "ffffff"),
    "gold": (54, "metal", "e4aa5e"),
    "underbody": (55, "flat", "1c1721"),
}


def mat(name):
    tag, tex, tint = MATERIALS[name]
    return {"c": tint, "tex": tex, "spec": tag}


def source():
    checksum = sha256(SOURCE.read_bytes()).hexdigest()
    assert checksum == "fa6c7b80a394fcf3efe7e739de455045ece461e05e205bb1946c55d1df29e050"
    doc, data = glb.read(SOURCE)
    prim = doc["meshes"][0]["primitives"][0]
    f = glb.accessor(doc, data, prim["indices"]).reshape(-1, 3)
    p, n = (glb.accessor(doc, data, prim["attributes"][k]).astype(float) for k in ("POSITION", "NORMAL"))
    assert len(p) == 2500 and len(f) == 5276
    origin = (p.min(0) + p.max(0)) / 2
    origin[1] = p[:, 1].min()
    scale = 4.65 / np.ptp(p[:, 0])
    p = (p - origin)[:, [2, 1, 0]] * [-scale, scale, scale]
    n = n[:, [2, 1, 0]] * [-1, 1, 1]
    info = {
        "source": str(SOURCE.relative_to(HERE.parents[1])),
        "sha256": checksum,
        "vertices": len(p),
        "triangles": len(f),
        "origin": origin.tolist(),
        "scale": scale,
        "axes": ["-z", "y", "x"],
        "bounds": [p.min(0).tolist(), p.max(0).tolist()],
    }
    return list(np.c_[p, n][f]), info


def cut(polys, planes):
    """Return outside and inside polygons. Keep smooth normals across all the new edges."""
    outside, inside = [], []
    dirs, limits = map(A, zip(*planes))
    for polygon in polys:
        d = polygon[:, :3] @ dirs.T - limits
        if np.any(d.min(0) >= -1e-9):
            outside.append(polygon)
            continue
        for axis in np.where(d.max(0) > 1e-9)[0]:
            distance = polygon[:, :3] @ dirs[axis] - limits[axis]
            if distance.max() <= 1e-9:
                continue
            if distance.min() >= -1e-9:
                outside.append(polygon)
                break
            yes, no = [], []
            for i, b in enumerate(distance):
                a = distance[i - 1]
                if (a > 0) != (b > 0):
                    p = polygon[i - 1] + a / (a - b) * (polygon[i] - polygon[i - 1])
                    yes.append(p)
                    no.append(p)
                (no if b > 0 else yes).append(polygon[i])
            outside.append(A(no))
            polygon = A(yes)
        else:
            inside.append(polygon)
    return outside, inside


def edges(polys, planes):
    """Boundary segments of a convex cut, including vertices introduced on a long face."""
    dirs, limits = map(A, zip(*planes))
    for polygon in polys:
        p = polygon[:, :3]
        hits = abs(p @ dirs.T - limits) < 1e-7
        for i in np.where((hits & np.roll(hits, 1, axis=0)).any(1))[0]:
            if np.linalg.norm(p[i] - p[i - 1]) > 1e-6:
                yield p[i - 1], p[i]


def emit(m, polys, name):
    if not polys:
        return
    a = np.concatenate([p[[[0, i - 1, i] for i in range(2, len(p))]] for p in polys])
    p = a[:, :, :3]
    face = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    ok = np.linalg.norm(face, axis=1) > 1e-10
    p = p[ok].reshape(-1, 3)
    if not len(p):
        return
    n = norm(0.92 * a[ok, :, 3:] + 0.08 * norm(face[ok])[:, None])
    uv = np.c_[p[:, 0] * 0.82 + p[:, 2] * 0.47, p[:, 1] * 1.08 + p[:, 2] * 0.21]
    m.mesh(p, np.arange(len(p)).reshape(-1, 3), uv, **mat(name), n=n)


def stamp(m, polys, name, planes):
    polys, patch = cut(polys, planes)
    emit(m, patch, name)
    return polys


def outline(u, v, points, inset=0):
    # Convex drawing in two projections. Inset measured in drawing space.
    center = np.mean(points, axis=0)
    planes = []
    for (x, y), (x1, y1) in zip(points, points[1:] + points[:1]):
        a, b = norm(A([y1 - y, x - x1], float))
        d = a * x + b * y
        sign = 1 if a * center[0] + b * center[1] < d else -1
        planes.append((sign * (u * a + v * b), sign * d - inset))
    return planes


def pane(m, glass, polys, fn):
    polys, patch = cut(polys, fn(0))
    gasket, window = cut(patch, fn(0.024))
    emit(m, gasket, "trim")
    emit(glass, window, "glass")
    return polys


def line(m, pts, r, name):
    m.tube(pts, r, **mat(name), sides=5, cap=False)


# Distance from centre, axle station, rolling radius and section width.
AXLES = {"front": (0.842, 1.170, 0.367, 0.262), "rear": (0.897, -1.255, 0.378, 0.296)}


def arch(m, polys, side, axle):
    _, z, r, _ = AXLES[axle]
    depth = 0.546
    s = side * X
    # Vertical lower legs keep the old, fused tyres completely out of the sill.
    arc = [(Z * k, z * k + r + 0.039) for k in (-1, 1)]
    for a in np.linspace(0.08, np.pi - 0.08, 17):
        d = Z * np.cos(a) + Y * np.sin(a)
        arc.append((d, d @ [0, r, z] + r + 0.039))
    polys, old = cut(polys, [(-s, -depth)] + arc)
    for a, b in edges(old, arc):
        c = a + (depth - a @ s) * s
        d = b + (depth - b @ s) * s
        m.quad([a, b, d, c], **mat("cavity"))
    # A flat black wheelhouse and a small rolled edge.
    m.box([side * (depth - 0.006), 0.493, z], [0.013, 0.616, 0.842], **mat("underbody"))
    for a, b in edges(old, arc):
        if min(a @ s, b @ s) > 0.91:
            line(m, [a, b], 0.006, "trim")
    return polys


def wheel(m, brake, side, axle):
    lateral, z, r, w = AXLES[axle]
    C = A([side * lateral, r, z])
    h, lip = w / 2, 0.264 if axle == "front" else 0.272
    # Local Y is the outboard axis. The caliper lives on the steering knuckle.
    with m.at(C, rz(-90 * side)), brake.at(C, rz(-90 * side)):

        def lathe(profile, name, count=24, soft=0.56):
            m.lathe(O, profile, **mat(name), sides=count, soft=soft)

        lathe(
            [
                (-h + 0.015, lip),
                (-h, 0.314),
                (-h + 0.009, r - 0.022),
                (-h + 0.032, r),
                (h - 0.032, r),
                (h - 0.009, r - 0.022),
                (h, 0.319),
                (h, 0.291),
                (h - 0.005, lip),
            ],
            "tyre",
            32,
        )
        lathe([(h, 0.312), (h + 0.003, 0.309), (h, 0.306)], "trim", 32)
        lathe([(-h + 0.015, 0), (-h + 0.015, lip), (h - 0.01, lip)], "cavity")
        lathe(
            [(h - 0.009, lip + 0.004), (h + 0.004, lip), (h + 0.005, lip - 0.011), (h - 0.017, lip - 0.022)],
            "chrome",
        )
        lathe([(h - 0.081, 0.205), (h - 0.073, 0.208), (h - 0.073, 0.077)], "disc")
        lathe([(h - 0.073, 0.17), (h - 0.071, 0.172)], "rim")
        lathe(
            [(h - 0.074, 0), (h - 0.074, 0.078), (h - 0.002, 0.073), (h + 0.009, 0.053), (h + 0.009, 0)],
            "rim",
            12,
        )
        lathe([(h + 0.009, 0.045), (h + 0.014, 0.04), (h + 0.014, 0)], "trim", 12)
        lathe([(h + 0.014, 0.026), (h + 0.017, 0.022), (h + 0.017, 0)], "gold", 8)
        for i in range(5):
            with m.at(O, ry(72 * i)):
                m.lathe(
                    [0, h + 0.01, 0.055], [(0, 0.008), (0.006, 0.007), (0.006, 0)], **mat("chrome"), sides=6
                )
                # Five split, swept spokes, with a warm bevel along the face.
                for k in (-1, 1):
                    p = A(
                        [
                            [k * 0.003, h - 0.012, 0.065],
                            [k * 0.032, h - 0.012, 0.052],
                            [k * 0.078, h - 0.002, lip - 0.018],
                            [k * 0.048, h - 0.002, lip - 0.018],
                        ]
                    )
                    m.quad(p, **mat("rim"))
                    m.quad([p[0], p[3], p[3] + [0, -0.031, 0], p[0] + [0, -0.027, 0]], **mat("disc"))
                    m.quad([p[1], p[2], p[2] + [0, -0.031, 0], p[1] + [0, -0.027, 0]], **mat("disc"))
                    m.quad([p[0], p[3], p[3] + [k * 0.006, 0, 0], p[0] + [k * 0.006, 0, 0]], **mat("chrome"))
        brake.box([0, h - 0.057, -0.182], [0.145, 0.022, 0.064], **mat("caliper"))
        brake.box([0, h - 0.045, -0.184], [0.086, 0.004, 0.014], **mat("trim"))
    return C


def door(body, panel, glass, polys, side):
    s = side * X

    # Cut through only the outboard surface. The mirror remains attached.
    def border(d):
        return [(-s, -0.641)] + outline(
            Z,
            Y,
            [
                (-0.495, 0.977),
                (-0.435, 0.426),
                (-0.358, 0.329),
                (0.532, 0.329),
                (0.611, 0.39),
                (0.621, 0.987),
                (0.239, 1.260),
                (0.107, 1.316),
                (-0.36, 1.306),
                (-0.488, 1.274),
            ],
            d,
        )

    polys, skin = cut(polys, border(0))
    for a, b in edges(skin, border(0)):

        def inner(p):
            x = min(p @ s - 0.036, 0.794)
            return p + s * (x - p @ s)

        body.quad([a, b, inner(b), inner(a)], **mat("paint"))
    # A narrow body-coloured return separates the moving skin from the jamb.
    seam, skin = cut(skin, border(0.007))
    # Roll the edge slightly away from the key, preserving the body colour.
    for poly in seam:
        poly[:, 3:] = norm(poly[:, 3:] - 0.36 * Y)
    emit(panel, seam, "paint")

    def win(d):
        return [(s, 0.855), (-s, -0.65)] + outline(
            Z,
            Y,
            [
                (-0.47, 1.002),
                (0.557, 0.967),
                (0.574, 0.988),
                (0.227, 1.242),
                (0.093, 1.296),
                (-0.35, 1.284),
                (-0.463, 1.255),
            ],
            d,
        )

    skin = pane(panel, glass, skin, win)
    skin = stamp(panel, skin, "trim", [(-s, -0.875), (-Y, -0.936), (Y, 0.974), (-Z, -0.23)])
    skin = stamp(panel, skin, "chrome", [(-s, -0.962), (-Y, -0.955), (Z, 0.331)])
    skin = stamp(panel, skin, "trim", [(-s, -0.919), (-Y, -0.966), (Y, 0.997)])
    emit(panel, skin, "paint")
    # Handle, recess and a narrow metallic spear.
    panel.ball([side * 0.978, 0.774, -0.315], [0.013, 0.027, 0.099], **mat("trim"), sides=10)
    panel.box([side * 0.992, 0.779, -0.312], [0.019, 0.021, 0.161], **mat("chrome"), rot=rx(2))
    return polys


def hatch(body, lid, glass, polys):
    def border(d):
        return [(Y * -1, -0.952), (-Z, 2.066 - d), (Z, -0.745 - d), (X, 0.589 - d), (-X, 0.589 - d)]

    polys, skin = cut(polys, border(0))
    for a, b in edges(skin, border(0)):
        body.quad([a, b, b - Y * 0.066, a - Y * 0.066], **mat("trim"))
    seam, skin = cut(skin, border(0.013))
    for a, b in edges(skin, border(0.013)):
        lid.quad([a, b, b - Y * 0.023, a - Y * 0.023], **mat("trim"))
    emit(lid, seam, "trim")
    skin = pane(
        lid,
        glass,
        skin,
        lambda d: outline(
            X,
            Z,
            [
                (-0.52, -0.805),
                (0.52, -0.805),
                (0.553, -1.595),
                (0.506, -1.66),
                (-0.506, -1.66),
                (-0.553, -1.595),
            ],
            d,
        ),
    )
    for z in np.linspace(-1.973, -1.754, 5):
        skin = stamp(lid, skin, "trim", [(X, 0.481), (-X, 0.481), (Z, z + 0.015), (-Z, -z + 0.015)])
    emit(lid, skin, "paint")
    return polys


def screens(m, glass, polys):
    def windshield(d):
        return [(-Y, -0.922)] + outline(
            X,
            Z,
            [
                (-0.57, 0.222),
                (0.57, 0.222),
                (0.66, 0.35),
                (0.767, 0.702),
                (0.596, 0.815),
                (0.32, 0.908),
                (0, 0.946),
                (-0.32, 0.908),
                (-0.596, 0.815),
                (-0.767, 0.702),
                (-0.66, 0.35),
            ],
            d,
        )

    polys = pane(m, glass, polys, windshield)
    for side in [1, -1]:

        def quarter(d, side=side):
            return [(-side * X, -0.649)] + outline(
                Z,
                Y,
                [
                    (-1.13, 1.059),
                    (-1.096, 1.034),
                    (-0.526, 1.009),
                    (-0.526, 1.271),
                    (-0.637, 1.249),
                    (-0.897, 1.149),
                ],
                d,
            )

        polys = pane(m, glass, polys, quarter)
    return polys


def fairing(m, panels, centre, basis, circle):
    """Inset the lamp into a cut in the wing, matching the panel at the outer edge."""
    axis = basis[:, 2]
    # The lip is wider above the lamp, falling away into the hood. Keep the
    # lower edge close to the bezel to preserve the bumper and indicators.
    offset = 0.040
    border = circle[:, :2] * 0.248 + [0, offset]
    planes = [(n, d + n @ centre) for n, d in outline(*basis.T[:2], border.tolist())]
    panels, socket = cut(panels, [(-axis, 0.224 - axis @ centre)] + planes)

    # Follow all original triangle splits around the opening. Pair each with
    # the corresponding point on the chrome ring, including splits mid-edge.
    dirs, limits = map(A, zip(*planes))
    loop = {}
    for poly in socket:
        for v in poly:
            if np.min(abs(dirs @ v[:3] - limits)) < 1e-7:
                loop[tuple(v[:3].round(7))] = v
    edge = A(list(loop.values()))
    local = (edge[:, :3] - centre) @ basis
    a = np.arctan2(local[:, 1] - offset, local[:, 0])
    order = np.argsort(a)
    edge = edge[order]
    step = 2 * np.pi / len(circle)
    sector = np.floor(a[order] / step).astype(int)
    t = 0.5 + 0.5 * np.tan(a[order] - (sector + 0.5) * step) / np.tan(0.5 * step)
    rim = (1 - t[:, None]) * circle[sector] + t[:, None] * circle[sector + 1]
    inside = centre + (0.148 * rim) @ basis.T
    outside = edge[:, :3]
    wing = norm(edge[:, 3:])
    # Smooth Hermite section from the sloping wing to a shallow rolled seat.
    run = inside - outside
    tangent = run - (run * wing).sum(1, keepdims=True) * wing
    length = np.linalg.norm(run, axis=1, keepdims=True)
    start = norm(tangent) * length
    finish = norm((-0.88 * rim + 0.48 * Z) @ basis.T) * length * 0.50
    f = np.linspace(0, 1, 7)[:, None, None]
    rings = outside + f * f * (3 - 2 * f) * run + f * (1 - f) * ((1 - f) * start - f * finish)
    p = rings.reshape(-1, 3)
    n = len(edge)
    i = np.arange((len(rings) - 1) * n)
    j = i + 1 - n * ((i + 1) % n == 0)
    faces = np.stack([i, j, j + n, i + n], 1)
    # Keep the broad brushed highlight continuous over irregular triangle splits.
    normals_out, _ = normals(p, tri(faces))
    normals_out[:n] = wing
    guide = ((1 - f) * wing + f * axis).reshape(-1, 3)
    normals_out = norm(0.72 * normals_out + 0.28 * guide)
    uv = np.c_[p[:, 0] * 0.82 + p[:, 2] * 0.47, p[:, 1] * 1.08 + p[:, 2] * 0.21]
    m.mesh(p, faces, uv, **mat("paint"), n=normals_out)
    return panels


def headlight(m, side, panels):
    """Short, faired-in round lamp with a rolled bezel and fluted lens."""
    centre = A([side * 0.671, 0.699, 1.936])
    basis = ry(side * 15) @ rx(-38)
    count = 32
    angles = np.arange(count) * 2 * np.pi / count
    circle = np.stack([np.cos(angles), np.sin(angles), np.zeros(count)], axis=1)
    panels = fairing(m, panels, centre, basis, circle)
    with m.at(centre, 0.92 * basis @ rx(90)):
        m.lathe(O, [(-0.008, 0.162), (0.005, 0.163), (0.009, 0.156)], sides=count, **mat("trim"))
        m.lathe(
            O,
            [(0.006, 0.158), (0.017, 0.156), (0.024, 0.149), (0.026, 0.138), (0.019, 0.13)],
            sides=count,
            soft=0.74,
            **mat("chrome"),
        )
        m.lathe(O, [(0.019, 0.132), (0.021, 0.127), (0.021, 0.121)], sides=count, **mat("disc"))
        m.lathe(O, [(0.021, 0.124), (0.025, 0.121), (0.025, 0.117)], sides=count, **mat("chrome"))
    # Planar UVs keep the optics centred when the car moves.
    with m.at(centre, 0.92 * basis):
        dome = np.concatenate(
            [
                circle * r + Z * d
                for r, d in [(0.119, 0.024), (0.106, 0.035), (0.077, 0.046), (0.042, 0.053), (0, 0.056)]
            ]
        )
        i = np.arange(4 * count)
        j = i + 1 - count * ((i + 1) % count == 0)
        m.mesh(
            dome, np.stack([i, j, j + count, i + count], 1), dome[:, :2] / 0.238 + 0.5, **mat("lens"), soft=0.92
        )
    return panels


def fascia(m, polys):
    for side in (-1, 1):
        s = side * X
        polys = headlight(m, side, polys)
        polys = stamp(
            m,
            polys,
            "trim",
            [(-Z, -1.78)]
            + outline(
                s, Y, [(0.562, 0.306), (0.799, 0.306), (0.864, 0.353), (0.847, 0.45), (0.602, 0.44)], 0.003
            ),
        )
        polys = stamp(
            m,
            polys,
            "amber",
            [(-Z, -1.79)] + outline(s, Y, [(0.625, 0.463), (0.85, 0.481), (0.82, 0.507), (0.619, 0.49)]),
        )
        polys = stamp(m, polys, "trim", [(-s, -0.929), (Y, 0.287), (-Z, 0.846), (Z, 0.762)])
    polys = stamp(m, polys, "trim", [(-Z, -1.876), (Y, 0.274)])
    polys = stamp(
        m,
        polys,
        "cavity",
        [(-Z, -1.996)] + outline(X, Y, [(-0.511, 0.294), (0.511, 0.294), (0.426, 0.469), (-0.426, 0.469)]),
    )
    for y in [0.331, 0.37, 0.409]:
        line(
            m,
            [[x, y, 2.249 - 0.51 * x * x + (y - 0.37) * 0.31] for x in np.linspace(-0.43, 0.43, 9)],
            0.008,
            "disc",
        )
    m.ball([0, 0.682, 2.082], [0.046, 0.016, 0.051], **mat("gold"), sides=8)
    # Recessed rear strip across the pinched original tail.
    polys, patch = cut(polys, [(Z, -1.845), (Y, 0.943), (-Y, -0.803), (X, 0.913), (-X, 0.913)])
    # Dark inner housing blocks the back of the lenses in windscreen shots.
    with m.at(Z * 0.024):
        emit(m, patch, "cavity")
    patch = stamp(m, patch, "tail", [(Y, 0.912), (-Y, -0.872), (X, 0.886), (-X, 0.886)])
    for side in (-1, 1):
        patch = stamp(m, patch, "tail", [(Y, 0.856), (-Y, -0.829), (-side * X, -0.56), (side * X, 0.841)])
        patch = stamp(m, patch, "lamp", [(Y, 0.855), (-Y, -0.837), (-side * X, -0.425), (side * X, 0.539)])
    emit(m, patch, "trim")
    polys = stamp(m, polys, "underbody", [(Y, 0.432), (Z, -1.84)])
    polys = stamp(m, polys, "trim", [(Y, 0.587), (-Y, -0.511), (Z, -2.107)])
    for k in [-1, 1]:
        with m.at([k * 0.326, 0.33, -2.295], rx(90)):
            m.lathe(O, [(0, 0.074), (0.095, 0.074)], sides=12, **mat("chrome"))
            m.lathe(O, [(-0.004, 0), (-0.004, 0.059), (0, 0.065)], sides=12, **mat("cavity"))
    m.box([0, 0.594, -2.292], [0.494, 0.164, 0.06], **mat("trim"))
    m.quad(
        [[0.235, 0.521, -2.324], [-0.235, 0.521, -2.324], [-0.235, 0.667, -2.324], [0.235, 0.667, -2.324]],
        "ffffff",
        "plate",
        spec=53,
    )
    return polys


def exterior():
    polys, info = source()
    parts = defaultdict(Mesh)
    pivots = {}
    m = parts["body"]
    # Original triangle IDs on the recessed walls and floor of each scoop.
    # The two asymmetric lips stay in the paint batch. The source hash pins
    # this topology, so the mask cannot spill out onto the quarter panels.
    left = {
        2430,
        2431,
        2459,
        2478,
        2479,
        2480,
        2492,
        2495,
        2496,
        2506,
        2513,
        2516,
        2519,
        2524,
        2525,
        2526,
        2528,
        2555,
        2558,
        2559,
        2569,
    }
    right = {
        2456,
        2457,
        2460,
        2477,
        2481,
        2493,
        2494,
        2497,
        2507,
        2508,
        2509,
        2510,
        2511,
        2515,
        2523,
        2544,
        2570,
        2571,
        2572,
        2582,
        2585,
        2592,
    }
    ducts = left | right
    emit(m, [polys[i] for i in sorted(ducts)], "cavity")
    polys = [p for i, p in enumerate(polys) if i not in ducts]
    for side, suffix in ((1, "L"), (-1, "R")):
        for axle in AXLES:
            polys = arch(m, polys, side, axle)
            k = axle + "_" + suffix
            center = wheel(parts["wheel_" + k], parts["brake_" + k], side, axle)
            pivots["wheel_" + k] = pivots["brake_" + k] = center
        polys = door(m, parts["door_" + suffix], parts["glass_" + suffix], polys, side)
        pivots["door_" + suffix] = pivots["glass_" + suffix] = A([side * 0.916, 0.775, 0.722])
    polys = hatch(m, parts["boot"], parts["glass_boot"], polys)
    pivots["boot"] = pivots["glass_boot"] = A([0, 1.364, -0.736])
    polys = screens(m, parts["glass_fixed"], polys)
    polys = fascia(m, polys)
    polys = stamp(m, polys, "underbody", [(Y, 0.236)])
    emit(m, polys, "paint")
    return parts, pivots, info
