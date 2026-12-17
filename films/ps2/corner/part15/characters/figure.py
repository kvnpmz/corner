"""A whole figure in the V4 manner: head, grown throat, collar band, one-piece coat, legs.

Moved from the Afterrain V4 study (`actor.py`, `tailoring.py`, `jacket.py`, `outfit.py`).  The
joins are the study's: the throat is grown from the 42 vertices under the jaw and ends on the
first ring of the collar band, whose last ring is the first ring of the coat.  Every join
shares positions exactly, in every pose, because both sides are built from the same numbers.

What changes between the study's man, Marv and Gus is a `design`: which head, hair, maps,
colours, eyes and accessories.  `STUDY` is the study's own man, kept so the move can be checked
against the study triangle for triangle.

A pose is the study's action dictionary: bone rotations `R` and heads `P`, the shoulder
anchor `S` and chest frame `C`, the head origin `H`, face channels, and three optional scene
hooks (`press`, `touch`) that keep cloth and hands on top of furniture.  Drawing the coat
leaves the posed cloth in the pose as `coat`, in the chest frame, for a tie to lie on.
"""

from functools import cached_property, lru_cache

import numpy as np

from model import A, Mesh, Rigid, Tubes, cross3, O, Y, Z, X, col, ease, mix, norm, pi, rx, ry, sin, tri
from characters.bones import CAST, SIDES, Rig, gauss, rot_between

rig = Rig()

PHI = np.radians([0, 10, 20, 30, 40, 50, 60, 68, 75, 82, 90, 98, 106, 114, 122, 130, 138, 146, 154, 163, 171, 180])
ANGLE = np.r_[PHI, -PHI[-2:0:-1]]
sn, cs = np.sin(ANGLE), np.cos(ANGLE)
N = len(ANGLE)

# The study's man.  Tags are material classes of `light.glsl`.
STUDY = dict(
    head="renzo.npz",
    rest=None,                      # rest coordinates the face paint is fitted to (None: own)
    face=1, coat=7, eyes="domes", ring=True,
    maps=dict(head="head", hair="locks", skin="flesh", band="rib", coat="shell", legs="twill", shoes="elm"),
    hair=None,                      # None: the study's cut
    hand="bb774b",
    band=dict(colour="312d39", tile=(2.82, 0.57)),
    seat="353544", legs="424454", seat_tile=(2.6, 0.65), legs_tile=(1.9, 3.8),
    shoes=["211b23", "201d26", "41302c", "805139", "663d2e", "55322a", "3d2929", "32212a"],
    tie=None, crown=None, cuffs=None,
)


def surface(m, p, uv, c, tex, tag=0, smooth=0.48):
    p = A(p)
    rows, cols = p.shape[:2]
    i = np.arange(p.shape[0] * cols).reshape(rows, cols)[:-1, :-1].flatten()
    faces = np.stack([i, i + 1, i + 1 + cols, i + cols], 1)
    m.mesh(p.reshape(-1, 3), faces, A(uv).reshape(-1, 2), c, tex, smooth, tag)


def neckband(i):
    return _neckband(i).copy()


@lru_cache(maxsize=5)
def _neckband(i):
    # The band rises behind the neck and curves down across the sternum.
    w, drop, depth = [(72, 0, 0), (76, -1.5, 3), (79, 2, 6), (82, 26, 8), (84, 40, 10)][i]
    opening = np.maximum(cs, 0.0) ** 3.4
    x = -5 + w * sn + 1.8 * np.sin(3 * ANGLE)
    y = 84 - 24 * cs - 6 * np.maximum(cs, 0) ** 2
    y -= drop * (0.12 + 0.88 * opening)
    y += 1.4 * np.sin(3 * ANGLE + 0.37) + 1.8 * sn
    z = 51 + (82 + depth) * cs - 0.056 * drop
    return np.stack([x, y, z], axis=1)


def join(u, v):
    return np.array([u, np.roll(u, -1), np.roll(v, -1), v]).T


@lru_cache(maxsize=16)
def _globe(z, radii, sides, angles):
    # Concentric rings on the exposed part of the ellipsoid, with analytic
    # normals. The iris, pupil and catchlight turn with the original gaze.
    theta = 2 * pi * np.arange(sides) / sides
    phi = np.radians(angles)[:, None]
    x = np.cos(theta) * np.sin(phi)
    y = np.sin(theta) * np.sin(phi)
    rings = np.stack([x, y, np.broadcast_to(np.cos(phi), x.shape)], axis=-1)
    unit = np.vstack([Z, rings.reshape(-1, 3)])
    ids = np.arange(1, len(unit)).reshape(-1, sides)
    adjacent = np.roll(ids, -1, axis=1)
    faces = [np.stack([ids[0] * 0, ids[0], adjacent[0]], axis=1)]
    for i, j, k, l in zip(ids, ids[1:], adjacent[1:], adjacent):
        faces.extend([np.stack([i, j, k], axis=1), np.stack([i, k, l], axis=1)])
    p = unit * radii + z * Z
    return p, np.vstack(faces), norm(unit / radii)


def dome(m, z, radii, color, sides, angles, tag=5, tex="flat", uv=None):
    p, faces, normals = _globe(z, tuple(radii) if np.ndim(radii) else radii, sides, tuple(angles))
    m.mesh(
        p,
        faces,
        np.zeros((len(p), 2)) if uv is None else uv(p),
        color,
        tex,
        spec=tag,
        n=normals,
    )


