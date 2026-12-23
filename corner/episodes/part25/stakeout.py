"""The stakeout: a narrow street of Episode 1's city at blue hour, the pink coupe parked at the
right kerb and the client's ground-floor window glowing across the road.

Street space is the coupe's own space: the car sits at the origin facing +Z and +X is its left,
Marv's door. The window's shadows are the trainer and the client, posed in window.py and
flattened onto the curtain along rays from the lamp inside the room.
"""
import numpy as np
from model import A, X, Y, Z, Mesh, rx, ry, rz, norm, mix
import pink_coupe as coupe
from pink_coupe import fittings
from pink_coupe.cabin import HIP
from ensemble import hands, perform
from motion import ease as e, pulse as bump
import marv_pistol
import street_life as life
import blocking as b
import props as things
import city

KERB_R, FACE_R = -1.25, -2.85          # Gus's side of the road
KERB_L, FACE_L = 4.45, 5.95            # Marv's side
DZ = -18.0                              # set to street along the road
END = 44.0 + DZ                         # the client's building closes the street here
Z0 = -95.0
PAVE = 0.15
WIN_W, WIN_H = 2.2, 1.8
# The client's facade: U runs to the right as seen from the car, N faces down the street.
U, N = A([-1.0, 0.0, 0.0]), A([0.0, 0.0, -1.0])
FRONT = A([b.WINDOW[0], 0.0, END])      # on the facade, under the window's centre
DOOR_S = 2.4                            # the client's door, right of the window
LAMP_IN = FRONT + 0.25 * U + 1.72 * Y - (b.CURTAIN_DEPTH + 3.2) * N
LAMPS = [A([FACE_R + 0.42, 4.25, 4.2]), A([FACE_L - 0.42, 4.25, 5.0]),
         A([FACE_L - 0.42, 4.25, 18.5]), A([FACE_R + 0.42, 4.25, -14.0])]
PORCH = FRONT + DOOR_S * U + 2.78 * Y + 0.16 * N
PARKED = [(-0.2, -11.5, 2), (-0.2, -17.0, 0), (-0.2, -22.5, 5), (3.55, 13.0, 4), (-0.2, -28.0, 1)]
DASH_R = rx(-90)                       # the pistol on its side, muzzle +X toward Marv's door
GRIP = A([-0.062, 0.055, 0.0])         # the middle of the pistol's grip, its own space
GLASS = {"street", "shoulders", "front", "tight"}   # shots that look in through the coupe's glass
INSIDE = {"window", "dash"}


# ---------------------------------------------------------------- the street, built once
def floor(m, x0, x1, z0, z1, y, c, tex, metres, tag):
    uv = A([[z0, x0], [z1, x0], [z1, x1], [z0, x1]]) / metres
    m.quad([[x0, y, z0], [x0, y, z1], [x1, y, z1], [x1, y, z0]], c, tex, uv=uv, spec=tag)


def at(s, y, d=0.0):
    """A point on the client's facade: s along it to the right, y up, d into the building."""
    return FRONT + s * U + y * Y - d * N


def face(m, pts, c, tex, uv, tag, facing):
    """A quad wound to face `facing`."""
    pts, uv = A(pts, dtype=float), A(uv, dtype=float)
    if np.cross(pts[1] - pts[0], pts[3] - pts[0]) @ facing < 0:
        pts, uv = pts[[0, 3, 2, 1]], uv[[0, 3, 2, 1]]
    m.quad(pts, c, tex, uv=uv, spec=tag)


def facade(m, s0, s1, y0, y1, holes, c, tex, metres, tag, d=0.0):
    """Wall on the client's facade between s0..s1 and y0..y1, with holes (sa, sb, ya, yb)."""
    cuts = sorted({s0, s1, *[h[0] for h in holes], *[h[1] for h in holes]})
    for sa, sb in zip(cuts, cuts[1:]):
        if sb - sa < 1e-6:
            continue
        spans = [(y0, y1)]
        for ha, hb, ya, yb in holes:
            if ha <= sa and sb <= hb:
                spans = [q for lo, hi in spans for q in ((lo, min(hi, ya)), (max(lo, yb), hi)) if q[1] - q[0] > 1e-6]
        for ya, yb in spans:
            face(m, [at(sa, ya, d), at(sb, ya, d), at(sb, yb, d), at(sa, yb, d)], c, tex,
                 A([[sa, ya], [sb, ya], [sb, yb], [sa, yb]]) / metres, tag, N)


