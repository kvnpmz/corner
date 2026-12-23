"""Part 25 blocking: the bedroom push-ups, the door, the stakeout. Metres, +Y up, degrees.

Bedroom: the floor is y=0. Marv works out along +Z with his head toward the laptop, and the
door is in the north wall (+Z) beyond it. Car: the pink coupe's own space (+X is the car's left,
the driver's side, so Marv), placed at CAR in street coordinates with heading HEADING.
Every value is a deterministic function of the frame and the locked line timings.
"""
import numpy as np
from model import A, X, Y, Z, rx, ry, rz, norm, mix
from directions import COLUMNS as BASIC
from motion import ease as e, pulse as bump, keys
from ensemble import hands, tux, perform

CUSTOM = ("phase push tremble grit crouch pocket lift cap tip shake squirt place spring hide toe lid "
          "door flame walk_z cake phone hold jacket pistol dash bottle pcap pshake stretch reach").split()
COLUMNS = list(BASIC) + CUSTOM

# Bedroom fixtures (see room.py and props.py).
LAPTOP = A([0.0, 0.0, 0.66])
HINGE = A([0.0, 0.017, 0.7725])
LID = 0.215
OPEN = 108.0
HAND_Z = -0.08
HAND_X = 0.262
TOP, BOTTOM = 72.0, 86.2          # body pitch about X at the top and the bottom of a push-up
KNEEL_Z = -0.27                    # Marv's hips when he kneels, then a step forward as he stands
STAND_Z = 0.20
BOTTLE_DOWN = A([-0.30, 0.0, 0.36])
GUS_STOP = A([-0.40, 0.0, 1.50])
GUS_START = A([-0.52, 0.0, 3.05])
DOOR_X, NORTH = -0.52, 2.3

# The stakeout.
CAR = A([0.0, 0.0, 0.0])
HEADING = 0.0
WINDOW = A([1.6, 1.55, 26.0])     # the client's ground-floor window at the end of the street (opening centre)
CURTAIN_DEPTH = 0.14               # the sheer curtain, this far inside the window
DASH_GUN = A([0.13, 0.949, 0.70])  # where the pistol lies on the dash pad, car space


def inputs():
    import marv_pistol
    import street_life
    import city
    return ["library/vehicles/pink_coupe/v1/actors.glsl", "library/vehicles/pink_coupe/v1/coupe.glsl",
            *marv_pistol.inputs(), *street_life.inputs(), *city.inputs()]


def times(events):
    a = {v["id"]: v["start"] for v in events}
    b = {v["id"]: v["end"] for v in events}
    return a, b


def marks(events):
    """Named moments of the business, all anchored to the locked lines."""
    a, b = times(events)
    m = {}
    m["kneel"] = b["okay"] + 13          # the cut to the kneel
    m["pocket"] = m["kneel"] + 22
    m["out"] = m["pocket"] + 18
    m["flick"] = m["out"] + 16
    m["tip"] = m["flick"] + 6
    m["soft"] = m["tip"] + 12
    m["hard"] = m["soft"] + 28
    m["squirt"] = m["hard"] + 22
    m["place"] = m["squirt"] + 16
    m["door"] = a["song"] - 8
    m["spring"] = a["song"] + 22
    m["stop"] = a["song"] + 66
    m["flame"] = b["song"] - 2
    m["phone"] = b["mission"] + 2
    m["glance"] = b["floor"] + 1
    m["toe"] = b["floor"] + 8
    m["shut"] = m["toe"] + 20
    m["street"] = m["toe"] + 31        # the cut to the street: cues.json "line.floor.end+39"
    m["reach"] = a["move"] + 52       # the trainer reaches for her top
    m["jacket"] = b["again"] + 4
    m["gun"] = m["jacket"] + 12
    m["clack"] = m["gun"] + 22
    m["back"] = m["clack"] + 12
    m["bottle"] = m["back"] + 12
    m["pflick"] = m["bottle"] + 16
    m["pshake"] = m["pflick"] + 9
    return m


def lid_angle(f, m):
    """Open until the toe pulls it, then it drops shut."""
    pull = e(f, m["toe"] + 9, m["toe"] + 15)
    drop = e(f, m["toe"] + 15, m["shut"]) ** 1.6
    return OPEN - 38 * pull - 70 * drop