# Each half section of the coat is specified in mm in the moving shoulder frame.
# Extra points in front allow the fold rising from the arm to taper off
# before reaching the top of the shoulder.
LANDMARKS = [
    # Clavicle and trapezius
    [
        (0, 12, 144), (24, 14, 142), (46, 19, 137), (66, 25, 127), (85, 31, 116), (99, 36, 107),
        (111, 40, 96), (123, 44, 84), (136, 47, 68), (146, 49, 52), (153, 50, 35), (155, 50, 16),
        (154, 49, -4), (148, 50, -23), (137, 53, -40), (123, 57, -52), (106, 61, -61), (88, 65, -67),
        (68, 68, -71), (46, 71, -74), (23, 73, -76), (0, 74, -77),
    ],
    # Across the top of the arm
    [
        (0, -6, 150), (29, -4, 148), (56, -1, 143), (81, 5, 134), (104, 10, 123), (123, 14, 113),
        (140, 17, 103), (157, 21, 94), (175, 25, 82), (192, 27, 67), (206, 29, 47), (214, 29, 21),
        (213, 28, -7), (204, 25, -32), (185, 24, -57), (167, 26, -75), (143, 30, -89), (116, 34, -100),
        (87, 38, -107), (58, 40, -111), (29, 42, -114), (0, 43, -115),
    ],
    # Deltoid
    [
        (0, -34, 153), (31, -34, 150), (62, -31, 146), (90, -27, 140), (115, -23, 131), (132, -20, 122),
        (146, -18, 114), (166, -14, 111), (189, -10, 109), (214, -6, 98), (236, -3, 75), (248, -4, 44),
        (248, -8, 11), (237, -12, -28), (213, -16, -56), (186, -17, -81), (161, -16, -103), (131, -14, -116),
        (98, -12, -125), (65, -10, -130), (32, -9, -132), (0, -9, -134),
    ],
    # Pinch where the upper arm leaves the chest
    [
        (0, -81, 143), (29, -82, 143), (58, -84, 142), (87, -85, 138), (113, -84, 131), (129, -82, 119),
        (141, -78, 98), (168, -62, 129), (207, -56, 129), (243, -53, 111), (261, -61, 82), (261, -84, 43),
        (240, -107, 6), (209, -118, -13), (168, -115, -14), (171, -108, -71), (157, -102, -107), (129, -96, -125),
        (96, -94, -136), (64, -92, -143), (31, -91, -147), (0, -91, -148),
    ],
]

FRONT = [
    # Chest print, with the roll of the lapel just outside the band.
    [0, 0.035, 0.074, 0.113, 0.149, 0.181, 0.2, 0.219, 0.238, 0.264, 0.306, 0.35],
    [0, 0.068, 0.127, 0.183, 0.235, 0.274, 0.316, 0.36, 0.404, 0.45, 0.487, 0.49],
    [0, 0.076, 0.15, 0.22, 0.285, 0.34, 0.387, 0.43, 0.46, 0.482, 0.49, 0.49],
    [0, 0.08, 0.16, 0.234, 0.305, 0.36, 0.407, 0.452, 0.48, 0.49, 0.49, 0.49],
    [0, 0.08, 0.16, 0.239, 0.306, 0.36, 0.413, 0.458, 0.48, 0.49, 0.49, 0.49],
]

HEIGHT = [
    [0.818, 0.836, 0.88, 0.928, 0.96, 0.982, 0.987, 0.99, 0.99, 0.99, 0.99, 0.99],
    [0.797, 0.804, 0.82, 0.84, 0.866, 0.884, 0.9, 0.916, 0.938, 0.953, 0.966, 0.98],
    [0.748, 0.75, 0.76, 0.774, 0.79, 0.802, 0.82, 0.835, 0.86, 0.89, 0.91, 0.93],
    [0.65, 0.654, 0.66, 0.671, 0.685, 0.696, 0.71, 0.724, 0.736, 0.75, 0.78, 0.79],
    [0.47, 0.47, 0.47, 0.47, 0.47, 0.48, 0.5, 0.51, 0.51, 0.53, 0.56, 0.59],
]


def quarter(p):
    # Face-varying artwork stays on the cloth through the armhole.
    middle = 0.5 * (p + np.roll(p, -1, axis=1))
    centre = np.broadcast_to(p.mean(axis=1, keepdims=True), p.shape)
    return np.stack([p, middle, centre, np.roll(middle, 1, axis=1)], axis=2).reshape(-1, 4, p.shape[2])


def lamp(row, j, side, turn):
    # Two painted light patterns in the coordinates of the moving coat.
    # The turn carries the jaw shadow from the far lapel into the bib.
    u = j * side
    away = [0.25, 0.186, 0.072, 0.016, 0.0][row] * np.exp(-(((u - 5.8 + row * 0.53) / 3.5) ** 2))
    front = [0.174, 0.142, 0.062, 0.018, 0.0][row] * np.exp(-(((u - 2.6 + row * 0.28) / 4.7) ** 2))
    amber = [0.04, 0.10, 0.14, 0.095, 0.018][row] * np.exp(-(((u + 8.7) / 2.92) ** 2))
    return 1.0 - mix(away, front, turn) + amber


@lru_cache(maxsize=8)
def _adjacency(indices):
    """Only connectivity is constant. Recompute all positions and normals per pose."""
    faces = np.frombuffer(indices, dtype=np.int64).reshape(-1, 4)
    pairs = np.stack([faces, np.roll(faces, -1, axis=1)], axis=2).reshape(-1, 2)
    edges, inv, count = np.unique(np.sort(pairs, axis=1), axis=0, return_inverse=True, return_counts=True)
    degree = np.bincount(faces.ravel())[:, None]
    return edges, inv, count, degree