def slab(m, s, y, d, size, c, tex, tag, scale=1.0):
    """A box on the client's facade: centre (s, y, d), size along (U, Y, N)."""
    m.box(at(s, y, d), [size[0], size[1], size[2]], c, tex, scale=scale, spec=tag)


def client_building(m, seed=26):
    """The building that closes the street: four floors over the client's ground floor."""
    rng = np.random.default_rng(seed)
    ya, yb = b.WINDOW[1] - WIN_H / 2, b.WINDOW[1] + WIN_H / 2
    sa, sb = -WIN_W / 2, WIN_W / 2
    facade(m, -9.6, 10.6, 0.0, 15.2, [(sa, sb, ya, yb)], "f6dccd", "city_stucco_pink", 2.4, -41)
    slab(m, 0.5, 15.3, -0.12, (20.4, 0.32, 0.34), "e9dccb", "city_pavement", -45, 1 / 1.5)
    slab(m, 0.5, 3.45, -0.05, (20.4, 0.16, 0.12), "e9dccb", "city_pavement", -45, 1 / 1.5)
    slab(m, 0.5, 0.25, -0.03, (20.4, 0.5, 0.06), "a8a096", "city_pavement", -45, 1 / 1.5)
    # Upper windows, some lit; plain shuttered windows beside the client's on the ground floor.
    for y in (5.0, 8.0, 11.0, 13.8):
        for s in np.arange(-8.4, 9.7, 2.4):
            lit = rng.random() < 0.35
            face(m, [at(s - 0.55, y - 0.85, -0.012), at(s + 0.55, y - 0.85, -0.012), at(s + 0.55, y + 0.85, -0.012),
                     at(s - 0.55, y + 0.85, -0.012)], "ffffff", "city_window_upper", [[0, 0], [1, 0], [1, 1], [0, 1]],
                 -40 if lit else -42, N)
            slab(m, s, y - 0.9, -0.05, (1.3, 0.08, 0.12), "e9dccb", "city_pavement", -45, 1 / 1.5)
    for s in (-4.6, -7.6, 5.2, 8.2):
        face(m, [at(s - 0.55, 0.75, -0.012), at(s + 0.55, 0.75, -0.012), at(s + 0.55, 2.45, -0.012),
                 at(s - 0.55, 2.45, -0.012)], "ffffff", "city_window_upper", [[0, 0], [1, 0], [1, 1], [0, 1]], -42, N)
        for k in (-1, 1):
            slab(m, s + k * 0.86, 1.6, -0.03, (0.58, 1.8, 0.04), "3d5b55", "plaster", -45)
    # The client's window: reveals, sill, a white frame, and the sheer curtain (tag -48).
    for s in (sa, sb):
        face(m, [at(s, ya, 0), at(s, ya, 0.2), at(s, yb, 0.2), at(s, yb, 0)], "e8dccb", "city_stucco_pink",
             [[0, 0], [0.1, 0], [0.1, 0.8], [0, 0.8]], -41, U * (1 if s < 0 else -1))
    face(m, [at(sa, yb, 0), at(sb, yb, 0), at(sb, yb, 0.2), at(sa, yb, 0.2)], "e8dccb", "city_stucco_pink",
         [[0, 0], [1, 0], [1, 0.1], [0, 0.1]], -41, -Y)
    slab(m, 0.0, ya - 0.035, -0.02, (WIN_W + 0.16, 0.07, 0.3), "ddd6ca", "city_pavement", -45, 1 / 1.5)
    white = "eee8dc"
    for s in (sa + 0.035, sb - 0.035):
        slab(m, s, b.WINDOW[1], 0.1, (0.07, WIN_H, 0.06), white, "plaster", -45)
    for y in (ya + 0.035, yb - 0.035, yb - 0.44):
        slab(m, 0.0, y, 0.1, (WIN_W, 0.07, 0.06), white, "plaster", -45)
    slab(m, 0.0, b.WINDOW[1] - 0.2, 0.1, (0.055, WIN_H - 0.48, 0.06), white, "plaster", -45)
    face(m, [at(sa, ya, b.CURTAIN_DEPTH), at(sb, ya, b.CURTAIN_DEPTH), at(sb, yb, b.CURTAIN_DEPTH),
             at(sa, yb, b.CURTAIN_DEPTH)], "ffffff", "cloth", [[0, 0], [1, 0], [1, 1], [0, 1]], -48, N)
    # The client's door in a stone surround, its step, the lantern over it, the number, a bay tree.
    d = DOOR_S
    slab(m, d, (PAVE + 2.42) / 2 + 0.075, -0.025, (1.04, 2.42 - PAVE - 0.15, 0.04), "f4efe8", "city_door", -43,
         1 / 2.2)
    for k in (-1, 1):
        slab(m, d + k * 0.58, 1.32, -0.03, (0.12, 2.35, 0.06), "ddd6ca", "city_pavement", -45, 1 / 1.5)
    slab(m, d, 2.53, -0.035, (1.3, 0.12, 0.07), "ddd6ca", "city_pavement", -45, 1 / 1.5)
    slab(m, d, PAVE + 0.075, -0.16, (1.34, 0.15, 0.32), "cfc8bd", "city_pavement", -45, 1 / 1.5)
    m.tube([at(d, 2.9, 0), at(d, 2.9, -0.16), PORCH + 0.12 * Y], 0.012, "1b1b22", "metal", spec=-47)
    m.box(PORCH, [0.13, 0.2, 0.13], "2a2a33", "metal", spec=-47)
    m.box(PORCH, [0.145, 0.15, 0.1], "ffe1ad", "plaster", spec=-40)
    slab(m, d + 0.82, 2.06, -0.012, (0.19, 0.15, 0.02), "1d3f78", "plaster", -45)
    pot = at(1.45, PAVE, -0.35)
    m.lathe(pot, [(0, 0.17), (0.38, 0.21), (0.4, 0.22), (0.4, 0)], "8f4b31", "plaster", sides=10, spec=-45)
    m.ball(pot + [0, 0.78, 0], (0.26, 0.34, 0.26), "2f4a2c", "grain", sides=8, spec=-45)
    for s, colour in ((3.75, "2f4a3a"), (4.45, "3b3f4a")):
        bin_(m, at(s, PAVE, -0.5), colour)