def door_angle(f, m):
    return 96 * e(f, m["door"], m["door"] + 15) - 6 * bump(f, m["door"] + 19, 5)


def walking(f, start, stop, a, b, period=26.0):
    """Root travel from a to b between frames start and stop with planted feet.
    Returns (z, step, walk) for a figure facing -Z (hips 180)."""
    u = e(f, start, stop)
    z = a + (b - a) * u
    if f <= start or f >= stop:
        return z, 0.0, 0.0
    # Phase advances with distance so each planted foot stays put.
    stride = 0.62
    travelled = abs(z - a)
    phase = travelled / (stride / 2)
    k = int(phase)
    t = phase - k
    side = 1 if k % 2 == 0 else -1
    tri = 0.25 * stride * (1 - 2 * t) * side
    fade = min(1.0, (f - start) / 6, (stop - f) / 6)
    return z, tri * fade, -side * np.sin(np.pi * t) * fade


def base(k, f, events, speech):
    v = dict.fromkeys(COLUMNS, 0.0)
    a, b = times(events)
    m = marks(events)
    if k in ("T", "C"):
        return [silhouette(k, f, m, v).get(n, 0.0) for n in COLUMNS]
    if f >= m["street"]:
        car_row(k, f, a, b, m, v)
    elif k == "M":
        marv_room(f, a, b, m, v)
    else:
        gus_room(f, a, b, m, v)
    v["lid"] = lid_angle(f, m)
    v["door"] = door_angle(f, m)
    return [v[n] for n in COLUMNS]