class Coat:
    def __init__(self, pattern, tag, tex):
        self.pattern, self.tag, self.tex = pattern, tag, tex
        self.geometry = []
        self.print_uv = []
        self.weave = []
        self.blend = []
        self.faces = []
        self.chart = None

    def add(self, xyz, u, v, a, b, tint, blend):
        start = len(self.geometry)
        self.geometry.extend(xyz)
        self.print_uv.extend(np.stack(np.broadcast_arrays(u, v), axis=-1))
        self.weave.extend(np.stack(np.broadcast_arrays(a, b, tint), axis=-1))
        self.blend.extend(self.tag + 0.4 * np.broadcast_to(blend, (len(xyz),)))
        return start + np.arange(len(xyz))

    def link(self, upper, lower, flip=False):
        faces = join(upper, lower)
        self.faces.extend(faces if flip else faces[:, ::-1])

    def shape(self, p, faces):
        # A single Catmull-Clark pass rounding the caps. The neckline, cuff
        # openings and hem keep their exact boundaries. Fade the smoothing
        # before the elbows to retain the established angular silhouette.
        facepoints = p[faces].mean(axis=1)
        edges, inv, count, degree = _adjacency(faces.astype(np.int64, copy=False).tobytes())
        mid = p[edges].mean(axis=1)
        adj = np.zeros_like(mid)
        np.add.at(adj, inv, facepoints.repeat(4, axis=0))
        edgepoints = mix(mid, adj / count[:, None], 0.5)
        edgepoints[count == 1] = mid[count == 1]
        avg = np.zeros_like(p)
        np.add.at(avg, faces.ravel(), facepoints.repeat(4, axis=0) + 2 * mid[inv])
        rounded = p + (avg / degree - 3 * p) / degree
        rounded[edges[count == 1]] = p[edges[count == 1]]
        amount = ease((p[:, 1] + 169.0) / 114.0)
        pos = mix(p, rounded, amount[:, None])
        edgepoints = mix(mid, edgepoints, amount[edges].mean(axis=1)[:, None])
        # Keep one fixed set of samples from the smoothed control mesh.
        # Both sleeves and the chest use the same topology in every pose.
        return np.concatenate([pos, edgepoints, facepoints])[self.pattern["ids"]]

    def draw(self, m, action, arms, S, R, turn, t):
        # Pose a fresh copy. The rest pattern never receives any displacement or table contacts.
        f = self.faces
        p = self.geometry.copy()
        weave = self.weave.copy() if self.chart is None else None
        fade = A([0.03, 0.16, 0.44, 0.72, 0.9, 1.0, 0.89, 0.58, 0.17])
        for s, (opening, rings) in self.sleeves.items():
            cloth, tones, _ = arms[s]
            order = (-(np.arange(10) - 1) * s) % 10
            arm = (cloth[:, order] - S) @ R * 1000
            # Elbows are planted. Protract the shoulder with the turn.
            trace = arm[0, :9] - A(LANDMARKS[-1][6:15]) * [s, 1, 1]
            for row, ring in enumerate(self.shoulders, 1):
                zone = ring[np.arange(6, 15) * s]
                p[zone] += trace * fade[:, None] * (row / 4) ** 2 * 0.83
                p[zone, 1] += s * (2.4 * sin(pi * turn) + 1.05 * sin(t * 2.1)) * (row / 4)
            # Ease the cloth and its shading from the armpit to the first sleeve ring.
            p[opening[-1]] = mix([134 * s, -113, 41], arm[0, -1], 0.29)
            bend = mix(p[opening], arm[1], 0.41)
            bend[0:3, 2] += [2, 1, 0]
            bend[1:5, 0] += s
            bend[1:4, 1] += [1, 5, 2]
            p[rings[0]], p[rings[1:]] = bend, arm[1:]
            if weave is not None:
                tones = tones[:, order]
                val = mix(weave[opening, 2], tones[1], 0.61)
                val[:3] *= [0.90, 0.985, 1.008]
                weave[rings[0], 2], weave[rings[1:], 2] = val, tones[1:]
        if self.hem:
            H, pelvis = action["P"]["root"], action["R"]["root"]
            hem = ((H - S) + self.seam @ pelvis.T) @ R * 1000
            for ring, weight, lift in self.hem:
                p[ring] += weight * (hem - self.rest)
                p[ring, 1] += lift

        chart = self.chart
        if weave is not None:
            # The sleeve chart closes on the inside of the bent elbow.
            # Unwrap by face so the seam doesn't streak across a whole quad.
            uv = weave[f]
            u = uv[:, :, 0]
            u -= np.round(u - u[:, 0:1])
            uv = quarter(uv)
            corner = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]])
            chart = corner.reshape(-1, 3)[self.pattern["weave"]]
            # At the rail the tones depend on sleeve height. Otherwise they're fixed for this cut.
            if not action["rail"]:
                self.chart = chart
        # Keep the printed artwork aligned to the chest on the same
        # smoothed surface. Store the two charts as corner and vertex data.
        packed = np.column_stack([p, self.print_uv, self.blend])
        xyz = self.shape(packed, f)
        if action.get("press"):
            # Compress the bent sleeve onto the table before calculating
            # normals. One displacement per shared vertex keeps the cuff closed.
            world = xyz[:, :3] * 0.001 @ m.rot.T + m.pos
            if "press_coat" in action:
                action["press_coat"](world, self.pattern["faces"])
            else:
                action["press"](world)
            xyz[:, :3] = 1000 * (world - m.pos) @ m.rot
        # The posed cloth in the chest frame, for whatever is worn on top of it.
        faces = self.pattern["faces"]
        # A turned forearm can be in front of the shirt. Only project the
        # blade onto the chest chart, never onto a passing sleeve.
        action["coat"] = (xyz[:, :3] * 0.001, faces)
        action["chest_faces"] = faces[xyz[faces, 5].max(1) < self.tag + .2]
        m.mesh(
            xyz[:, :3] * 0.001,
            self.pattern["faces"],
            np.clip(xyz[:, 3:5], [0.012, -0.68], 0.99),
            chart,
            self.tex,
            0.62,
            xyz[:, 5],
        )


@lru_cache(maxsize=1)
def _sleeve_sections():
    """Cut the thirteen rings once. The four moving directions are solved in sleeve()."""
    sections = [
        # direction, interpolation along the bone, width, depth, chart height, value
        (0, u, r, d, 0.907 - 0.436 * u, val)
        for u, r, d, val in [
            (0.326, 0.078, 0.079, 1.01),
            (0.596, 0.073, 0.074, 0.96),
            (0.79, 0.073, 0.078, 0.87),
        ]
    ]
    sections += [(1, 0.96, 0.079, 0.073, 0.503, 0.88), (2, 0.045, 0.079, 0.074, 0.463, 0.9)]
    sections += [
        (3, u, r, d, 0.464 - u * 0.456, val)
        for u, r, d, val in [
            (0.174, 0.078, 0.073, 0.97),
            (0.407, 0.073, 0.068, 1.02),
            (0.70, 0.062, 0.061, 0.99),
            (0.804, 0.063, 0.055, 0.97),
            (0.832, 0.054, 0.055, 0.78),
            (0.851, 0.058, 0.053, 0.93),
            (0.993, 0.051, 0.047, 0.88),
            (1.0, 0.016, 0.016, 0.34),
        ]
    ]
    direction, u, r, d, v, val = A(sections).T[:, :, None]
    a = np.arange(10) * 2 * pi / 10
    f = 1 + 0.044 * np.sin(5 * a + 14 * v) + 0.026 * np.cos(3 * a - 22 * v)
    x = r * np.sin(a) * f
    z = d * np.cos(a) * f
    along = 0.006 * np.sin(a * 2 + v * 10)
    tone = 1 + 0.043 * np.sin(a * 4 - v * 13) - 0.098 * (1 - np.cos(a))
    return direction.astype(int), u, x[..., None], z[..., None], along[..., None], val, tone, v[:, 0]


