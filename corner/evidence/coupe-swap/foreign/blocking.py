"""blocking.py - the film's blocking, solved once, and written as per-frame data.

One source for the render (edit.tsx) and the measurement (kit/gate.py): `blocking.json` holds,
for every one of the 900 frames, the active shot, the camera position and target, and the world
position of the hero, the car, the driver and every background pedestrian.

The plan is work/ref/top-downview.png: the camera sits in the cross street at the SW of the
crossing, looking north-east at the chamfered corner.  The car arrives southbound down the main
street and parks at the west kerb just north of the crossing; the man leaves the corner shop
and walks to the car's road-side door.

Coordinates are raea's: x right, y up, +z toward the audience.  The street is modelled in
sculta (x lateral, y north, z up), and sculta (x, y, z) -> raea (x, z, -y).  So north is -z.

usage: python3 kit/blocking.py [--json PATH]
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))

FPS = 30
WALK_FRAMES = 22.0               # A.WALK["cycle"]: one stride, 0.500 m at 1.364 m/s
# the walk leg takes as long as the clip walks it: PATH's length at 1.364 m/s
# (the old 4.3 s typed for a 4.9 m route; the route measures 3.73 m)
WALK_T = 12.857               # route 8.22 m at the clip 0.682 m/s
# shot 2's beats, s: wait 0.7 | walk | hand out 0.35 | door open +0.2 | sit 2.0 |
# door shut +0.4 | shot ends at 13.0
T_HAND, T_OPEN, T_SIT, T_SHUT = 13.56, 13.91, 14.11, 16.11
T_SHUT_END = T_SHUT + 0.4
SHOT_DEF = [("arrival", 0, 330, 22.0), ("walk", 330, 540, 30.0), ("departure", 870, 300, 24.0)]
FRAMES = sum(d for (_, _, d, _) in SHOT_DEF)
SH2_START, SH3_START = 330, 870

# ---- from kit/street.py (sculta coords)
START = (-7.05, 69.02, 0.16)        # on the corner pavement, in front of the shop door
# D1: the walk has to be worth watching.  The corner shop's door is west of the pavement point,
# so he starts by the shopfront and walks EAST along the pavement to the kerb, then out and along
# the car: the route measures 6.03 m and the clip walks it in 6.03 / 0.682 = 8.8 s.
START_W = (-9.20, 68.20, 0.16)
CAR_PARK = (-3.30, 72.00)           # car centre, west lane, facing south
CAR_L, CAR_W, CAR_H = 4.50, 1.90, 1.40   # R2 (revised 02:00: roof 0.77 -> 1.40)

PATH = [
    (-9.200, 68.200, 0.16),
    (-8.400, 68.450, 0.16),
    (-7.600, 68.720, 0.16),
    (-7.050, 69.020, 0.16),
    (-6.300, 69.500, 0.16),
    (-5.550, 69.850, 0.16),
    (-5.148, 69.645, 0.08),          # the kerb corner, radius 1.2 m - one arc
    (-5.042, 69.785, 0.08),          # the kerb corner, radius 1.2 m - one arc
    (-4.957, 69.939, 0.08),          # the kerb corner, radius 1.2 m - one arc
    (-4.896, 70.104, 0.08),          # the kerb corner, radius 1.2 m - one arc
    (-4.859, 70.276, 0.08),          # the kerb corner, radius 1.2 m - one arc
    (-4.950, 70.450, 0.00),
    (-4.600, 70.950, 0.00),
    (-4.530, 71.450, 0.00),
    (-3.800, 71.550, 0.00),
    (-3.050, 71.580, 0.00),
    (-2.350, 71.550, 0.00),
]
SEAT_DX, SEAT_DZ = 0.73, -0.02      # the passenger seat in the car's frame (D2)
SEAT = (-2.226, 72.20, 0.0)         # the PASSENGER seat, behind CAR_PARK's own centre line (D2):
#                                     half the car's width (0.95) less the seated body's half-
#                                     width (0.90) = 0.05 inboard, i.e. raea x -3.30 + 1.074.  The
#                                     old (-2.95, 71.80) was 0.37 m inboard against a 2.27 m half-
#                                     length car and raea flagged it ("seat passes 0.14 m into car",
#                                     LookSeat 03:05).  y = 0: the walker's soles are on the road.


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def path_point(path, p):
    segs, total = [], 0.0
    for a, b in zip(path, path[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        segs.append((a, b, d))
        total += d
    s = max(0.0, min(1.0, p)) * total
    for a, b, d in segs:
        if s <= d or (a, b, d) == segs[-1]:
            k = 0.0 if d == 0 else s / d
            return (lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k))
        s -= d
    return path[-1]


def spline(pts, n=40):
    """a centripetal Catmull-Rom through pts: the route as a curve, so the step he walks and the
    bearing he faces come from one surface (a polyline's corners made the block turn early)."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            q = []
            for d in range(2):
                q.append(0.5 * ((2 * p1[d]) + (-p0[d] + p2[d]) * t +
                                (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * t2 +
                                (-p0[d] + 3 * p1[d] - 3 * p2[d] + p3[d]) * t3))
            out.append((q[0], q[1], p1[2]))
    out.append(pts[-1])
    return out


def path_point_linear(path, p):
    """a point at fraction p of a polyline's length (the spline is a dense polyline)."""
    segs, total = [], 0.0
    for a, b in zip(path, path[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        segs.append((a, b, d))
        total += d
    s_ = max(0.0, min(1.0, p)) * total
    for a, b, d in segs:
        if s_ <= d or (a, b, d) == segs[-1]:
            k = 0.0 if d == 0 else s_ / d
            return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2])
        s_ -= d
    return path[-1]


def path_len(path):
    """the route's length, straight-line sum, start to the last point."""
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path, path[1:]))