def marv_room(f, a, b, m, v):
    breath = np.sin(0.11 * f)
    v.update(y=0.975, lcurl=0.3, rcurl=0.3, blink=0.0)
    if f < m["kneel"]:
        # Prone. push 0 is the locked-out top and 1 the bottom; the body turns about the toes.
        descent = e(f, a["agent"], b["agent"] + 6)
        burn = e(f, a["burn"] + 16, a["layers"] + 34)
        down = e(f, b["layers"] + 2, a["ooh"] + 5)
        up = e(f, b["okay"] + 1, m["kneel"])
        push = 0.9 * descent * (1 - burn) + 0.48 * down * (1 - up) + 0.02 * bump(f, 6, 4)
        frozen = e(f, a["ooh"] + 2, a["ooh"] + 6) * (1 - e(f, b["okay"], b["okay"] + 4))
        tremble = (0.25 + 0.75 * e(f, 14, 60)) * (1 - 0.45 * descent) + 0.9 * burn * (1 - down)
        tremble *= 1 - 0.85 * frozen
        grit = bump(f, b["burn"] + 6, 14) + 0.85 * e(f, b["burn"], b["burn"] + 5) * (1 - e(f, b["layers"], b["layers"] + 8))
        v.update(phase=0.0, push=push, tremble=tremble, grit=min(1.0, grit),
                 pitch=-26 - 34 * push + 4 * frozen + 2 * breath * (1 - frozen),
                 yaw=4 * bump(f, a["ooh"] + 20, 16) * frozen - 3 * frozen,
                 roll=-7 * e(f, a["ooh"] + 22, a["okay"] - 6) * (1 - up),
                 gazeY=2 + 12 * push + 4 * frozen, gazeX=-1,
                 brow=0.55 * bump(f, 4, 10) - 0.35 * grit + 0.7 * frozen * (1 - e(f, a["okay"] - 4, a["okay"] + 4)) - 0.25 * frozen,
                 smile=0.32 * bump(f, 8, 12) - 0.5 * grit - 0.1 * frozen,
                 blink=bump(f, a["ooh"] + 24, 1.6) + bump(f, 118, 1.4) + bump(f, a["okay"] - 9, 1.5))
        return
    # Kneeling, then standing.
    t = f - m["kneel"]
    rise = e(t, 0, 14)
    spring = e(f, m["spring"], m["spring"] + 9)
    pocket = e(f, m["pocket"] - 12, m["pocket"]) * (1 - e(f, m["out"] - 6, m["out"] + 2))
    lift = e(f, m["out"] - 4, m["out"] + 8)
    tip = e(f, m["tip"], m["tip"] + 7) * (1 - e(f, m["place"] - 2, m["place"] + 6))
    soft = e(f, m["soft"] - 2, m["soft"]) * (1 - e(f, m["hard"] - 8, m["hard"] - 4))
    hard = e(f, m["hard"] - 1, m["hard"] + 1) * (1 - e(f, m["squirt"], m["squirt"] + 2))
    shake = 0.45 * soft * np.sin(2 * np.pi * (f - m["soft"]) / 7) + 1.0 * hard * np.sin(2 * np.pi * (f - m["hard"]) / 5)
    shake += 0.8 * bump(f, m["squirt"], 1.3)
    place = e(f, m["place"], m["place"] + 14) * (1 - e(f, m["place"] + 16, m["place"] + 22))
    hide = e(f, m["spring"] - 1, m["spring"] + 6)
    toe = e(f, m["toe"], m["toe"] + 9) * (1 - e(f, m["toe"] + 17, m["toe"] + 26))
    pull = e(f, m["toe"] + 9, m["toe"] + 15)
    look_door = e(f, m["door"] + 6, m["door"] + 12)
    v.update(phase=1.0, crouch=1 - rise, pocket=pocket, lift=lift * (1 - place),
             cap=e(f, m["flick"] - 1, m["flick"] + 1), tip=tip, shake=shake,
             squirt=float(f >= m["squirt"] + 2), place=place, spring=spring, hide=hide, toe=toe + 0.6 * pull * toe,
             z=mix(KNEEL_Z, STAND_Z, spring), y=mix(0.52, 0.975, spring))
    # Head and eyes: the screen, the bottle, the palm, the door, Gus, the phone, the laptop.
    lookdown = 1 - spring
    phone = e(f, m["phone"] + 14, m["phone"] + 22)
    eyes = keys(f, [(b["target"], 0, 0), (b["target"] + 4, 0, 0), (b["target"] + 12, -4, -26),
                    (b["target"] + 26, -4, -26), (b["target"] + 33, 0, 0)])
    v.update(bx=12 * (1 - rise) + 6 * lookdown + 22 * place + 4 * bump(f, m["hard"] + 8, 10) - 3 * spring,
             pitch=mix(30, 22, lift) * lookdown - 30 * look_door * lookdown + 8 * place + 3 * breath
                   + (-4 + 3 * phone) * spring + 34 * toe,
             yaw=-6 * place + 3 * bump(f, m["squirt"] + 6, 8),
             roll=6 * bump(f, m["soft"] + 26, 9) + 4 * bump(f, m["squirt"] + 9, 10),
             gazeY=-12 * lookdown * (1 - look_door) + 10 * look_door + eyes[1] - 14 * toe,
             gazeX=eyes[0],
             brow=0.4 * bump(f, m["soft"] + 26, 8) + 0.55 * look_door - 0.15 * spring + 0.3 * bump(f, b["never"] - 6, 10),
             smile=-0.1,
             blink=bump(f, m["squirt"] + 4, 1.5) + bump(f, m["spring"] + 14, 1.6) + bump(f, b["mission"] - 20, 1.5)
                   + bump(f, b["target"] + 2, 1.5) + bump(f, b["never"] + 5, 1.5))


def gus_room(f, a, b, m, v):
    breath = np.sin(0.09 * f + 2)
    z, step, walk = walking(f, a["song"] - 2, m["stop"], GUS_START[2], GUS_STOP[2])
    x = mix(GUS_START[0], GUS_STOP[0], e(f, a["song"] - 2, m["stop"]))
    phone = e(f, m["phone"], m["phone"] + 24)
    down = e(f, m["glance"], m["glance"] + 6) * (1 - e(f, m["shut"] + 2, m["shut"] + 10))
    v.update(x=x, y=0.975, z=z, step=step, walk=walk, hips=180, by=180, yaw=180,
             pitch=10 + 2 * breath - 4 * phone + 30 * down, gazeY=-8 - 22 * down, gazeX=0,
             bx=2 + 0.5 * breath, brow=0.05 + 0.1 * bump(f, m["stop"] + 10, 12), smile=-0.04,
             cake=1 - phone, phone=phone, hold=e(f, b["never"] - 2, b["never"] + 9),
             blink=bump(f, b["song"] + 8, 1.6) + bump(f, a["mission"] - 6, 1.5) + bump(f, b["target"] + 10, 1.5)
                   + bump(f, m["glance"] - 1, 1.4))
    v["flame"] = flame(f, m)