def lantern(m, at_, side):
    """A wall lantern on an iron bracket. side is the direction from the wall to the street (+-X)."""
    wall_x = at_[0] - side * 0.42
    m.tube([[wall_x, at_[1] + 0.2, at_[2]], [at_[0], at_[1] + 0.2, at_[2]], [at_[0], at_[1] + 0.12, at_[2]]], 0.018,
           "17171d", "metal", spec=-47)
    m.box(at_ + [0, 0.08, 0], [0.24, 0.05, 0.24], "17171d", "metal", spec=-47)
    m.box(at_ - [0, 0.06, 0], [0.18, 0.24, 0.18], "ffd59a", "plaster", spec=-40)


def bin_(m, at_, colour):
    m.box(at_ + [0, 0.48, 0], [0.58, 0.9, 0.7], colour, "plaster", spec=-45)
    m.box(at_ + [0, 0.95, -0.02], [0.62, 0.05, 0.76], colour, "plaster", spec=-45)
    for s in (-1, 1):
        m.tube([at_ + [s * 0.24, 0.1, -0.3], at_ + [s * 0.3, 0.1, -0.3]], 0.1, "1c1c22", "metal", 10, spec=-47)


def parked(i):
    """A painted extra car with nobody at the wheel."""
    pack = life.vehicle("car", i)
    out = {}
    for name, v in pack.items():
        tri = v.reshape(-1, 3, 12)
        c = tri[:, :, :3].mean(1)
        driver = (c[:, 0] > 0.1) & (c[:, 0] < 0.66) & (c[:, 1] > 0.46) & (c[:, 1] < 1.3) & \
                 (np.abs(c[:, 2] - 1.255) < 0.3)
        out[name] = tri[~driver].reshape(-1, 12)
    return out