def heading_of(path, p):
    """the path tangent at p, as a raea yaw (atan2 of (dx, dz))."""
    a = path_point(path, max(0.0, p - 0.01))
    b = path_point(path, min(1.0, p + 0.01))
    return math.atan2(b[0] - a[0], -(b[1] - a[1]))


PATH_L = path_len(spline(PATH))    # the route he walks, m


def car_progress(t):
    """shot 1: 56.40 m from the north to the bay; starts at t 2.0 s, stops at 8.0 s."""
    t0, T, vmax, acc, dec = 2.0, 6.0, 12.0, 1.0, 1.6
    if t <= t0:
        return 0.0
    if t >= t0 + T:
        return 56.40
    x = t - t0
    if x < acc:
        return 0.5 * (vmax / acc) * x * x
    d = 0.5 * vmax * acc
    cruise = T - acc - dec
    if x < acc + cruise:
        return d + vmax * (x - acc)
    d += vmax * cruise
    y = x - acc - cruise
    return d + vmax * y - 0.5 * (vmax / dec) * y * y


def depart_state(t):
    """shot 3: straight south from the bay and away down the street.
    Returns (sculta y, heading yaw in raea).  south is yaw PI."""
    t0 = 0.7
    if t <= t0:
        return CAR_PARK[1], math.pi
    x = t - t0
    a, vmax = 2.2, 7.2
    if x < a:
        d = 0.5 * (vmax / a) * x * x
    else:
        d = 0.5 * vmax * a + vmax * (x - a)
    return CAR_PARK[1] - d, math.pi


def raea(x, y, zup):
    return (x, zup, -y)


# camera keys, raea coords
SHOT1 = (raea(-10.6, 49.0, 1.80), raea(-1.0, 80.0, 2.30))
# the camera follows the walk east along the pavement, then holds on the car.  (It used to be
# one fixed key: the 6 m route's start would have left frame before he reached the door.)
SHOT2_KEYS = [
    (0.0, raea(-4.92, 62.55, 1.60), raea(-7.20, 69.20, 1.10)),
    (4.5, raea(-4.92, 62.55, 1.60), raea(-5.20, 70.30, 1.10)),
    (9.5, raea(-4.92, 62.55, 1.60), raea(-4.90, 70.70, 1.12)),
    (13.0, raea(-4.96, 63.05, 1.61), raea(-4.88, 70.60, 1.15)),
]
SHOT3_CAM = raea(-11.2, 55.0, 1.72)

CROWD = [
    # name, glb, sculta x, y, z, yaw(rad), clip, walk m over the film
    ("rosa",  "rosa",  -8.90, 57.0, 0.16, 0.0, "Idle", None),
    ("lenny", "lenny", -5.45, 76.0, 0.16, 0.0, "Idle", None),
    ("carl",  "carl",   5.35, 64.0, 0.16, math.pi, "Walk", -7.0),
    ("wes",   "wes",    5.40, 82.0, 0.16, math.pi, "Idle", None),
    ("rosa2", "rosa",  -5.40, 92.0, 0.16, 0.0, "Walk", 5.0),
    ("carl2", "carl",   5.30, 122.0, 0.16, math.pi, "Idle", None),
]