def flame(f, m):
    """Lean of the candle flame in degrees: the walk, then the draught when the song dies."""
    return 9 * bump(f, m["stop"] - 8, 18) + 32 * bump(f, m["flame"] + 9, 7) - 9 * bump(f, m["flame"] + 21, 6)


def car_row(k, f, a, b, m, v):
    breath = np.sin(0.1 * f + (0 if k == "M" else 2))
    if k == "G":
        # Eyes on the window throughout. Nothing moves but breath and two blinks.
        v.update(seat=1, phase=2.0, pitch=-1 + 0.4 * breath, yaw=2, roll=0, gazeX=1, gazeY=1,
                 brow=0.06, smile=-0.06, blink=bump(f, a["move"] - 30, 1.5) + bump(f, b["lotion"] + 1, 1.3))
        return
    jacket = e(f, m["jacket"], m["jacket"] + 10) * (1 - e(f, m["gun"], m["gun"] + 8)) \
        + e(f, m["clack"] + 2, m["back"]) * (1 - e(f, m["bottle"], m["bottle"] + 9))
    gun = e(f, m["gun"] - 1, m["gun"] + 1) * (1 - e(f, m["clack"], m["clack"] + 1))
    dash = e(f, m["gun"] + 4, m["clack"])
    bottle = e(f, m["bottle"] - 1, m["bottle"] + 1)
    hold = e(f, m["bottle"] + 4, m["pflick"] - 2)
    watching = 1 - e(f, b["again"] - 2, m["jacket"] + 6)
    v.update(seat=1, phase=2.0, jacket=jacket, pistol=gun, dash=dash * (1 - e(f, m["clack"] + 2, m["back"])),
             bottle=bottle, hold=hold, pcap=e(f, m["pflick"] - 1, m["pflick"] + 1),
             pshake=bump(f, m["pshake"], 2.2) * np.sin(2 * np.pi * (f - m["pshake"]) / 5),
             pitch=-1 + 0.4 * breath + 14 * (1 - watching) * (1 - e(f, m["pshake"] + 8, b["lotion"] - 6)) - 6 * bump(f, m["clack"], 8),
             yaw=1 * watching + 4 * (1 - watching) + 6 * e(f, m["pshake"] + 8, b["lotion"] - 6),
             gazeX=1 * watching - 4 * (1 - watching), gazeY=1 - 16 * (1 - watching) * (1 - e(f, m["pshake"] + 8, b["lotion"] - 6)),
             brow=0.1 + 0.4 * bump(f, a["move"] + 10, 16) + 0.35 * bump(f, b["again"] + 2, 10),
             smile=-0.12, blink=bump(f, m["reach"] - 18, 1.5) + bump(f, m["clack"] + 3, 1.4) + bump(f, a["lotion"] + 30, 1.5))


# ---------------------------------------------------------------- silhouettes in the window
def silhouette(k, f, m, v):
    """Trainer and client behind the curtain, in their room's space (curtain plane z=0, they face +X/-X)."""
    t = f - m["street"]
    stretch = 0.5 + 0.5 * np.sin(2 * np.pi * t / 58)
    reach = e(f, m["reach"], m["reach"] + 14)
    if k == "T":
        v.update(x=-0.56 + 0.22 * reach, y=0.975, z=-0.42, hips=90, by=90, yaw=90, stretch=stretch * (1 - reach),
                 reach=reach)
    else:
        v.update(x=0.55, y=0.975, z=-0.5, hips=-90, by=-90, yaw=-90, stretch=stretch * (1 - 0.7 * reach), reach=reach)
    return v


# ---------------------------------------------------------------- poses
def transform(p, R, O):
    for name in ("S", "H", "origin"):
        if name in p:
            p[name] = O + R @ p[name]
    for name in ("C", "seat"):
        if name in p:
            p[name] = R @ p[name]
    p["R"] = {k: R @ v for k, v in p["R"].items()}
    p["P"] = {k: O + R @ v for k, v in p["P"].items()}


def toe_tip(P, side):
    return np.mean([P[f"toe{n}-3.{side}"] for n in (2, 3)], axis=0) + A([0, -0.03, 0.03])


def strain(f, phase=0.0):
    """A slow, uneven quiver in [-1, 1] from 1.7, 2.9 and 4.3 Hz, seven frames a cycle or more.
    The first cut swung his whole body about 10 px every frame (11 Hz against 30 fps), which
    read as jitter; held effort should read as strain."""
    t = 2 * np.pi * f / 30.0
    return (0.55 * np.sin(1.7 * t + 0.3 + phase) + 0.3 * np.sin(2.9 * t + 1.9 + 1.7 * phase)
            + 0.15 * np.sin(4.3 * t + 4.1 + 2.3 * phase))