def street_set():
    """Everything that stands still: ground, the city both sides, the client's building, lamps, cars."""
    m = Mesh()
    floor(m, KERB_R, KERB_L, Z0, END - 1.6, 0.0, "c9cbd4", "city_asphalt", 3.0, -46)
    floor(m, FACE_R - 0.2, KERB_R - 0.16, Z0, END, PAVE, "e9e8ea", "city_pavement", 1.5, -45)
    floor(m, KERB_L + 0.16, FACE_L + 0.2, Z0, END, PAVE, "e9e8ea", "city_pavement", 1.5, -45)
    floor(m, KERB_R - 0.16, KERB_L + 0.16, END - 1.44, END, PAVE, "e9e8ea", "city_pavement", 1.5, -45)
    for x in (KERB_R - 0.08, KERB_L + 0.08):
        m.box([x, PAVE / 2, (Z0 + END - 1.6) / 2], [0.16, PAVE, END - 1.6 - Z0], "d8d6d4", "city_kerb", scale=1.0,
              spec=-45)
    m.box([(KERB_R + KERB_L) / 2, PAVE / 2, END - 1.52], [KERB_L - KERB_R + 0.32, PAVE, 0.16], "d8d6d4", "city_kerb",
          scale=1.0, spec=-45)
    client_building(m)
    for at_ in LAMPS:
        lantern(m, at_, 1 if at_[0] < 1 else -1)
    bin_(m, A([FACE_R + 0.45, PAVE, -6.2]), "2f4a3a")
    for x, z, i in PARKED:
        life.place(m, parked(i), A([x, 0.0, z]))
    out = m.pack()
    east = city.block([4.5, -1, Z0 - DZ], [14, 40, END - DZ - 0.6], [FACE_L - 7.0, 0, DZ])
    west = city.block([-14, -1, Z0 - DZ], [-4.5, 40, END - DZ - 0.6], [FACE_R + 7.0, 0, DZ], lit=0.34, seed=52)
    for part in (east, west):
        for name, v in part.items():
            out[name] = np.concatenate([out[name], v]) if name in out else v
    return {name: v for name, v in out.items() if len(v)}


def sky():
    m = Mesh()
    m.ball([0, 0, -8], (96, 96, 96), "ffffff", "grain", sides=24, spec=-39)
    return m.pack()


def stage(scope, fixed):
    city.textures(scope)
    fixed["street"] = scope.upload(street_set()) + scope.upload(sky())
    return fixed


# ---------------------------------------------------------------- the riders
def seat_values(c, driver):
    x, y, z = HIP if driver else HIP * A([-1, 1, 1])
    values = {name: float(c[name]) for name in perform.COLUMNS}
    values.update(x=x, y=y, z=z, bx=-13.0 + c["bx"], by=0.0, bz=0.0, hips=0.0, walk=0.0, step=0.0,
                  lx=x + 0.2, rx=x - 0.2, ly=0.74, ry=0.74, lz=0.13, rz=0.13, seat=1.0)
    return values


def pose(k, row, f, events):
    c = dict(zip(b.COLUMNS, row))
    driver = k == "M"
    m = b.marks(events)
    values = seat_values(c, driver)
    if driver:
        values["bx"] += 21.0 * weights(f, m)["lean"]
    p = hands.body(values, f)
    p = fittings.in_car(p, driver=driver)
    if driver:
        marv_hands(p, c, f, m)
    p["c"] = c
    p["frame"] = f
    return p


def gun_from_hand(p):
    fwd, palm = hands.hand_axes(p, "R")
    thumb = norm(np.cross(fwd, palm))
    R = np.column_stack((fwd, thumb, -palm))
    at = hands.grip(p, "R") + 0.016 * palm - R @ GRIP
    return at, R


def dash_grip():
    return b.DASH_GUN + DASH_R @ GRIP


def weights(f, m):
    """How far the right hand has gone into each move; the left palm's rise."""
    w = {}
    w["inside"] = e(f, m["jacket"], m["jacket"] + 10) * (1 - e(f, m["gun"], m["gun"] + 8))
    w["dash"] = e(f, m["gun"] + 6, m["clack"]) * (1 - e(f, m["clack"] + 2, m["back"]))
    w["drawn"] = e(f, m["gun"], m["gun"] + 8) * (1 - w["dash"]) * (1 - e(f, m["clack"], m["clack"] + 2))
    w["again"] = e(f, m["clack"] + 2, m["back"]) * (1 - e(f, m["bottle"], m["bottle"] + 9))
    w["shaking"] = e(f, m["pflick"] + 2, m["pshake"] - 3)
    w["held"] = e(f, m["bottle"], m["bottle"] + 9) * (1 - w["shaking"])
    w["palm"] = e(f, m["pflick"] - 8, m["pflick"] + 2)
    w["lean"] = e(f, m["gun"] + 4, m["clack"] - 3) * (1 - e(f, m["clack"] + 1, m["back"] - 2))
    w["tip"] = e(f, m["pshake"] - 5, m["pshake"])
    return w