def keyed(keys, t):
    if t <= keys[0][0]:
        return keys[0][1], keys[0][2]
    for (ta, ca, tb_), (tb, cb, tb2) in zip(keys, keys[1:]):
        if t <= tb:
            k = smooth((t - ta) / max(1e-6, tb - ta))
            return (tuple(lerp(ca[i], cb[i], k) for i in range(3)),
                    tuple(lerp(tb_[i], tb2[i], k) for i in range(3)))
    return keys[-1][1], keys[-1][2]


def build():
    shots = [{"name": n, "from": f, "dur": d, "lens": lens} for (n, f, d, lens) in SHOT_DEF]
    cam, car, man, driver, door = [], [], [], [], []
    crowd = {c[0]: [] for c in CROWD}

    for f in range(FRAMES):
        man_visible = True
        car_visible = True
        if f < SH2_START:
            si = 0
            t = f / FPS
            c, tg = SHOT1
            y = CAR_PARK[1] + (56.40 - car_progress(t))
            carpos = raea(CAR_PARK[0], y, 0.0)
            caryaw = math.pi
            manpos = raea(*START)
            manyaw = math.pi / 2
            clip = "Stand"
            drv = True               # D2: he is ALREADY in the car, from frame 0
            man_visible = False
            car_visible = f >= 66
            door_deg = 0.0
        elif f < SH3_START:
            si = 1
            t = (f - 330) / FPS
            c, tg = keyed(SHOT2_KEYS, t)
            carpos = raea(CAR_PARK[0], CAR_PARK[1], 0.0)
            caryaw = math.pi
            # ONE clip time, it: 0 while he waits on the pavement, t - 0.7 while he walks.
            it = max(0.0, t - 0.7)
            if t < 0.7:
                clip, pos = "Stand", PATH[0]
            elif t < 0.7 + WALK_T:
                clip = "Walk"
                pos = path_point_linear(ROUTE, (t - 0.7) / WALK_T)
            else:
                clip, pos = "Reach", PATH[-1]
            r0 = raea(*pos)
            ROUTE = spline(PATH)
            sit = 0.0
            if T_OPEN <= t < T_SIT:
                clip = "Reach"          # hand on the open door's frame
            if t >= T_SIT:
                # the sit, a 2.0 s move.  The old k = ((t-9.5)/1.2)**1.6 passed 1.0 at 10.7 s and
                # kept growing, so for the last two seconds of shot 2 he was flung 5.5 m past the
                # seat and shot 3 snapped him back.  Clamped.
                clip = "Drive"
                sit = min(1.0, ((t - T_SIT) / 2.0) ** 1.6)
            # the SEAT in raea, from the block itself: the car's +x (driver side) axis in
            # world is (cos yaw, 0, -sin yaw); the passenger sits 0.73 m along its negative
            ax, az = math.cos(caryaw), -math.sin(caryaw)
            sx = carpos[0] - SEAT_DX * ax
            sz = carpos[2] - SEAT_DX * az + SEAT_DZ
            m = (lerp(r0[0], sx, sit), lerp(r0[1], SEAT[2], sit), lerp(r0[2], sz, sit))
            # B5: he faces the way he is going, by construction: the heading is the bearing of
            # the step he is about to take, blended toward the seat at the very end.
            if t < T_HAND - 0.35:
                # his travel over the next 0.17 s (5 frames): what B5b measures
                # measured between the HEELS (the head is 2 cm ahead of the feet)
                # The bearing of the step, but LAGGED by 0.9 m (1.3 s) through the kerb corner:
                # the corner turns ~60 deg in 0.05 of the route (0.46 m), and a 0.3 m/r turn
                # against a 0.38 m half-stride is 39 deg per step - more than the 45 the gate
                # allows.  Turning over 1.1 s instead spreads it to 6 deg per frame, which is
                # what a man turning into a car door does.  Measured: 45 -> see the trace.
                uu = (t - 0.7) / WALK_T
                # the bearing of the step, LAGGED by 0.9 m (1.3 s) through the kerb corner: the
                # corner turns ~60 deg over 0.46 m, which against a 0.38 m stride is 39 deg per
                # step - more than a walk turns.  Over 1.1 s it is ~6 deg a frame.
                uu = (t - 0.7) / WALK_T
                a5 = path_point_linear(ROUTE, max(0.0, uu - 0.02))
                b5 = path_point_linear(ROUTE, max(0.0, min(1.0, uu + 0.15)))
                fu, fv = raea(*a5), raea(*b5)
                manyaw = math.atan2(fv[0] - fu[0], -(fv[2] - fu[2]))
            else:
                # the last 0.35 s he turns from the path's bearing to the seat's
                u = min(1.0, (t - 0.7) / WALK_T)
                a5 = path_point_linear(ROUTE, max(0.0, u - 0.02))
                pat = math.atan2(PATH[-1][0] - a5[0], -(PATH[-1][1] - a5[1]))
                k = smooth((t - (T_HAND - 0.35)) / 0.35)
                sy = math.atan2(SEAT[0] - r0[0], -(SEAT[1] + r0[2]))
                manyaw = math.atan2(lerp(math.sin(pat), math.sin(sy), k),
                                    lerp(math.cos(pat), math.cos(sy), k))

            manpos = m
            drv = True               # D2: the driver was already in the car
            door_deg = 0.0
            if T_OPEN <= t < T_SHUT:
                door_deg = 62.0 * smooth((t - T_OPEN) / 0.2)
            elif T_SHUT <= t < T_SHUT_END:
                door_deg = 62.0 * (1.0 - smooth((t - T_SHUT) / 0.4))
        else:
            si = 2
            t = (f - SH3_START) / FPS
            y, caryaw = depart_state(t)
            carpos = raea(CAR_PARK[0], y, 0.0)
            c = raea(-2.40, y + 9.0, 1.78)
            tg = raea(-3.30, y - 0.5, 1.00)
            manpos = (SEAT[0], SEAT[2], -y)
            manyaw = math.pi / 2
            clip = "Drive"
            drv = True
            man_visible = False
            door_deg = 0.0
        cam.append({"cam": c, "target": tg, "shot": si,
                    "man_visible": man_visible, "car_visible": car_visible})
        car.append([carpos[0], carpos[1], carpos[2], caryaw])
        def pose_of(clipname, phase):
            if clipname == "Walk":
                # phase in seconds -> frames; Walk0..Walk21 are cycle phases, so modulo the
                # cycle.  The old 0.3 s was the 32-frame cycle's quarter-second-per-step.
                return "Walk%d" % (int(round(phase * FPS)) % int(WALK_FRAMES))
            return "%s0" % clipname
        # ONE clip time, it: 0 while he stands on the pavement, t - 0.7 while he walks.  The pose
        # used to reset to 0 at the sit, so the man snapped from Walk to a stand every frame.
        # Walk frames are cycle phases (22 to a stride), so pose_of counts them, not quarters.
        it = max(0.0, t - 0.7) if si == 1 else 0.0
        man_pose = pose_of(clip, it) if si != 2 else "Drive0"
        man.append({"pos": list(manpos), "yaw": manyaw, "clip": clip, "pose": man_pose})
        driver.append(drv)
        door.append(round(door_deg, 2))
        for (nm, glb, cx, cy, cz, yaw, clip2, travel) in CROWD:
            walk = 0.0 if travel is None else travel * (f / FPS) / 30.0
            cpose = ("Walk%d" % (int((f / FPS) / 0.3 + (len(nm) * 0.37)) % 4)
                     if clip2 == "Walk" else "%s0" % clip2)
            crowd[nm].append({"pos": list(raea(cx, cy + walk, cz)), "yaw": yaw,
                              "clip": clip2, "pose": cpose})
    return {"fps": FPS, "frames": FRAMES, "shots": shots, "cam": cam, "car": car,
            "man": man, "driver": driver, "door_open": door, "crowd": crowd,
            # Step 6 polish 3: the driver looks at his passenger, 2 degrees, from 1.0 s into
            # shot 3.  cast_export bakes driver_Drive0..3; Drive1 t=0.8 already carries the turn
            # in the clip's head keys (kit/cast_export.py POSE_SPECS) and the film picks the pose
            # by shot-3 time below.
            "driver_pose": [("Drive0" if (f < SH3_START or (f - SH3_START) / FPS < 1.0) else
                             ("Drive1" if (f - SH3_START) / FPS < 2.0 else "Drive2"))
                            for f in range(FRAMES)],
            "cast": {c[0]: {"glb": c[1], "clip": c[6]} for c in CROWD},
            "car_box": {"half_len": CAR_L / 2, "half_w": CAR_W / 2, "height": CAR_H,
                        # both seats, in the car's GLB frame (x right, y up, z toward the tail).
                        # The car is silhouette-only, so these are seat BASES, not cushions; the
                        # figure is placed by cast_export (rig ground line), which is why y = 0.
                        "door": {"hinge_z": 0.14, "width": 0.96, "sill_y": 0.13,
                                 "open_deg": 62.0, "part": None,
                                 "note": "no car_door_* part in media/car.glb: blocked on the "
                                         "car session, never drawn"},
                        "seat": {"driver": {"x": 0.34, "y": 0.0, "z": 0.16},
                                 "passenger": {"x": 0.95 - 0.90 + 0.0 - 0.05, "y": 0.0, "z": 0.0}}}}


