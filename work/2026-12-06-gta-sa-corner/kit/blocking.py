"""blocking.py - the film's blocking, solved once, and written as per-frame data.

One source for the render (edit.tsx) and the measurement (kit/gate.py): `blocking.json` holds,
for every one of the 900 frames, the active shot, the camera position and target, and the world
position of the hero, the car, the driver and every background pedestrian.

The plan is work/ref/top-downview.png: the camera sits in the cross street at the SW of the
crossing, looking north-east at the chamfered corner.  The car arrives southbound down the main
street and parks at the west kerb just north of the crossing; the man leaves the corner shop
and walks to the car's road-side door.

Coordinates are raea's: x right, y up, +z toward the audience.  The street is modelled in
forma (x lateral, y north, z up), and forma (x, y, z) -> raea (x, z, -y).  So north is -z.

usage: python3 kit/blocking.py [--json PATH]
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))

FPS = 30
SH2, SH2_DUR = 330, 570            # shot 2: 19 s; the wait cut by 2 s so Part One is 30 s (owner, 2026-12-09)
SH3 = SH2 + SH2_DUR                # the departure shot is dropped (owner, 2026-12-09): not in the script
SH4 = SH3                          # the dialogue follows the door slam directly
SH4_DUR = 750                      # 25 s, cut to the measured VO (audio/vo, owner 2026-12-09)
BLACK = 60                         # 2 s cut to black, then the film ends
FRAMES = SH4 + SH4_DUR + BLACK     # 1710 frames = 57.000 s
SHOT4_LENS = 20.0
DEPART_T0 = 8.0                    # the dialogue's car clock starts where the dropped shot 3 ended
SHOT_DEF = [("arrival", 0, SH2, 30.0), ("walk", SH2, SH2_DUR, 30.0),
            ("dialogue", SH4, SH4_DUR, SHOT4_LENS), ("black", SH4 + SH4_DUR, BLACK, SHOT4_LENS)]
# the end zoom (owner, 2026-12-09): after the last line the bonnet cam pushes in on the passenger,
# 20 mm -> ZOOM_LENS, the aim sliding onto his face, and holds there, too close, to the cut
ZOOM_T0, ZOOM_T1 = 14.0, 22.5      # s from the dialogue's start: after L3 ends (~13.3 s), 2.5 s hold
ZOOM_LENS = 95.0
ZOOM_TGT_LOCAL = (-0.42, 1.02, -0.24)   # passenger's face, car-local (seat x, seated eye height)

# shot 4: the camera is bolted to the bonnet (PLAN-shot4-dashcam R1), car-local glTF metres, aimed
# back at the two heads.  Solved from the measured seated heads (car-local z -0.24, x +-0.42, crown
# 1.19): from z +1.55 the faces are 1.79 m away, both heads + margin need 1.2 m of 9:16 width ->
# vfov 61.6 deg -> 20 mm.  (The plan's 18-20 mm at "the nose" was solved for the old car.)
CAM4_LOCAL = (0.0, 1.30, 1.45)
TGT4_LOCAL = (0.0, 0.95, -0.24)
BOB_AMP, BOB_WAVE = 0.008, 2.6     # m; one bump per 2.6 m of road (the wheelbase), so the same
                                   # road gives the same bump (PLAN-shot4-dashcam §4, the jolt)
CRUISE4, EASE4 = 2.4, 4.0          # m/s, s: shot 4 eases from shot 3's 7.2 m/s; the street ends at
                                   # forma y -46 (PLAN §2.9), and 20 s at 7.2 would run 144 m

# the DRAWN walk: scratch/cast_export_local.py's Walk clip, 1.2 s, four keys 0.3 s apart.  Its
# step (feet apart at the double-support keys Walk0/Walk2) is MEASURED below, two steps per
# cycle.  The walker and the crowd walkers travel at exactly that, so a planted
# foot does not slide (kit/anim_gate.py B3 measures it on the drawn poses).
WALK_CYCLE = 1.2
def _walk_step():
    """feet apart along z at the double-support keys Walk0/Walk2 of the DRAWN walker glbs - the
    same measure kit/anim_gate.py B3 makes.  Read, never typed: pinning the shoes to the foot
    bones (kit/cast.py) moved it from 0.230 to 0.46 m, and a typed 0.2305 would have slid."""
    import numpy as np
    import glbmesh
    st = []
    for k in (0, 2):
        P = glbmesh.part_triangles(os.path.join(ROOT, "media", "cast", "carl_Walk%d.glb" % k))
        P = P.reshape(-1, 3)
        z = [float(P[(np.sign(P[:, 0]) == sg) & (P[:, 1] < 0.10), 2].mean()) for sg in (1, -1)]
        st.append(abs(z[0] - z[1]))
    return sum(st) / len(st)
WALK_STEP = _walk_step()
WALK_SPEED = 2 * WALK_STEP / WALK_CYCLE

START = (-7.05, 69.02, 0.16)
CAR_PARK = (-3.30, 72.00)
# the car: the wedge coupe (car/car_body.glb + car/car_door_w.glb), MEASURED from the glb, never
# typed.  Its nose is local +z (verified, scratch/swap/ends_sheet.png) and it is NOT rotated in
# the mesh: yaw 0 maps local +z to raea +z = south, so the nose leads every southbound frame, and
# local -x (the cut passenger door) is world west = the kerb.
CAR_YAW = 0.0
def _car_box():
    import glbmesh
    P = glbmesh.part_triangles(os.path.join(ROOT, "car", "car_body.glb")).reshape(-1, 3)
    return (float(P[:, 2].max() - P[:, 2].min()), float(P[:, 0].max() - P[:, 0].min()),
            float(P[:, 1].max()))
CAR_L, CAR_W, CAR_H = _car_box()
DOOR_HINGE = (-0.955, 0.0, 0.40)     # car-local glTF, car/cut_west_door.py's printed hinge
DOOR_OPEN = 62.0                     # deg, +Y opens the -x leaf outward (render-verified)
SEAT_LOCAL = (-0.42, -0.05)          # passenger: car-local x (kerb side), z over the seat deck
DRIVER_LOCAL = (0.42, -0.05)         # LHD: the driver on the road side (+x)
FLOOR_Y = 0.254                      # floor-pan top, evidence/cabin_rays.txt (kit/seat_fit.py)

def seated_y(glb):
    """raea y of a seated figure's origin: its drawn Drive0 soles on the car's floor pan."""
    return FLOOR_Y - pose_min_y(glb, "Drive0")

PATH = [
    (-7.05, 69.02, 0.16),
    (-6.20, 69.55, 0.16),
    (-5.10, 70.05, 0.16),
    (-4.92, 70.30, 0.00),
    (-4.58, 70.80, 0.00),
    (-4.60, 72.20, 0.00),     # the arrow's tip, at the passenger door's opening (was 71.40,
]                             # the old car's front-quarter door; 0.8 m north, same flank)
def car_local_to_forma(lx, lz, car_y=None):
    """car-local (x, z) -> forma (x, y) at yaw CAR_YAW (0): local +z is forma -y."""
    cy = CAR_PARK[1] if car_y is None else car_y
    return (CAR_PARK[0] + lx, cy - lz)
SEAT = car_local_to_forma(*SEAT_LOCAL) + (0.30,)

_MIN_Y = {}

def pose_min_y(glb, pose):
    """lowest vertex y of the drawn pose glb (media/cast/<glb>_<pose>.glb), in its own frame.
    A Y rotation cannot change it, so it holds for any yaw."""
    key = (glb, pose)
    if key not in _MIN_Y:
        import glbmesh
        T = glbmesh.part_triangles(os.path.join(ROOT, "media", "cast", "%s_%s.glb" % (glb, pose)))
        _MIN_Y[key] = float(T.reshape(-1, 3)[:, 1].min())
    return _MIN_Y[key]

def stand_y(glb, pose, x, y):
    """raea y that puts the pose's lowest vertex exactly on the surface at forma (x, y)."""
    import street
    return street.ground_top(x, y) - pose_min_y(glb, pose)