def prone(p, c, f):
    """The push-up: solve the standing figure with its arms reaching forward, then turn it about
    its toes so the hands land flat on the carpet under the shoulders. The strain is in the
    elbows; the body barely moves and the hands stay planted."""
    a = TOP + (BOTTOM - TOP) * c["push"] + 0.05 * c["tremble"] * strain(f)
    R = rx(a)
    toe = (toe_tip(p["P"], "L") + toe_tip(p["P"], "R")) / 2
    shoulder = (p["P"]["upperarm01.L"] + p["P"]["upperarm01.R"]) / 2
    # Fix the toes so the hands sit under the shoulders at the top.
    z_toe = HAND_Z - (rx(TOP) @ (shoulder - toe))[2]
    O = A([0.0, 0.012, z_toe]) - R @ toe
    arms = {}
    for s, side in hands.SIDES:
        w = A([s * HAND_X, 0.0105, HAND_Z])
        local = R.T @ (w - O)
        quiver = 0.10 * c["tremble"] * strain(f, 1.0 + s)
        guide = R.T @ norm(A([s * (0.95 + quiver), 0.35, -0.35 - 0.6 * c["push"]]))
        fwd = R.T @ norm(A([-s * 0.18, 0, 1]))
        palm = R.T @ A([0, -1.0, 0])
        arms[side] = hands.touching(side, local, guide, fwd, palm, "flat", "palm")
    hands.repose(p, arms)
    transform(p, R, O)
    p["contacts"] = dict(hands=[A([s * HAND_X, 0.0, HAND_Z]) for s in (1, -1)],
                         toes=[toe_tip(p["P"], s) for s in "LR"])


def kneel(p, c, f, events):
    """One knee down (the right), the left foot planted forward, then up to standing."""
    m = marks(events)
    sp = c["spring"]
    z0 = c["z"]
    ankles = {}
    # Left: planted forward while kneeling, back beside the right when standing.
    lk = A([0.135, 0.092, z0 + 0.43])
    ls = A([0.126, 0.092, z0 + 0.032])
    ankles["L"] = (mix(lk, ls, sp), ry(6), None)
    rk = A([-0.135, 0.118, z0 - 0.43])
    rs = A([-0.126, 0.092, z0 + 0.082])
    toe = rx(101 * (1 - sp))
    if c["toe"] > 0:
        # The right shoe reaches over the lid, hooks its top edge and pulls it shut.
        ang = np.radians(lid_angle(f, m))
        top = HINGE + LID * A([0, np.sin(ang), -np.cos(ang)])
        hook = top + A([-0.06, 0.09, -0.16])
        rs = mix(rs, hook, min(1.0, c["toe"]))
        toe = rx(4 * c["toe"])
    ankles["R"] = (mix(rk, rs, sp), toe @ ry(-6), None)
    C, S = p["C"], p["S"]
    arms = {}
    # Rest: hands on the forward knee and thigh while he comes upright.
    rest_l = hands.spec(p["P"]["root"] + [0.18, 0.02, 0.36], C @ [0.5, -1, -0.3], [0.1, -0.5, 1], [0, -1, 0], "rest")
    rest_r = hands.spec(p["P"]["root"] + [-0.23, -0.1, 0.06], C @ [-0.5, -1, -0.3], [-0.05, -1, 0.15], [1, 0, 0.05], "rest")
    # Down into the side of the right trouser pocket.
    pocket = hands.spec(p["P"]["root"] + [-0.205, -0.06, 0.02], C @ [-0.6, -1, -0.5], [0.1, -1, 0.15], [1, 0, 0], "loose")
    # The bottle in his right fist in front of his chest; the left palm open below it.
    shake = 0.035 * c["shake"]
    phi = np.pi * c["tip"]
    fwd_h = C @ norm(A([0.12, -0.1 * c["tip"], 1.0]))
    palm_h = C @ norm(A([np.cos(phi), -np.sin(phi), 0.08]))
    thumb = np.cross(fwd_h, palm_h)
    grip_at = S + C @ [0.0, -0.13 + shake, 0.34] + 0.05 * c["tip"] * Y
    held = hands.spec(grip_at - 0.075 * fwd_h - 0.03 * palm_h - 0.01 * thumb, C @ [-0.8, -0.8, -0.3] + 0.6 * c["tip"] * Y,
                      fwd_h, palm_h, "hold")
    palm_up = hands.spec(S + C @ [0.07, -0.3, 0.25], C @ [0.7, -1, -0.3], C @ norm(A([-0.55, 0.12, 0.83])), C @ A([0.05, 1, -0.12]), "flat")
    palm_up["curl"] = palm_up["curl"] + 8
    # Setting the bottle down by the laptop.
    down = hands.spec(BOTTLE_DOWN + [0.012, 0.115, -0.045], [-0.6, -0.4, -1], [0.15, -0.2, 1], [0.98, 0, 0.15], "hold")
    # Behind his back: forearm across the small of the back above the belt line, palm up.
    behind = hands.spec(p["P"]["root"] + C @ [-0.09, 0.2, -0.2], C @ [0.9, -0.4, -0.5], C @ [-1, 0.05, -0.15], C @ [0, 1, 0.1], "cup")
    right = hands.blend(rest_r, (c["pocket"], pocket, [-0.02, 0.05, 0.08]), (c["lift"], held, [0.0, 0.06, 0.05]), (c["place"], down))
    left = hands.blend(rest_l, (min(1.0, c["lift"] + c["place"] * 0.0), palm_up, [0.03, 0.05, 0.06]))
    if c["hide"] > 0:
        hang_r = hands.spec(p["P"]["root"] + C @ [-0.24, -0.13, 0.04], C @ [-0.55, -1, -0.6], C @ [0.06, -1, 0.16], C @ [1, 0, 0.03], "loose")
        right = hands.blend(right, (c["hide"], hang_r))
        left = hands.blend(left, (c["hide"], behind, [0.12, 0.0, 0.1]))
    arms["R"], arms["L"] = right, left
    hands.repose(p, arms, ankles)
    p["contacts"] = dict(knee=p["P"]["lowerleg01.R"], toes=[toe_tip(p["P"], s) for s in "LR"])