def sleeve(s, sh, e, w, C, rail):
    upper = norm(e - sh)
    lower = norm(w - e)
    axes = A([upper, norm(0.84 * upper + 0.45 * lower), norm(0.43 * upper + 0.85 * lower), lower])
    if rail:
        x = A([norm(cross3(axis, Z)) for axis in axes])
    else:
        # Parallel transport prevents a twisting cuff when the forearm points straight ahead.
        base = rot_between(-C[:, 1], upper)
        x = A([rot_between(upper, axis) @ base @ -C[:, 0] for axis in axes])
    z = A([cross3(i, axis) for i, axis in zip(x, axes)])
    idx, u, width, depth, along, val, tone, vs = _sleeve_sections()
    p = mix(np.where(idx < 2, sh, e), np.where(idx < 2, e, w), u)
    cloth = p[:, None] + width * x[idx] + depth * z[idx] + along * axes[idx]
    if rail:
        cloth[:, :, 1] = np.maximum(0.001, cloth[:, :, 1])
        tone = tone - 0.31 * ease((0.046 - cloth[:, :, 1]) / 0.045)
    return cloth, val * tone, vs


# The study's cut: temple line, crown rings and nine waved locks, in mm of head space.
STUDY_HAIR = dict(
    line=[
        (0, 60, 98), (18, 64, 94), (37, 61, 83), (46, 56, 73), (53, 41, 60), (59, 38, 50), (68, 8, 32),
        (71, -20, 22), (74, -24, 13), (74, 4, 10), (74, 13, -5), (76, 6, -26), (68, -31, -44),
        (56, -52, -65), (29, -58, -86), (0, -65, -96),
    ],
    rings=[(81, 59, 104, 0), (82, 79, 99, -3), (65, 106, 84, -9), (42, 118, 55, -11), (9, 122, 15, -7), (0, 123, 0, -9)],
    shade=[0.43, 0.74, 0.94, 1.22, 1.24, 1.04, 1.0, 1.0],
    tint=[1.09, 1.09, 1.16],
    locks=[
        ([(42, 59, 72), (32, 91, 85), (-9, 106, 86), (-45, 93, 79), (-58, 71, 61), (-63, 49, 54)], [7, 21, 26, 20, 14, 2]),
        ([(32, 70, 78), (17, 87, 95), (-3, 88, 99), (-26, 76, 99), (-45, 67, 84), (-54, 64, 68)], [7, 12, 14, 13, 10, 3]),
        ([(0, 86, 97), (-25, 82, 98), (-40, 65, 92), (-44, 46, 86), (-56, 35, 70)], [8, 9, 11, 7, 0.3]),
        ([(-35, 82, 85), (-58, 81, 73), (-68, 61, 54), (-75, 46, 30), (-79, 41, 8), (-78, 54, -18)], [6, 13, 17, 13, 9, 0.5]),
        ([(33, 65, 83), (53, 78, 68), (69, 63, 48), (78, 49, 11), (78, 44, -18), (70, 47, -41)], [5, 15, 17, 14, 11, 2]),
        ([(48, 53, 69), (66, 49, 49), (76, 29, 21), (77, 23, -4), (78, 33, -21)], [3, 9, 10, 8, 1]),
        ([(-49, 55, 70), (-63, 52, 55), (-74, 36, 33), (-77, 20, 11), (-81, 22, -16)], [3, 11, 10, 8, 1]),
        ([(-62, 18, -45), (-70, -8, -47), (-66, -36, -52), (-56, -49, -56)], [7, 12, 9, 2]),
        ([(62, 18, -45), (70, -8, -47), (66, -36, -52), (56, -49, -56)], [7, 12, 9, 2]),
    ],
    lowered=4, sides=(6, 5, 5), lock_shade=(1.33, 0.76), lock_tint=[1, 1.04, 1.12],
)


def prepare_locks(st):
    specs = []
    lines = np.zeros((len(st["locks"]), max(len(p) for p, r in st["locks"]), 3))
    tips = []
    for j, (pts, rs) in enumerate(st["locks"]):
        p = A(pts) * 0.001
        if j < st["lowered"]:
            p[:, 1] = 0.073 + (p[:, 1] - 0.073) * 0.81
            p[:, 1] += 0.008
            rs = A(rs) * 0.89
        c = np.linspace(*st["lock_shade"], len(pts))[:, None] * st["lock_tint"]
        sides = st["sides"][0] if j < 5 else st["sides"][1]
        specs.append((A(rs) * 0.001, sides, c))
        lines[j, : len(p)] = p
        tips.append(len(p) - 1)
    return Tubes(specs), lines, tips