# ------------------------------------------------------------------ projection check
def vfov(lens):
    return 2 * math.atan(12.0 / lens)


def project(p, cam, target, lens, w=720.0, h=1280.0):
    fx, fy, fz = target[0] - cam[0], target[1] - cam[1], target[2] - cam[2]
    n = math.sqrt(fx * fx + fy * fy + fz * fz)
    f = (fx / n, fy / n, fz / n)
    r = (f[1] * 0 - f[2] * 1, f[2] * 0 - f[0] * 0, f[0] * 1 - f[1] * 0)
    rn = math.hypot(*r)
    r = (r[0] / rn, r[1] / rn, r[2] / rn)
    u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    d = (p[0] - cam[0], p[1] - cam[1], p[2] - cam[2])
    z = d[0] * f[0] + d[1] * f[1] + d[2] * f[2]
    if z <= 0.05:
        return None
    t = math.tan(vfov(lens) / 2)
    x = (d[0] * r[0] + d[1] * r[1] + d[2] * r[2]) / (z * t * (h / w))
    y = -(d[0] * u[0] + d[1] * u[1] + d[2] * u[2]) / (z * t)
    return ((x * 0.5 + 0.5) * w, (y * 0.5 + 0.5) * h, z)


def box_on_screen(data, f, centre, half_w, height, half_l=None, yaw=0.0,
                  w=720.0, h=1280.0):
    c = data["cam"][f]
    shot = data["shots"][c["shot"]]
    hl = half_w if half_l is None else half_l
    ca, sa = math.cos(yaw), math.sin(yaw)
    pts = []
    for dx in (-half_w, half_w):
        for dy in (0.0, height):
            for dz in (-hl, hl):
                rr = (dx * ca + dz * sa, dy, -dx * sa + dz * ca)
                q = project((centre[0] + rr[0], centre[1] + rr[1], centre[2] + rr[2]),
                            c["cam"], c["target"], shot["lens"], w, h)
                if q:
                    pts.append(q)
    if not pts:
        return None
    return (min(p[0] for p in pts), min(p[1] for p in pts),
            max(p[0] for p in pts), max(p[1] for p in pts))