def marv_hands(p, c, f, m):
    """The right hand: wheel, into the jacket, the pistol to the dash, back for the bottle, the cap
    and one shake over the left palm, which leaves the wheel for it."""
    S, C = p["S"], p["C"]
    w = weights(f, m)
    inside = hands.spec(S + C @ [0.03, -0.06, 0.13], C @ [-0.7, -1, -0.1], C @ norm(A([1, 0.25, -0.35])),
                        C @ [0.05, -0.1, -1], "hold")
    drawn = hands.spec(S + C @ [-0.03, -0.12, 0.33], C @ [-0.8, -1, -0.2], C @ norm(A([0.85, -0.3, 0.45])),
                       C @ norm(A([0.1, -0.3, -1])), "hold")
    fwd_d = A([1.0, 0.0, 0.0])
    thumb_d = DASH_R @ Y
    palm_d = norm(np.cross(thumb_d, fwd_d))
    at_dash = hands.touching("R", dash_grip() + 0.02 * Y, A([-0.5, -1, -0.3]), fwd_d, palm_d, "hold", "palm")
    held = hands.spec(S + C @ [-0.04, 0.0, 0.34], C @ [-0.8, -1, -0.3], C @ norm(A([0.35, 0.05, 1])),
                      C @ [1, 0.05, 0.1], "hold")
    # Over the left palm, which waits beside the wheel on his door side at chest height.
    cup_at = S + C @ [0.18, -0.12, 0.38]
    tip = w["tip"]
    lift = 0.03 * np.sin(np.pi * bump(f, m["pshake"] + 2, 2.0))
    fwd_o = C @ norm(A([0.55, -0.1, 0.8]))
    thumb_o = norm(mix(C @ A([0.0, 1.0, 0.0]), C @ A([0.0, -1.0, 0.0]), tip) + C @ A([0.25 * np.sin(np.pi * tip), 0, 0]))
    thumb_o = norm(thumb_o - (thumb_o @ fwd_o) * fwd_o)
    palm_o = norm(np.cross(thumb_o, fwd_o))
    over = hands.touching("R", cup_at + C @ A([0.0, 0.11 + lift, 0.0]), C @ A([-0.6, -1, -0.5]), fwd_o, palm_o,
                          "hold", "palm")
    base = hands.spec(p["P"]["wrist.R"], C @ [-0.4, -1, -0.4], *hands.hand_axes(p, "R"), "wheel")
    arms = {"R": hands.blend(base, (w["inside"], inside, [0.0, 0.04, 0.06]), (w["drawn"], drawn),
                             (w["dash"], at_dash, [0.0, 0.13, 0.0]), (w["again"], inside, [0.0, 0.05, 0.0]),
                             (w["held"], held), (w["shaking"], over))}
    if w["palm"] > 0:
        cup = hands.touching("L", cup_at, C @ [0.7, -1, -0.3], C @ norm(A([-0.3, 0.05, 1])), C @ [0.05, 1, 0.1],
                             "cup", "palm")
        base_l = hands.spec(p["P"]["wrist.L"], C @ [0.4, -1, -0.4], *hands.hand_axes(p, "L"), "wheel")
        arms["L"] = hands.blend(base_l, (w["palm"], cup, [0.0, 0.05, -0.03]))
    hands.repose(p, arms)


# ---------------------------------------------------------------- per-frame props
def pistol_frame(p, f, m):
    if f < m["gun"] + 1:
        return None
    if f >= m["clack"]:
        return b.DASH_GUN, DASH_R
    at, R = gun_from_hand(p)
    w = e(f, m["clack"] - 7, m["clack"])
    if w > 0:
        from scipy.spatial.transform import Rotation, Slerp
        rots = Rotation.from_matrix([R, DASH_R])
        R = Slerp([0, 1], rots)([w]).as_matrix()[0]
        at = mix(at, b.DASH_GUN, w)
    return at, R


def bottle_frame(p, f, m):
    c = p["c"]
    if f < m["bottle"] + 1:
        return None
    fwd, palm = hands.hand_axes(p, "R")
    up = norm(np.cross(fwd, palm))
    at = hands.grip(p, "R") + 0.012 * palm - 0.012 * up
    z = norm(palm - (palm @ up) * up)
    R = np.column_stack((np.cross(up, z), up, z))
    return at, R, c["pcap"]