def yaw_toward(dx, dz):
    """raea yaw that points the exported cast glb's face along raea (dx, dz).  VERIFIED by render
    (scratch/swap/yawf_sheet.png): the exported figure faces local +z, and yaw turns it to raea
    (sin yaw, cos yaw), i.e. compass bearing 180 - yaw.  Writing a compass bearing in as yaw
    reflects him about east-west (error |180 - 2 yaw|): the mirror, not a 180 offset."""
    return math.atan2(dx, dz)

def path_len(path):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path, path[1:]))

WALK_T = path_len(PATH) / WALK_SPEED
REACH_T, SIT_T, HOLD_T = 4.5, 1.2, 0.6         # hand to door + open, the sit, the settle
WAIT_T = SH2_DUR / FPS - WALK_T - REACH_T - SIT_T - HOLD_T
W1 = WAIT_T + WALK_T                           # walk ends
S0 = W1 + REACH_T                              # sit starts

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
    """shots 3 and 4: straight south from the bay and away down the street, t from shot 3's
    start.  Past shot 3's 8 s the speed eases (cosine) from 7.2 m/s to CRUISE4 over EASE4 s and
    holds - continuous in position and speed across the 3->4 cut.  Returns (forma y, yaw)."""
    T3 = 240 / FPS
    if t > T3:
        y3, _ = depart_state(T3)
        u, dv = t - T3, 7.2 - CRUISE4
        if u < EASE4:
            d = CRUISE4 * u + dv * (0.5 * u + (EASE4 / (2 * math.pi)) * math.sin(math.pi * u / EASE4))
        else:
            d = CRUISE4 * u + dv * 0.5 * EASE4
        return y3 - d, CAR_YAW
    t0 = 0.7
    if t <= t0:
        return CAR_PARK[1], CAR_YAW
    x = t - t0
    a, vmax = 2.2, 7.2
    if x < a:
        d = 0.5 * (vmax / a) * x * x
    else:
        d = 0.5 * vmax * a + vmax * (x - a)
    return CAR_PARK[1] - d, CAR_YAW