def solve(row, f, events):
    c = dict(zip(COLUMNS, row))
    if c["phase"] < 0.5:
        p = tux.pose(row, f)
        prone(p, c, f)
    else:
        p = tux.pose(row, f)
        kneel(p, c, f, events)
    p["c"] = c
    return p


# ---------------------------------------------------------------- cameras
def camera(f, shot):
    t = f - shot["start"]
    u = t / max(1, shot["duration"])
    k = shot["id"]
    if k == "carpet":
        return [0.03, 0.25, 1.32 - 0.05 * u], [0.0, 0.52 - 0.02 * u, 0.25], 46
    if k == "profile":
        return [-1.2, 0.36, 0.45], [0.0, 0.40, 0.18], 32
    if k == "freeze":
        return [0.02, 0.27, 1.06 - 0.03 * u], [0.0, 0.50, 0.29], 34
    if k == "kneel":
        return [0.86, 0.96, 0.56], [-0.04, 0.84, -0.24], 56
    if k == "palm":
        return [-0.26, 1.06, 0.44], [0.01, 0.84, 0.03], 38
    if k == "door":
        return [-0.7 + 0.1 * u, 1.15, -1.3 + 0.35 * u], [-0.2, 1.28, 1.2], 50
    if k == "flame":
        return [-0.34, 1.54, 0.5], [-0.40, 1.60, 1.35], 30
    if k == "look":
        return [-0.18, 1.5, -1.1 + 0.3 * u], [-0.2, 1.58, 1.3], 42 - 2 * u
    if k == "mission":
        return [-0.12, 1.42, 0.42], [-0.40, 1.47, 1.45], 36
    if k == "phone":
        return [0.06, 1.55, 0.36], [-0.36, 1.55, 1.32], 40
    if k == "eyes":
        return [-0.22, 1.62, 1.08], [0.0, 1.66, 0.3], 32
    if k == "floor":
        return [0.30, 1.0, 0.50], [-0.40, 1.42, 1.30], 44
    if k == "toe":
        return [0.55 - 0.045 * u, 0.27 + 0.005 * u, 0.42 + 0.03 * u], [-0.05, 0.19, 0.76], 40
    import stakeout
    return stakeout.camera(f, shot)