def props(mesh, f, events, poses, shot):
    m = b.marks(events)
    pm = poses.get("M")
    if pm is not None:
        gun = pistol_frame(pm, f, m)
        if gun:
            take = Mesh()
            with take.at(*gun):
                marv_pistol.draw(take, 0, marv_pistol.PROP)
            for name, v in take.pack().items():
                v = v.copy()
                v[:, 11] = -50
                mesh.batches[name].append(v)
        bot = bottle_frame(pm, f, m)
        if bot:
            things.bottle(mesh, *bot)
    walkers(mesh, f, m)
    return mesh



def walked(i, t, period):
    """How far street_life.walker(i) has gone after t frames."""
    return (0.935 + 0.034 * (i % 5)) * (1.14 + 0.097 * (i % 4)) * t / period


def walkers(mesh, f, m):
    """The dog walker on the client's pavement and two figures further off."""
    t = f - m["street"] + 40
    start = A([FACE_L - 0.95, PAVE, 22.0])
    life.walker(mesh, 7, t, start, 180.0, period=30.0)
    body = start + ry(180) @ A([0.0, 0.0, walked(7, t, 30.0)])
    dog(mesh, body + A([-0.45, 0.0, -0.75]), 180.0, t)
    hand = body + A([-0.2, 0.84, -0.12])
    collar = body + A([-0.45, 0.43, -1.04])
    mesh.tube([hand, (hand + collar) / 2 - A([0, 0.1, 0]), collar], 0.006, "8c2a22", "grain", 5, spec=-18)
    life.walker(mesh, 21, f - m["street"] + 400, A([FACE_R + 0.8, PAVE, -60.0]), 180.0, period=33.0)
    life.walker(mesh, 33, 0, A([FACE_R + 0.6, PAVE, 21.0]), 120.0, still=True)


def dog(m, at, heading, t):
    """A low-poly painted terrier trotting along."""
    with m.at(at, ry(heading)):
        bob = 0.012 * np.sin(t * 2 * np.pi / 7.5)
        fur, dark = "8a5a34", "3b2618"
        m.ball([0, 0.36 + bob, 0], (0.12, 0.12, 0.26), fur, "grain", sides=8, spec=-18)
        m.ball([0, 0.5 + bob, 0.29], (0.085, 0.09, 0.1), fur, "grain", sides=8, spec=-18)
        m.box([0, 0.475 + bob, 0.39], [0.075, 0.065, 0.11], fur, "grain", spec=-18)
        m.box([0, 0.49 + bob, 0.45], [0.03, 0.03, 0.02], dark, "grain", spec=-18)
        for s in (-1, 1):
            m.box([s * 0.05, 0.6 + bob, 0.27], [0.03, 0.07, 0.045], dark, "grain", spec=-18)
        m.tube([[0, 0.42 + bob, -0.24], [0, 0.55 + bob, -0.33]], 0.022, fur, "grain", 5, spec=-18)
        for i, (sx, sz) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
            swing = 0.09 * np.sin(t * 2 * np.pi / 7.5 + (np.pi if (sx > 0) == (sz > 0) else 0))
            hip = A([sx * 0.065, 0.32 + bob, sz * 0.17])
            m.tube([hip, A([sx * 0.065, 0.02, sz * 0.17 + swing])], 0.028, fur, "grain", 5, spec=-18)


# ---------------------------------------------------------------- the window's shadows
def shadow(pack, depth):
    """Flatten a figure onto the curtain along rays from the lamp inside the room (tag -49)."""
    plane = FRONT[2] + b.CURTAIN_DEPTH - 0.004 - 0.001 * depth
    parts = []
    for v in pack.values():
        v = v.copy()
        p = v[:, :3].astype(float)
        dz = np.minimum(LAMP_IN[2] - p[:, 2], 1e3)
        dz = np.maximum(dz, 1e-3)
        t = (LAMP_IN[2] - plane) / dz
        v[:, :3] = LAMP_IN + (p - LAMP_IN) * t[:, None]
        v[:, 3:6] = N
        v[:, 11] = -49
        parts.append(v)
    return {"grain": np.concatenate(parts)}


# ---------------------------------------------------------------- details carried by the riders
def marv_details(m, p):
    fittings.belt(m, p, 1)


def gus_details(m, p):
    if "coat" in p and "chest_faces" in p:
        fittings.belt(m, p, -1)