class Figure:
    """One man: fitted head data and a design, drawn into a `model.Mesh` for a pose."""

    def __init__(self, design, folder=CAST):
        self.design = d = dict(STUDY, **design)
        self.d = dict(np.load(folder / d["head"]))
        self.edge = self.d["edge"]
        assert len(self.edge) == N
        self.rest = self.d["base"] if d["rest"] is None else dict(np.load(folder / d["rest"]))["base"]
        self.cap = dict(np.load(folder / "hair.npz"))
        self.pattern = dict(np.load(folder / "coat.npz"))
        self.style = d["hair"] or STUDY_HAIR

    # Body -------------------------------------------------------------------------------

    def build(self, m, a):
        with m.at(a["H"], a["R"]["head"] * 1.055):
            self.face(m, a)
        self.hands(m, a)

    def expression(self, a):
        d = self.d
        base = d["base"]
        blink, smile, brow = a["blink"], a["smile"], a["brow"]
        x, y, z = base.T
        asym = 0.8 + 0.25 * ease((-x + 0.015) / 0.035)
        p = (
            base
            + d["close"] * blink
            + smile * asym[:, None] * d["smile"]
            + brow * d["brow"]
            + 0.25 * brow * d["inner"]
            + (-0.215 + 0.52 * smile) * (1 - blink) * d["squint"]
        )
        self.fit(p, x, y, z, brow)
        if not a["rail"]:
            shapes = rig.mouth
            # Pose the mouth on its original vertices. A small mix of
            # independent lip motion lets the corners close before the jaw.
            p += (
                0.364 * a["talk"] * shapes["open"]
                + 0.38 * a["round"] * shapes["pursing"]
                + 0.21 * a["wide"] * shapes["parling"]
                + 0.065 * a["talk"] * shapes["part-later"]
            )
        return p

    def fit(self, p, x, y, z, brow):
        """The study's finishing touches to its sculpt."""
        if self.design.get("fit"):
            return self.design["fit"](p, x, y, z, brow)
        p[:, 0] *= 1 + 0.093 * gauss((y + 0.077) / 0.026) * ease((z + 0.011) / 0.069)
        p[:, 2] -= 0.006 * ease((z - 0.094) / 0.018) * gauss((y + 0.04) / 0.021)
        p[:, 1] += 0.005 * ease((-y - 0.078) / 0.035)
        p[:, 0] *= 1 + 0.052 * gauss((y + 0.003) / 0.016) * ease((z - 0.045) / 0.021)
        p[:, 1] += 0.003 * brow * gauss((y - 0.017) / 0.014) * gauss((x + 0.031) / 0.022) * ease((z - 0.05) / 0.018)
        p[:, 0] *= 1 + 0.066 * ease((abs(x) - 0.066) / 0.015)

    def face(self, m, a):
        p = self.expression(a)
        self.throat(m, p, a["S"], a["C"])
        self.mouth(m, a)
        self.hair(m, a["t"])
        self.eyes(m, a)

    @cached_property
    def _neck(self):
        """Keep the collar profile, UVs and head connectivity in the cast."""
        d, EDGE = self.d, self.edge
        rest = self.rest
        tag = self.design["face"]
        count = len(d["base"])
        bottom = neckband(0)
        # Separate the turn of the skull from the turn at the collarbones.
        # A little of the arc stays in the throat. Most of the lateral flare
        # occurs near the clavicles. Both ends are constrained in 3D.
        offset = np.stack([-3 * sn, -21 + 5 * cs, -13 - 2 * cs], 1)
        end = bottom + np.stack([-18 * sn, 13 + 6 * cs * cs, 15 - 7 * cs], 1)
        bands = (0.18, 0.43, 0.72, 1.0)
        indices = EDGE
        faces, colors, tags = [d["faces"]], [rest * 1000], [np.full(count, float(tag))]
        profiles = []
        texcoords = [d["uv"] * [1, -1] + [0, 1]]
        for i, u in enumerate(bands):
            ridge = np.exp(-(((abs(ANGLE) - 1.62 + 0.991 * u) / 0.247) ** 2))
            detail = np.sin(pi * u) * (0.82 * np.cos(5 * ANGLE) + 3.5 * ridge)
            profiles.append(((1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u) * end,
                             u**3 * bottom, detail[:, None] * np.stack([sn, sn * 0, cs], 1)))
            colors.append(mix(rest[EDGE] * 1000, np.stack([70 * sn, -183 + sn * 0, 69 * cs - 21], 1), u))
            tags.append(np.full(N, tag + 0.4 * u))
            more = count + i * N + np.arange(N)
            faces.append(tri(join(indices, more)[:, ::-1]))
            texcoords.append(np.zeros((2 * N, 3, 2)))
            indices = more
        return offset, profiles, np.concatenate(faces), np.concatenate(texcoords), np.concatenate(colors), np.concatenate(tags)

    def throat(self, m, p, S, R):
        offset, profiles, faces, uv, colors, tags = self._neck
        a = (p[self.edge] @ m.rot.T + (m.pos - S)) @ R * 1000
        start = a + offset
        inv = np.linalg.inv(m.rot.T)
        points = [p]
        for x, y, end, bottom, detail in profiles:
            neck = x * a + y * start + end + bottom + detail
            points.append(((neck * 0.001 @ R.T) + (S - m.pos)) @ inv)
        m.mesh(np.concatenate(points), faces, uv, colors, self.design["maps"]["head"], 0.85, tags)

    @cached_property
    def _mouth(self):
        # Recessed mouth backing, upper dental arch, and tongue. The upper
        # arch stays in skull space and the tongue follows the hinge of the jaw.
        shift = A(self.design.get("mouth", (0, 0, 0)), dtype=float)

        def strip(m, xs, depth, rows):
            x = np.linspace(-xs, xs, len(depth))
            p = np.array([np.stack([x, y + k * x * x / 300, np.array(depth) + z], axis=1) for y, k, z, c in rows])
            tint = np.array([col(c) for y, k, z, c in rows])[:, None, :]
            colors = tint * (1 - 0.44 * (x / xs) ** 2)[None, :, None]
            surface(m, (p + shift) * 0.001, np.zeros((*p.shape[:2], 2)), colors.reshape(-1, 3), "flat", -4)

        upper, tongue = Rigid(), Rigid()
        strip(upper, 30, [69, 78, 81, 78, 69], [(-96, 1, -6, "210f12"), (-74, 1, 0, "291115"), (-54, 0, -1, "150c11")])
        strip(upper, 20, [81, 86, 89, 90, 89, 86, 81], [(-73.6, 2, 0, "c79b75"), (-66, 1, -0.3, "78533a")])
        strip(tongue, 18, [78, 82, 84, 85, 84, 82, 78], [(-84, 0, 1, "401b19"), (-75, 1, 0, "863e35")])
        return upper, tongue

    def mouth(self, m, a):
        upper, tongue = self._mouth
        upper.draw(m)
        pivot = rig.head["jaw"] / 1.055
        hinge = a["R"]["head"].T @ a["R"]["jaw"]
        with m.at(pivot - hinge @ pivot, hinge):
            tongue.draw(m)

    @cached_property
    def _scalp(self):
        m = Rigid()
        st, cap = self.style, self.cap
        tex = self.design["maps"]["hair"]
        # The first row follows the temple and wraps up and over the ear.
        line = A(st["line"])
        root = np.r_[line[:0:-1] * [-1, 1, 1], line] * 1.0
        a = np.unwrap(np.arctan2(root[:, 0], root[:, 2]))
        root[:, 1] += 2 * np.sin(a * 4 + 0.3) - 3 * np.cos(7 * a) + 2 * np.cos(a)
        rng = np.random.default_rng(719)
        p = [root * [0.93, 1, 0.918], root]
        for i, (w, h, d, off) in enumerate(st["rings"]):
            ring = np.stack([w * np.sin(a) + off, h + 9 * np.cos(a) - 6 * np.sin(3 * a), d * np.cos(a) - 7], 1)
            if i == 0:
                ring = mix(root, ring, 0.42) * [1.06, 1, 1.044]
            if i < 4:
                ring += rng.uniform(-2.3, 2.3, ring.shape)
            else:
                ring[:, 1] = h
            ring[-1] = ring[0]
            p.append(ring)
        p = A(p)
        if st.get("sweep"):
            p = st["sweep"](p, a)
        c = A(st["shade"]).repeat(len(a))
        if st.get("temple"):
            c *= np.tile(1 - st["temple"] * np.sin(a)**4, len(p))
        m.mesh(
            p.reshape(-1, 3)[cap["ids"]] * 0.001,
            cap["faces"],
            cap["uv"],
            c[cap["ids"], None] * st["tint"],
            tex,
            0.16,
            3,
        )
        return m

    def hair(self, m, t):
        self._scalp.draw(m)
        st, tex = self.style, self.design["maps"]["hair"]
        # Waved locks in broad wedges. A slight lift in the breeze at the tips.
        if not hasattr(self, "locks"):
            self.locks = prepare_locks(st)
        tubes, base, tips = self.locks
        lines = base.copy()
        for j, i in enumerate(tips):
            lines[j, i] += 0.003 * sin(t * 4.8 + j) * A([0.7, 1, 0.4]) * st.get("breeze", 1.0)
        tubes.draw(m, lines, tex, 0.16, 3, (0.48, 0.83))

    def eyes(self, m, a):
        d = self.d
        blink, gaze, look = a["blink"], a["gaze"], a["look"]
        for s in [-1, 1]:
            center = d["eye"] * [1.052 * s, 1, 1] + [0, -0.0014, 0.0001 - 0.002 * blink]
            with m.at(center):
                if self.design["eyes"] == "domes":
                    dome(m, 0, [0.0169, 0.0146, 0.0154], "967560", 12, [22, 43, 66, 104])
                    with m.at(O, ry(gaze + 10 * s) @ rx(-look)):
                        dome(m, 0.01375, [0.0074, 0.0067, 0.00206], "40251a", 12, [45, 90])
                        dome(m, 0.01525, [0.0045, 0.004, 0.00094], "170f10", 10, [45, 90])
                        with m.at([-0.0023, 0.0023, 0.01594]):
                            dome(m, 0, 0.00083, "d3aa79", 8, [90], tag=-1)
                else:
                    self.design["eyes"](m, s, gaze, look)

    def hands(self, m, a):
        R, P = a["R"], a["P"]
        d = rig.hands
        matrices = rig.matrices(R, P)
        for s, side in SIDES:
            q, _ = rig.skin(R, P, d[side + "xyz"], d[side + "weight"], matrices=matrices)
            q = mix(P["wrist." + side], q, 0.84)
            if a.get("touch"):
                a["touch"](side, q)
            tint = d[side + "color"][:, None] * col(self.design["hand"])
            if a["rail"] and s < 0:
                tint *= 0.68
            m.mesh(q, d[side + "faces"], d[side + "uv"] * 0.63, tint, self.design["maps"]["skin"], 0.72, 5)
        if self.design["ring"]:
            bone = "finger4-1.L"
            center = P[bone] + R[bone] @ d["ring"]
            axis = R[bone] @ norm(rig.tail[bone] - rig.head[bone])
            center = mix(P["wrist.L"], center, 0.84)
            m.tube(
                [center - axis * 0.0036, center + axis * 0.0036],
                0.0108, "dfb469", "metal", 11, 0.6, 5, tile=(0.16, 0.08), cap=False,
            )

    # Clothes ----------------------------------------------------------------------------

    def dress(self, m, a):
        P, C = a["P"], a["C"]
        arms = {}
        for s, side in SIDES:
            sh, el, w = [P[n + "." + side] for n in ("upperarm01", "lowerarm01", "wrist")]
            arms[s] = sleeve(s, sh, el, w, C, a["rail"])
        self.jacket(m, a["S"], C, arms, a["turn"], a["t"], a)
        if "seat_key" in a:
            self.seated(m, a)
        else:
            self.lower(m, a)
        for extra in ("tie", "crown", "cuffs"):
            if self.design[extra]:
                self.design[extra](m, a)

    @cached_property
    def _band(self):
        m = Rigid()
        b = self.design["band"]
        profiles = A([neckband(i) for i in range(5)]) * 0.001
        tones = A(b.get("tones", [0.54, 0.97, 1.04, 0.80, 0.67]))[:, None] * col(b["colour"])
        idx = [0, 1, 2, 4]
        m.rings(profiles[idx], tones[idx], self.design["maps"]["band"], 0.67, 4, tile=b["tile"], v=[0, 0.25, 0.5, 1])
        return m

    def jacket(self, m, S, R, arms, turn, t, action):
        with m.at(S, R):
            self._band.draw(m)
            # Keep just one cut per costume. Rail and seat change the chart, turn changes its lighting.
            key = (turn, action["rail"], action.get("sit"))
            if key != getattr(self, "_cut_key", None):
                self._coat = self._cut_coat(*key)
                self._cut_key = key
            self._coat.draw(m, action, arms, S, R, turn, t)

    def _cut_coat(self, turn, rail, seated):
        coat = Coat(self.pattern, self.design["coat"], self.design["maps"]["coat"])
        idx = np.arange(N)
        j = np.minimum(idx, N - idx)
        side = np.where(idx < N // 2, 1, -1)
        coat.shoulders = []
        coat.sleeves = {}
        coat.hem = []
        last = None
        for row in range(5):
            if row == 0:
                p = neckband(4)
            else:
                p = A(LANDMARKS[row - 1], float)[j]
                p[:, 0] *= side
                p[:, 0] -= 6 * (1 - row / 4.0)
                p[:, 1] += 1.6 * np.sin(4 * idx * 2 * pi / N + 0.5 * row) + 0.9 * np.sin(9 * idx * 2 * pi / N)
                p[:, 2] += [0, 7, 6, 2, 0][row] * np.exp(-(((j - 4.3) / 1.45) ** 2))
                p[:, 2] += 2.2 * np.cos(5 * idx * 2 * pi / N + 0.8 * row)
                lift = [0, 9, 19, 19, 7][row]
                p[:, 1] += lift * (0.25 + 0.75 * ease((j - 2.0) / 6.0))
                p[:, 0] -= side * ease((j - 4) / 5.0) * [0, 1, 7, 6, 3][row]
                p[:, 0] -= [0, 0, 0, 3, 6][row] * side * np.exp(-(((j - 10.0) / 2.6) ** 2))
                # Shallow ridge of the deltoid and the pull into the armpit.
                p[:, 2] += [0.0, 3.0, 5.0, 7.0, 4.0][row] * np.exp(-(((j - 8.0) / 2.0) ** 2))
                p[:, 2] -= [0.0, 0.0, 1.0, 6.0, 7.0][row] * np.exp(-(((j - 6.1) / 1.0) ** 2))
                p[:, 2] += [0.0, 0.0, 2.0, 7.0, 11.0][row] * np.exp(-(((j - 7.32) / 1.41) ** 2))
                p[:, 1] += [0.0, 0.0, 0.0, 2.0, 6.0][row] * np.exp(-(((j - 7.5) / 1.37) ** 2))
            u = 0.5 + side * np.take(FRONT[row], np.minimum(j, 11))
            v = np.take(HEIGHT[row], np.minimum(j, 11))
            a = 0.5 - side * (j - 7) * 0.1
            b = [1.40, 1.22, 1.05, 0.89, 0.752][row] - 0.012 * (j - 7)
            blend = ease((j - ([5.0, 5.0, 5.35, 5.55, 5.4][row])) / [4.0, 4.0, 3.1, 2.45, 1.85][row])
            tint = [0.78, 1.015, 1.059, 1.02, 0.986][row] * (1 - 0.07 * np.abs(sn) ** 3)
            tint -= [0.07, 0.054, 0.019, 0.124, 0.449][row] * np.exp(-(((j - 6) / 0.87) ** 2))
            tint += [0.0, 0.0, 0.0, 0.032, 0.084][row] * np.exp(-(((j - 7.58) / 1.16) ** 2))
            tint -= 0.155 * ease((row - 2) / 2.0) * np.exp(-(((j - 14.0) / 1.8) ** 2))
            tint -= 0.104 * np.exp(-((j / 4.0) ** 2)) * (1 - row * 0.25)
            tint *= lamp(row, j, side, turn)
            ring = coat.add(p, u, v, a, b, tint, blend)
            if last is not None:
                coat.shoulders.append(ring)
                coat.link(last, ring)
            last = ring
            if row == 0:
                # The folded coat edge rises around the band at the sides
                # and falls open at the front, just outside the placket.
                lapel = ease((j - 1.85) / 3.0) * (1.0 - 0.45 * ease((j - 10.0) / 8.0))
                for width, lift, shift, value in [(3.0, 6.0, 0.003, 0.95), (10.0, 8.5, 0.019, 1.14)]:
                    q = p + np.stack([sn * width, lapel * lift, cs * width], 1) * lapel[:, None]
                    q += (
                        (0.08 + 0.07 * (width > 4))
                        * (1.0 - lapel)[:, None]
                        * (A(LANDMARKS[0])[j] * np.stack([side, 1 + 0 * side, 1 + 0 * side], 1) - p)
                    )
                    fold = coat.add(
                        q, u + shift * side * lapel, v - shift * 0.25, a, b - 0.003 * width, tint * value, blend
                    )
                    coat.link(last, fold)
                    last = fold

        # Split the wide yoke into two arms and the trunk. All three live
        # in one indexed mesh and share both edges of each armpit.
        inner = {}
        for s in [-1, 1]:
            # Reserve the moving vertices. Fit them to the live arms in Coat.draw().
            inner[s] = coat.add([O], [0.5 + s * 0.483], [0.42], [0.5 + s * 0.2], [0.752], [0.45], 1.0)
            opening = np.r_[last[s * np.arange(6, 15)], inner[s]]
            a = 0.5 - s * (np.arange(10) - 1) * 0.1
            loop = opening
            rings = []
            vs = _sleeve_sections()[-1]
            for v in (0.691, *vs[1:]):
                new = coat.add(np.zeros((10, 3)), 0.5 + a * 0, a * 0, a, v, 0.0, 1.0)
                coat.link(loop, new, s < 0)
                rings.append(new)
                loop = new
            coat.sleeves[s] = opening, A(rings)

        # Trunk beneath the arms.
        loop = np.r_[last[:7], inner[1], last[14:29], inner[-1], last[36:]]
        k = np.arange(len(loop))
        j = np.minimum(k, len(loop) - k)
        side = np.where(k < len(loop) // 2, 1, -1)
        angle = np.take(np.radians([0, 8, 16, 24, 33, 43, 55, 71, 92, 111, 124, 137, 148, 159, 170, 180]), j)
        for y, w, d, z, v, tint in [
            (-137, 180, 140, -12, 0.301, 0.79),
            (-186, 194, 138, -33, 0.16, 0.61),
            (-245, 196, 135, -61, 0.04, 0.55),
            (-460, 180, 132, -190, 0.01, 0.43),
        ]:
            p = np.stack([w * side * np.sin(angle), y + np.sin(5 * angle) * 2, z + d * np.cos(angle)], axis=1)
            # Fit the bottom of the coat around the animated hip line. The
            # front bunches above the thigh on sitting while the tails hang.
            if not rail:
                khem = ease((-y - 91) / 369)
                front = ease((np.cos(angle) + 0.48) / 1.21)
                seam = np.stack(
                    [
                        0.199 * side * np.sin(angle),
                        0.007 + front * (0.026 + 0.113 * seated) + 0.004 * np.cos(5 * angle),
                        0.059 + 0.145 * np.cos(angle),
                    ],
                    axis=1,
                )
                coat.seam = seam
                coat.rest = np.stack(
                    [180 * side * np.sin(angle), -460 + np.sin(5 * angle) * 2, 132 * np.cos(angle)], axis=1
                )
                p[:, 2] -= z
                lift = 14 * seated * khem * (1 - khem) * np.sin(9 * angle)
                tint += 0.49 * khem
                if y == -460:
                    v = -0.64
            u = 0.5 + side * np.minimum(0.488, 0.56 * np.sin(np.minimum(angle, pi / 2)))
            shade = tint * (1 - 0.32 * np.sin(angle) ** 4)
            new = coat.add(p, u, 0 * u + v, 0.5 - side * (j - 7) * 0.1, v, shade, ease((j - 5.5) / 2.0))
            coat.link(loop, new)
            if not rail:
                coat.hem.append((new, khem, lift))
            loop = new
        coat.geometry = A(coat.geometry)
        coat.weave = A(coat.weave)
        coat.faces = A(coat.faces)
        coat.print_uv = A(coat.print_uv)
        coat.blend = A(coat.blend)
        return coat

    def seated(self, m, a):
        """Reuse only the last lower-body mesh for this cast and identical seat and leg transforms."""
        P, R = a["P"], a["R"]
        transforms = [m.rot, m.pos, P["root"], R["root"]]
        for _, side in SIDES:
            transforms.extend(P[bone + "." + side] for bone in ("upperleg01", "lowerleg01", "foot"))
            transforms.append(R["foot." + side])
        # The cast and costume live together. A new cast starts with an empty cache.
        key = (a["seat_key"], *(v.tobytes() for v in transforms))
        if key != getattr(self, "_seat", None):
            batch = Mesh()
            batch.pos, batch.rot = m.pos, m.rot
            self.lower(batch, a)
            self._legs = batch.pack()
            self._seat = key
        for name, vertices in self._legs.items():
            m.batches[name].append(vertices)

    def lower(self, m, a):
        P, R = a["P"], a["R"]
        d = self.design
        tex = d["maps"]["legs"]
        # Seat panel reaches across both hips. The upper edge is tucked under
        # the coat in both standing and sitting poses.
        with m.at(P["root"], R["root"]):
            m.lathe(
                [0, 0, 0.056],
                [(-0.097, 0.093, 0.069), (-0.035, 0.176, 0.125), (0.054, 0.177, 0.125), (0.145, 0.157, 0.102)],
                d["seat"], tex, 12, 0.58, 8, tile=d["seat_tile"], power=0.83,
            )
        theta = np.arange(10) * 2 * pi / 10
        for s, side in SIDES:
            hip, knee, ankle = [P[n + "." + side] for n in ("upperleg01", "lowerleg01", "foot")]
            U, L = norm(hip - knee), norm(knee - ankle)
            belt = hip + R["root"] @ [-0.026 * s, 0.071, 0.003]
            rings, shade = [], []
            for c, axis, w, dd, value in [
                (ankle + 0.005 * Y, Y, 0.071, 0.079, 0.56),
                (ankle + 0.033 * Y, Y, 0.077, 0.081, 0.98),
                (mix(ankle, knee, 0.54), L, 0.073, 0.082, 0.93),
                (mix(ankle, knee, 0.88), L, 0.072, 0.077, 0.83),
                (knee, norm(U + L), 0.076, 0.091, 1.04),
                (mix(knee, hip, 0.22), U, 0.085, 0.097, 0.96),
                (mix(knee, hip, 0.69), U, 0.096, 0.109, 1.05),
                (hip - 0.014 * s * X, norm(U + Y), 0.103, 0.121, 0.81),
                (belt, Y, 0.087, 0.104, 0.55),
            ]:
                x = norm(X - axis * axis[0])
                z = cross3(x, axis)
                q = c + np.outer(w * np.sin(theta), x) + np.outer(dd * np.cos(theta), z)
                q += np.outer(0.006 * np.cos(theta * 3 + len(rings)), axis)
                if "cushion" in a:
                    a["cushion"](q)
                rings.append(q)
                shade.extend(value * (0.91 + 0.1 * np.cos(theta) - 0.13 * np.cos(2 * theta + 0.47 * len(rings))))
            m.rings(A(rings), A(shade)[:, None] * col(d["legs"]), tex, 0.62, 8, tile=d["legs_tile"])
            with m.at(ankle, R["foot." + side]):
                self.shoe(m, theta, s)

    def shoe(self, m, theta, s):
        # The lower two rows form a slab sole. Offset the toe box in front
        # of the ankle and darken the welt below the leather upper.
        x, z = np.sin(theta), np.cos(theta)
        z = np.sign(z) * abs(z) ** 0.68
        x = np.sign(x) * abs(x) ** 0.76
        rows, colors = [], []
        shape = [
            (-0.092, 0, 0, 0, 0.067), (-0.092, 0, 0.061, 0.142, 0.067), (-0.068, 0, 0.062, 0.141, 0.067),
            (-0.061, 0, 0.060, 0.139, 0.067), (-0.03, -0.013, 0.057, 0.133, 0.067), (0.007, -0.021, 0.053, 0.085, 0.019),
            (0.053, 0, 0.045, 0.056, -0.004), (0.053, 0, 0, 0, 0),
        ]
        for (y, h, w, dd, offset), base in zip(shape, self.design["shoes"]):
            rows.append(np.stack([w * (x * (1 + 0.14 * z) - s * 0.05 * z), y + h * z, dd * z + offset], axis=1))
            colors.extend(col(base) * (0.89 + 0.17 * z + 0.07 * x)[:, None])
        m.rings(A(rows), A(colors), self.design["maps"]["shoes"], 0.39, 8, tile=(0.4, 0.28))

    def draw(self, m, a):
        self.build(m, a)
        self.dress(m, a)
        return a