def raea(x, y, zup):
    return (x, zup, -y)

# shot 1 is shot 2's setup seen catty-corner (owner, 2026-12-08): from the far (east) pavement,
# north of him, looking south-west at the man waiting on his corner; the car comes down past the lens
SHOT1 = (raea(1.5, 79.5, 1.65), raea(-5.6, 70.0, 1.25))
SHOT2_KEYS = [
    (0.0, raea(-7.2, 57.5, 1.56), raea(-5.2, 71.0, 1.00)),
    (SH2_DUR / FPS, raea(-7.2, 57.5, 1.56), raea(-5.2, 71.0, 1.00)),
]
SHOT3_CAM = raea(-11.2, 55.0, 1.72)

CROWD = [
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
    cam, car, man, driver, door, drvpos = [], [], [], [], [], []
    crowd = {c[0]: [] for c in CROWD}

    for f in range(FRAMES):
        man_visible = True
        car_visible = True
        if f < SH2:
            si = 0
            t = f / FPS
            c, tg = SHOT1
            y = CAR_PARK[1] + (56.40 - car_progress(t))
            carpos = raea(CAR_PARK[0], y, 0.0)
            caryaw = CAR_YAW
            manpos = raea(*START)
            manyaw = math.pi / 2
            clip = "Stand"
            drv = True                 # the driver is in the car whenever it is on screen
            car_visible = f >= 66
        elif f < SH3:
            si = 1
            t = (f - SH2) / FPS
            c, tg = keyed(SHOT2_KEYS, t)
            carpos = raea(CAR_PARK[0], CAR_PARK[1], 0.0)
            caryaw = CAR_YAW
            if t < WAIT_T:
                p, clip = 0.0, "Stand"
                pos = PATH[0]
            elif t < W1:
                p = (t - WAIT_T) / WALK_T
                pos = path_point(PATH, p)
                clip = "Walk"
            elif t < W1 + 1.0:
                pos = PATH[-1]
                clip = "Reach"
            elif t < S0:
                pos = PATH[-1]
                clip = "Reach"
            else:
                k = min(1.0, (t - S0) / SIT_T) ** 1.6
                pos = PATH[-1]
                m = (lerp(raea(*pos)[0], SEAT[0], k), seated_y("carl"),
                     lerp(raea(*pos)[2], -SEAT[1], k))
                clip = "Drive"
            if t < S0:
                m = raea(pos[0], pos[1], pos[2])
            manpos = m
            manyaw = caryaw            # seated: faces the car's forward (Drive clip)
            drv = True
            # the door: shut until his hand is on it, open through the sit, shut before he settles
            o0, o1 = W1 + 1.0, W1 + 1.6
            c0, c1 = S0 + SIT_T + 0.05, S0 + SIT_T + 0.45
            if t < o0 or t >= c1:
                dang = 0.0
            elif t < o1:
                dang = DOOR_OPEN * smooth((t - o0) / (o1 - o0))
            elif t < c0:
                dang = DOOR_OPEN
            else:
                dang = DOOR_OPEN * (1.0 - smooth((t - c0) / (c1 - c0)))
        elif f >= SH4:
            si = 2 if f < SH4 + SH4_DUR else 3
            t = (min(f, SH4 + SH4_DUR - 1) - SH4) / FPS + DEPART_T0
            y, caryaw = depart_state(t)
            bob = BOB_AMP * math.sin(2 * math.pi * (CAR_PARK[1] - y) / BOB_WAVE)
            carpos = raea(CAR_PARK[0], y, bob)
            c = (carpos[0] + CAM4_LOCAL[0], CAM4_LOCAL[1] + bob, carpos[2] + CAM4_LOCAL[2])
            zk = smooth((t - DEPART_T0 - ZOOM_T0) / (ZOOM_T1 - ZOOM_T0))
            tl = tuple(lerp(TGT4_LOCAL[i], ZOOM_TGT_LOCAL[i], zk) for i in range(3))
            tg = (carpos[0] + tl[0], tl[1] + bob, carpos[2] + tl[2])
            # zoom linear in field of view, not focal length, so the push reads even
            lens_f = 12 / math.tan(lerp(math.atan(12 / SHOT4_LENS), math.atan(12 / ZOOM_LENS), zk))
            manpos = (SEAT[0], seated_y("carl") + bob, -(y + SEAT[1] - CAR_PARK[1]))
            manyaw = caryaw            # seated: faces the car's forward (Drive clip)
            clip = "Drive"
            drv = True
        else:
            si = 2
            t = (f - SH3) / FPS
            y, caryaw = depart_state(t)
            carpos = raea(CAR_PARK[0], y, 0.0)
            c = raea(-2.40, y + 9.0, 1.78)
            tg = raea(-3.30, y - 0.5, 1.00)
            manpos = (SEAT[0], seated_y("carl"), -(y + SEAT[1] - CAR_PARK[1]))
            manyaw = caryaw            # seated: faces the car's forward (Drive clip)
            clip = "Drive"
            drv = True
        cam.append({"cam": c, "target": tg, "shot": si,
                    "lens": lens_f if f >= SH4 else SHOT_DEF[si][3],
                    "man_visible": man_visible, "car_visible": car_visible})
        car.append([carpos[0], carpos[1], carpos[2], caryaw])
        door.append(dang if si == 1 else 0.0)
        dx, dz = car_local_to_forma(*DRIVER_LOCAL, car_y=-carpos[2])
        drvpos.append([dx, seated_y("driver") + carpos[1], -dz])
        def pose_of(clipname, phase):
            if clipname == "Walk":
                return "Walk%d" % (int(phase / (WALK_CYCLE / 4)) % 4)
            return "%s0" % clipname
        man_pose = pose_of(clip, max(0.0, (f - SH2) / FPS - WAIT_T)) if si == 1 else pose_of(clip, 0)
        man.append({"pos": list(manpos), "yaw": manyaw, "clip": clip, "pose": man_pose})
        driver.append(drv)
        for (nm, glb, cx, cy, cz, yaw, clip2, travel) in CROWD:
            walk = 0.0 if travel is None else math.copysign(WALK_SPEED, travel) * (f / FPS)
            cpose = ("Walk%d" % (int((f / FPS) / 0.3 + (len(nm) * 0.37)) % 4)
                     if clip2 == "Walk" else "%s0" % clip2)
            cz = stand_y(glb, cpose, cx, cy + walk)
            if travel is not None:          # face the way they walk (forma +y = raea -z)
                yaw = yaw_toward(0.0, -travel)
            crowd[nm].append({"pos": list(raea(cx, cy + walk, cz)), "yaw": yaw,
                              "clip": clip2, "pose": cpose})
    face_and_ground(man, car)
    return {"fps": FPS, "frames": FRAMES, "shots": shots, "cam": cam, "car": car,
            "man": man, "driver": driver, "crowd": crowd, "door": door,
            "driver_pos": drvpos,
            "cast": {c[0]: {"glb": c[1], "clip": c[6]} for c in CROWD},
            "car_box": {"half_len": CAR_L / 2, "half_w": CAR_W / 2, "height": CAR_H,
                        "door": {"part": "car_door_w", "hinge": DOOR_HINGE, "open_deg": DOOR_OPEN},
                        "seat": {"passenger": SEAT_LOCAL}}}

FOOT_CLIPS = ("Stand", "Walk", "Reach")

def face_and_ground(man, car):
    """the walker, on his feet: yaw along his travel (centred 6-frame difference) while walking,
    along the first walk step before it, toward the car's centre once he stops; and his y set so
    the drawn pose's lowest vertex sits on the surface under him, every frame."""
    n = len(man)
    walk = [f for f in range(n) if man[f]["clip"] == "Walk"]
    first = None
    for f in range(n):
        m = man[f]
        if m["clip"] not in FOOT_CLIPS:
            continue
        p = m["pos"]
        if m["clip"] == "Walk":
            a = man[max(f - 3, walk[0])]["pos"]
            b = man[min(f + 3, walk[-1])]["pos"]
            m["yaw"] = yaw_toward(b[0] - a[0], b[2] - a[2])
            if first is None:
                first = m["yaw"]
        elif m["clip"] == "Reach":
            c = car[f]
            m["yaw"] = yaw_toward(c[0] - p[0], c[2] - p[2])
        m["pos"][1] = stand_y("carl", m["pose"], p[0], -p[2])
    w0 = man[walk[0]]["pos"], man[min(walk[0] + 6, walk[-1])]["pos"]
    for m in man:
        if m["clip"] == "Stand":
            m["yaw"] = yaw_toward(w0[1][0] - w0[0][0], w0[1][2] - w0[0][2])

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
                            c["cam"], c["target"], c["lens"], w, h)
                if q:
                    pts.append(q)
    if not pts:
        return None
    return (min(p[0] for p in pts), min(p[1] for p in pts),
            max(p[0] for p in pts), max(p[1] for p in pts))

def report(data):
    print("frame shot       subject bbox / height fraction          car bbox / area")
    for f in (0, 60, 120, 180, 240, 300, 329, 340, 420, 500, 560, 659,
              SH3, SH3 + 40, SH3 + 100, SH3 + 160, FRAMES - 1):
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