def report(data):
    print("frame shot       subject bbox / height fraction          car bbox / area")
    for f in (0, 60, 120, 180, 240, 300, 329, 340, 420, 500, 560, 659,
              660, 700, 760, 820, 899):
        c = data["cam"][f]
        sh = data["shots"][c["shot"]]
        m = data["man"][f]["pos"]
        bm = box_on_screen(data, f, (m[0], m[1], m[2]), 0.30, 1.82)
        cp = data["car"][f]
        bc = box_on_screen(data, f, (cp[0], cp[1], cp[2]), CAR_W / 2, CAR_H,
                           CAR_L / 2, cp[3])
        sm = ("  -  " if not bm else "%4.0f %4.0f %4.0f %4.0f h %.2f" %
              (bm[0], bm[1], bm[2], bm[3], (bm[3] - bm[1]) / 1280))
        sc = ("  -  " if not bc else "%4.0f %4.0f %4.0f %4.0f a %6.0f" %
              (bc[0], bc[1], bc[2], bc[3], max(0, bc[2] - bc[0]) * max(0, bc[3] - bc[1])))
        print("%4d %-11s %s  %s" % (f, sh["name"], sm, sc))


def main():
    data = build()
    out = os.path.join(ROOT, "blocking.json")
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
    with open(out, "w") as f:
        json.dump(data, f)
    print("blocking.json: %d frames, %.0f KB" % (len(data["cam"]), os.path.getsize(out) / 1024))
    report(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