# ---------------------------------------------------------------- cameras
def camera(f, shot):
    t = f - shot["start"]
    u = t / max(1, shot["duration"])
    k = shot["id"]
    win = b.WINDOW
    if k == "street":
        return [1.6, 5.4 - 0.8 * u, -8.5 + 0.9 * u], [1.0, 1.4, 10.0], 50
    if k == "shoulders":
        return [-0.32, 1.02, -5.4 + 0.5 * u], [1.6, 1.42, END], 17 - 0.6 * u
    if k == "window":
        return [0.37, 1.15, -0.12], list(b.WINDOW + A([0.0, -0.05, 0.0])), 8.6 - 0.5 * u
    if k == "front":
        return [0.3, 1.72, 2.0 - 0.08 * u], [0.05, 0.98, -0.15], 46
    if k == "tight":
        # From Gus's side of the bonnet: Gus near and deadpan, Marv beyond him at the wheel.
        return [-1.25 + 0.08 * u, 1.55 - 0.02 * u, 2.35 - 0.12 * u], [-0.02, 1.12, -0.1], 36
    if k == "dash":
        return [0.62, 1.2, 0.0], [0.12, 0.95, 0.66], 42
    raise KeyError(k)


# ---------------------------------------------------------------- light and the draw
def lights(f, shot, events):
    values = dict(place=2, flicker=0.0, windowGlow=1.0, windowPos=tuple(at(0.0, b.WINDOW[1], b.CURTAIN_DEPTH)),
                  carPos=(0.0, 0.0, 0.0), carInv=tuple(np.eye(3).ravel()), stock=0.0, travel=0.0,
                  candleOn=0.0, hallOpen=0.0, coupeTransmission=0.0, porch=tuple(PORCH),
                  lampIn=tuple(LAMP_IN))
    for i, lamp in enumerate(LAMPS):
        values[f"lamp{i}"] = tuple(lamp - A([0, 0.1, 0]))
    return values


def car(controls, *, glass=True, mirror=True):
    """The coupe as coupe.layers(cast=""), optionally without the rear-view mirror, which sits right
    between the two men when the camera is behind the car."""
    if mirror:
        return coupe.layers(controls, cast="", glass=glass)
    m = Mesh()
    coupe.draw(m, controls, glass=glass, omit=("headliner",))
    head = Mesh()
    coupe.draw(head, controls, exterior=False, glass=glass, omit=tuple(n for n in coupe.RIG["parts"] if n != "headliner"))
    for name, v in head.pack().items():
        tri = v.reshape(-1, 3, 12)
        c = tri[:, :, :3].mean(1)
        keep = ~((np.abs(c[:, 0]) < 0.17) & (c[:, 1] > 1.14) & (c[:, 1] < 1.37) & (c[:, 2] > 0.12) & (c[:, 2] < 0.34))
        m.batches[name].append(tri[keep].reshape(-1, 12))
    return [{"mesh": m.pack(), "uniforms": {"cabin": 0, "coupeTransmission": 0.0}}]


def draw(scope, fixed, f, shot, events, layers, lens, *, readback=None):
    values = lights(f, shot, events)
    key = shot["id"]
    scene = [dict(draws=fixed["street"], uniforms=dict(cabin=0))] + list(layers)
    controls = coupe.Controls()
    mirror = key != "shoulders"
    if key in GLASS:
        return glass(scope, lens, controls, scene, values, readback, mirror)
    return scope.render(scene + car(controls, glass=key not in INSIDE, mirror=mirror), lens, values,
                        clear=(0.1, 0.13, 0.25), readback=readback)


def glass(scope, lens, controls, scene, values, readback, mirror=True):
    """Two passes, as Part 18: the lit cabin first, then the painted glazing over it."""
    if not hasattr(scope, "_coupe_frame"):
        tex = scope.ctx.texture((scope.w, scope.h), 4, dtype="f2")
        scope._coupe_frame = scope.ctx.framebuffer([tex])
        scope.atlas["coupe_interior"] = tex
    first = car(controls, glass=False, mirror=mirror)
    scope.render(scene + first, lens, values, clear=(0.1, 0.13, 0.25))
    scope.ctx.copy_framebuffer(scope._coupe_frame, scope.out)
    shell = car(controls, mirror=mirror)[0]
    shell["uniforms"]["coupeTransmission"] = 0.95
    shell["bind"] = {"coupeView": "coupe_interior"}
    return scope.render(scene + [shell], lens, values, clear=(0.1, 0.13, 0.25), readback=readback)
