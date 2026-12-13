from service import *
import stage

stage.ambient = (0.473, 0.46, 0.468)
stage.keycolor = (0.506, 0.456, 0.384)
stage.direction = (-0.72, 0.871, 0.784)
stage.warmth = 0.6
from motion import *
from pathlib import Path
from sound import dump

B = json.load(open("part6/shots.json"))
N = B["frames"]
events = json.load(open("part6/performance.json"))
T = anchored(events)
art = json.load(open("part6/articulation.json"))
shots = B["shots"]
cut = [s for s in shots for _ in range(s["start"], s["end"])]


def setup(w, aa):
    global screen, cast, hall, desk, pancake, group
    screen = Screen(w, w * 16 // 9, aa)
    cast = {w: Actor(w) for w in "MG"}
    hall = room()
    outside(hall)
    desk = table()
    pancake = plated()
    group = service()


def plate(f):
    return (
        -0.136
        + 0.208 * (1 - ease(f, 1, 12))
        + 0.112 * (ease(f, T("first", -19), T("first", 3)) - ease(f, T("please", 19), T("please", 31)))
    )


def gesture(f):
    return ease(f, T("first", -38), T("first", -20)) - ease(f, T("please", 12), T("please", 25))


def motion(w, f):
    k = T("knew")
    v = T("please")
    j = T("gus")
    y, p, r, s, b, gx, gy, dx, dz = keys(f, marv if w == "M" else gus)
    a, hiss, rnd, wide = art[w][f]
    t = f / 30
    nod = sum(
        pulse(f, e["start"] + 7, 4) + 0.65 * pulse(f, e["end"] - 6, 5) for e in events if e["speaker"] == w
    )
    blink = max(pulse(f, tm, 2.31) for tm in (mbl if w == "M" else gbl))
    snooze = 0
    reach = 0
    if w == "M":
        sleepy = ease(f, v + 37, v + 50) - ease(f, T("know", -9), T("know", -3))
        blink = max(blink, sleepy, 0.89 * pulse(f, T("promise", 15), 7))
        snooze = 0.64 * pulse(f, v + 83, 13) + sleepy * 0.29 * (1 - ease(f, k - 14, k - 3))
        p += snooze * 3.5
        H = A([-0.3 + dx, 1.114 - 0.41 * dz - 0.04 * sleepy, 0.024 + dz])
        body = [dz * 89, 11 + 0.162 * y, -dx * 78 + r * 0.32]
        d = 0.75 - 0.4 * sleepy
    else:
        reach = ease(f, k - 91, k - 21) - ease(f, k - 17, k + 5) * 0.355 - ease(f, k + 98, k + 111) * 0.22
        press = ease(f, k - 38, k - 22) - ease(f, k - 17, k - 8)
        blink = max(blink, press, 0.88 * pulse(f, T("call", -14), 7))
        H = A([0.299 + dx, 1.13 - 0.33 * dz + 0.055 * pulse(f, j + 14, 5), 0.021 + dz])
        H = mix(H, [-0.049, 1.067, 0.165], reach)
        body = [dz * 70 + reach * 10, -8 + y * 0.22, reach * 29 + r * 0.31]
        rnd = max(rnd, press)
        d = 1 - press
    H += A([0.003 * sin(2.24 * t), 0.004 * sin(t * 3.6) + 0.006 * nod, 0.006 * cos(t * 2.51)]) * d
    p += 2.66 * nod + d * 0.7 * sin(t * 4.5)
    y += d * 1.5 * cos(t * 2.17)
    gx += 1.3 * sin(t * 4) * d
    gy += 1.65 * cos(t * 2.63) * d
    return np.r_[H, body, p, y, r, a, hiss, rnd, wide, s, blink, b + 0.13 * nod, gx, gy, snooze, reach]


def line(q):
    return [(T(k, o) if k else o, *values) for k, o, *values in q]


marv = line(
    [
        ("", 0, 3, 34, -8, 0, 0.27, 2, -21, 0.035, 0.10),
        ("fork", 4, 52, -1, 4, -0.25, 1, 19, 1, 0, 0.05),
        ("who", 0, 55, 0, 0, 0.14, 0.5, 18, 0, 0, 0.017),
        ("who", 17, 46, 2, 0, 0.21, 0.4, 21, 0, 0.015, 0.01),
        ("bed", -19, 17, 26, -3, 0.25, 0.3, 5, -22, 0.014, 0.05),
        ("bed", 5, 54, -6, 4, 0.91, 1, 21, 0, 0, 0.006),
        ("there", -6, 59, -3, 7, 0.61, 0.85, 21, 1, 0, 0.005),
        ("there", 11, 18, 38, 0, 0.08, 0.57, 3, -24, 0.021, 0.131),
        ("here", 21, 18, 23, -7, 0.73, 0.24, 6, -19, 0.047, 0.167),
        ("eight", 36, 7, 34, 4, 0.37, 0, 7, -21, 0.052, 0.121),
        ("eight", 82, 15, 29, 1, 0.21, 0.49, 4, -19, 0.032, 0.078),
        ("promise", 4, 18, 19, -3, 0.44, 0.69, 2, -14, 0.022, 0.064),
        ("call", 10, 20, 34, -5, 0.17, 0.13, 8, -21, 0.027, 0.075),
        ("call", 28, 36, 21, -4, 0, 0.7, 21, 4, 0.01, 0.051),
        ("alone", 1, 61, -4, 4, -0.17, 1.44, 19, 2, -0.011, 0.009),
        ("alone", 28, 53, 3, -7, -0.23, 0.97, 24, 1, 0.013, 0.053),
        ("why", 7, 62, 0, -4, -0.08, 0.47, 21, 1, 0.022, 0.039),
        ("why", 43, 24, 33, 1, 0, -0.4, 6, -20, 0.039, 0.086),
        ("soft", 12, 26, 23, 3, 0.19, 0.41, 11, -19, 0.016, 0.099),
        ("syrup", 17, 44, 7, 1, 0, 0.4, 18, 0, 0.001, 0.037),
        ("syrup", 44, 52, 2, -3, 0.25, 0.7, 20, -1, 0, 0.013),
        ("private", -5, 47, -2, 4, 0.77, 1.3, 18, 2, -0.005, 0.016),
        ("private", 18, 52, 5, 3, 0.92, 0.63, 20, 0, 0.019, 0.041),
        ("first", -17, 27, 28, 1, -0.17, 0, 2, -22, 0.035, 0.092),
        ("first", 4, 56, 4, -4, -0.05, 1, 20, 1, 0.047, 0.054),
        ("years", 19, 31, 14, -3, -0.09, 0.54, 9, -11, 0.032, 0.043),
        ("years", 44, 47, 3, -6, -0.11, 0.81, 21, 1, 0.013, 0.017),
        ("please", 7, 56, -2, -9, 0.126, 0.96, 20, 0, 0.015, 0.018),
        ("please", 35, 48, 0, -7, 0.53, 0.57, 19, 0, 0.014, 0.008),
        ("please", 54, 28, 11, -8, 0.23, 0.13, 0, -17, 0.042, 0.044),
        ("please", 65, -5, 36, -9, 0.04, 0.02, 0, -19, 0.064, 0.153),
        ("please", 74, -8, 26, -9, 0, 0, 0, -10, 0.074, 0.135),
        ("gus", 28, -9, 28, -8, 0.05, 0, 0, -15, 0.072, 0.14),
        ("seat", 43, -12, 26, -6, 0.05, 0, 0, -15, 0.068, 0.132),
        ("knew", -26, -11, 24, -4, 0, 0, 0, -12, 0.069, 0.138),
        ("knew", -12, -15, 29, -7, 0.25, 0, 0, -12, 0.066, 0.14),
        ("knew", 13, 2, 14, 1, 0.85, 0.34, 12, 1, 0.057, 0.084),
        ("its", 23, 5, 13, 4, 0.44, 0.38, 22, 0, 0.044, 0.062),
        ("know", 0, 33, 0, -5, 0.68, 1.2, 24, 1, 0.035, 0.055),
        ("know", 25, 54, -1, -4, 0.92, 0.7, 24, 1, 0.044, 0.031),
        ("know", 51, 59, 1, -2, 0.72, 0.7, 24, 2, 0.039, 0.029),
    ]
)
gus = line(
    [
        ("", 0, -21, 32, -3, 0, -0.41, -6, -18, -0.032, 0.11),
        ("fork", 28, -46, 9, -1, -0.12, 0.53, -22, 1, -0.018, 0.036),
        ("who", 4, -51, 1, 4, -0.08, 0.8, -18, 0, 0, 0.018),
        ("who", 28, 64, -4, -3, -0.12, 0.49, 22, 3, 0, 0.02),
        ("bed", -6, -19, 32, 0, 0, -0.22, -12, -19, -0.018, 0.087),
        ("bed", 27, -47, -5, -6, -0.05, 1, -18, 3, 0, 0.01),
        ("here", 7, -32, 27, 4, -0.1, -0.23, -12, -17, -0.015, 0.032),
        ("eight", 27, -49, 6, 3, -0.18, -0.3, -21, -4, -0.011, 0.045),
        ("promise", 2, -36, 17, -3, -0.28, 0, -4, -18, -0.011, 0.019),
        ("call", 13, -57, -3, 7, 0, 0.85, -21, 1, 0.01, 0),
        ("call", 33, -49, 0, 4, 0, 0.53, -22, 0, 0.018, 0.021),
        ("alone", 23, -61, 3, -3, -0.12, -0.23, -18, 0, 0.002, 0.036),
        ("why", 4, -37, 24, -1, -0.2, 0.73, -10, -15, -0.039, 0.08),
        ("why", 44, -54, 0, 5, -0.22, 0.87, -21, 1, -0.013, 0.045),
        ("soft", 17, -53, 2, -4, -0.11, 0.1, -21, -4, 0, 0.017),
        ("syrup", 4, -6, 24, -2, 0.06, 0.23, 4, -24, 0.002, 0.073),
        ("syrup", 32, -57, -4, 5, 0.35, 1.21, -24, 2, -0.012, 0.028),
        ("private", 26, -53, 4, 1, -0.22, -0.35, -22, 0, -0.013, 0.043),
        ("first", -17, -34, 32, 0, -0.04, -0.4, -8, -21, -0.025, 0.105),
        ("years", 4, -56, 3, -5, -0.15, 0.45, -21, 0, -0.041, 0.065),
        ("please", -8, -52, 1, -3, -0.17, 0.36, -22, 0, -0.021, 0.032),
        ("please", 16, -45, 9, -6, 0.14, 0.53, -20, 0, -0.012, 0.031),
        ("please", 36, -32, 26, 0, 0.07, 0.32, -15, -14, -0.008, 0.036),
        ("please", 72, -58, 12, -5, 0.09, 0.68, -19, -5, -0.021, 0.06),
        ("gus", -1, -52, 8, 2, 0, 0.9, -22, -7, -0.046, 0.091),
        ("gus", 14, -28, -14, 5, -0.36, 1.53, -4, -19, 0.034, -0.033),
        ("jesus", 15, -33, 31, -5, -0.16, 0.9, -9, -16, -0.003, 0.057),
        ("out", 19, -38, 26, 0, -0.05, 0.38, -11, -14, -0.046, 0.081),
        ("cold", 1, -67, 9, 1, -0.04, 0.48, -22, -5, -0.034, 0.044),
        ("kiss", 15, -35, 26, -3, 0, 0.18, -13, -16, -0.046, 0.072),
        ("kiss", 43, -18, 5, 2, -0.17, 1.16, -3, 2, 0, 0.017),
        ("no", 26, -13, -6, 0, -0.23, -0.61, 0, 2, 0.008, 0.006),
        ("no", 55, -22, 2, -3, -0.2, -0.7, -8, 0, 0.011, 0.021),
        ("seat", 26, -21, 1, -4, -0.21, -0.34, -5, -1, 0.011, 0.017),
        ("seat", 53, -21, 1, -4, -0.12, 0.1, -21, -7, 0.006, 0.018),
        ("seat", 71, -24, 2, -3, 0, 1.13, -23, -3, 0.004, 0.021),
        ("knew", -87, -57, 11, 1, -0.15, 0.81, -19, -5, -0.006, 0.034),
        ("knew", -55, -65, 6, 4, -0.22, 0.37, -14, -4, -0.011, 0.048),
        ("knew", -26, -78, -15, 6, 0, 0.39, -13, -7, -0.022, 0.053),
        ("knew", -15, -78, -15, 6, 0, 0.39, -13, -7, -0.021, 0.052),
        ("knew", 2, -60, 6, 6, -0.13, 0.3, -18, -8, -0.013, 0.044),
        ("its", 4, -57, 3, -3, -0.23, 0.9, -23, -4, -0.007, 0.037),
        ("know", 3, -64, 2, 0, -0.12, 0.52, -22, 1, -0.009, 0.036),
        ("know", 19, -51, -5, -5, -0.21, 1.43, -21, 1, 0.011, 0.021),
        ("know", 33, -47, -3, -4, -0.29, 1.11, -3, 0, 0.012, 0.021),
        ("know", 50, -28, 0, -4, -0.28, 1.16, 16, -1, 0.017, 0.02),
    ]
)
mbl = [
    T(k, o)
    for k, o in [
        ("fork", 6),
        ("bed", -7),
        ("there", 5),
        ("eight", 20),
        ("eight", 77),
        ("call", 24),
        ("why", 28),
        ("syrup", 44),
        ("first", -18),
        ("years", 23),
        ("please", 30),
        ("know", 28),
    ]
]
gbl = [
    T(k, o)
    for k, o in [
        ("fork", 12),
        ("who", 16),
        ("bed", 13),
        ("here", -3),
        ("eight", 56),
        ("call", 28),
        ("why", 23),
        ("syrup", 17),
        ("first", -14),
        ("years", -4),
        ("please", 12),
        ("gus", 11),
        ("out", 24),
        ("kiss", 36),
        ("no", 38),
        ("seat", 13),
        ("knew", -81),
        ("its", 24),
        ("know", 28),
    ]
]


def fork(b, W, R):
    def tr(p):
        return W + R @ p

    c = A([0.635, 0.617, 0.594])
    tube(
        b,
        [tr([0, y, 0.018]) for y in [-0.016, 0.03, 0.119, 0.14]],
        [0.009, 0.007, 0.004, 0.007],
        c,
        m=22,
        res=8,
    )
    box(b, tr([0, 0.146, 0.018]), [0.014, 0.009, 0.003], c, m=22, R=R)
    for i in range(4):
        tube(
            b,
            [tr([0.008 * (i - 1.5), y, z]) for y, z in [(0.149, 0.018), (0.175, 0.021), (0.193, 0.018)]],
            [0.0027, 0.002, 0.001],
            c,
            m=22,
            res=6,
        )


def player(b, w, f, data):
    H = data[:3]
    br = rot(*data[3:6])
    R = rot(*data[6:9])
    a, hiss, rnd, wide, s, blink, brow, gx, gy, snore, reach = data[9:]
    actor = cast[w]
    m = w == "M"
    actor.head(b, H + [0, 0.027, 0], R, a + snore, s, blink, brow, (gx, gy), hiss, 0, rnd, wide)
    tr = torso(b, actor, H, br, m)
    seated(b, actor, [(-0.3 if m else 0.3), 0.411, -0.015], rot(0, 3 if m else -3))
    for side in [-1, 1]:
        S = tr([0.187 * side, -0.17, -0.023])
        S[1] += 0.006 * sin(f * 0.088 + side) + 0.017 * a
        style = "loose"
        q = plate(f)
        E = S + [side * 0.055, -0.226, 0.058]
        if m and side == -1:
            E = A([-0.548, 0.731, 0.124])
            up = pulse(f, T("soft", 10), 14) + 0.72 * pulse(f, T("alone", 21), 15)
            W = A([-0.418, 0.8 + up * 0.118, 0.297]) + [0.009 * sin(f * 0.093), 0, 0.01 * sin(f * 0.09)]
            R0 = rot(82 - up * 44, 34, up * 111)
        if m and side == 1:
            E = A([-0.102 + 0.24 * q, 0.732, 0.091])
            guard = ease(f, T("please", 24), T("please", 55))
            W = mix([q - 0.063, 0.796, 0.153], [-0.159, 0.805, 0.209], guard)
            R0 = rot(83, 12 - 81 * guard)
            style = "touch"
        if not m and side == 1:
            E = A([0.563 - 0.138 * reach, 0.725 + 0.066 * reach, 0.089 + 0.053 * reach])
            W = A([0.467 - 0.104 * reach, 0.806, 0.299]) + [
                0.008 * cos(f * 0.084),
                0.086 * pulse(f, T("gus", 14), 8),
                0.014 * sin(f * 0.073),
            ]
            R0 = rot(86, -32, -0.3)
        if not m and side == -1:
            E = A([0.059, 0.765, 0.068])
            down = ease(f, 3, 12) - ease(f, 13, 26)
            leave = ease(f, T("call", -32), T("call", -10))
            grip = mix(
                [0.159, 0.99 - down * 0.066 + 0.006 * sin(f * 0.145), 0.218], [0.249, 0.781, 0.253], leave
            )
            RF = rot(118 + down * 24 - 26 * leave, -33 + 33 * leave)
            fork(b, grip, RF)
            release = ease(f, T("call", -10), T("call", 5))
            pull = gesture(f)
            wave = ease(f, T("please", 68), T("please", 79)) - ease(f, T("gus", 6), T("gus", 18))
            point = pulse(f, T("why", 18), 17) + pulse(f, T("syrup", 13), 12)
            W = mix(grip, [0.121, 0.812 + 0.061 * point, 0.216], release)
            W = mix(W, [q + 0.212, 0.795, 0.299], pull)
            W = mix(W, [-0.063 + 0.052 * sin(0.46 * f), 1.042, 0.334], wave)
            E += A(
                [
                    -0.092 * wave - 0.014 * reach,
                    0.023 * pull + 0.131 * wave - 0.015 * reach,
                    0.106 * wave + 0.063 * reach,
                ]
            )
            R0 = rot(
                106 + down * 4 - 14 * leave - release * 2 - 7 * pull - 56 * wave,
                -33 + 33 * leave - 35 * release - 16 * pull - 19 * wave,
                42 * point - 42 * wave,
            )
            style = "grip" if release < 0.5 else "wave" if wave > 0.35 else "touch" if pull > 0.1 else "loose"
        arm(b, w, S, E, W, R0, style, side, m)


def lens(f, s):
    pos = A(s["position"], float)
    aim = A(s["target"], float)
    fov = s["vfov"]
    v = ease(f, s["start"], s["end"])
    k = s["setup"]

    if k == "battle":
        aim[0] = plate(f) * 0.72
    if k == "sleep":
        aim[1] += 0.087 - 0.132 * ease(f, T("please", 45), T("please", 65))
        pos[0] -= 0.073
        pos[2] += 0.149
        aim[0] += 0.046
    if k == "lean":
        aim[0] += 0.093 * ease(f, T("knew", -21), T("knew", 1))
    if s["id"] == "morning":
        aim[0] = -0.04 + v * 0.032
        pos[0] = -0.048
        pos[2] = 1.287
        aim[1] = 1.072
        fov = 51 + 4 * v
    if k == "wake":
        aim[0] = -0.048
        fov = 52
        pos[2] = 1.21
    if k == "catch":
        aim[0] = 0.033 - 0.098 * ease(f, 1, 19)
        aim[1] = 0.851
        pos[1] = 1.266
        pos[2] = 1.087
        fov = 43
    if s["id"] == "warning":
        pos[0] = 0.004
        pos[2] = 0.704
        aim[0] = -0.268
        aim[1] = 1.105
        fov = 50
    if s["id"] == "heat":
        aim[1] -= 0.067
        pos[2] += 0.044
    if k == "take":
        fov = 55
    if k == "eyes":
        pos[1] -= 0.031
    if s["id"] == "vow":
        pos[0] = -0.414
        pos[2] = 0.681
        aim[1] = 1.11
        aim[0] = -0.228
    if s["id"] == "plea":
        pos[0] = 0.278
        pos[1] = 1.175
        pos[2] = 0.608
        aim[1] = 1.142
        fov = 39
    if s["id"] == "price":
        pos[2] = 0.586
        aim[1] = 1.16
        fov = 38 - 5 * v
    if s["id"] == "yield":
        pos[2] = 0.628
        aim[1] = 1.159
        fov = 37
    if s["id"] == "offer":
        pos[0] = 0.02
        pos[1] = 1.114
        pos[2] = 0.902
        aim[1] = 1.084
    if s["id"] == "secret":
        pos[0] = 0.148
        pos[2] = 0.57
        aim[1] = 1.176
    if k == "call":
        aim[2] += 0.011
        fov = 41
    if k == "pair":
        pos[0] += 0.12 * (1.0 - v)
    if k == "jolt":
        pos[1] += 0.04 * pulse(f, T("gus", 16), 6)
    if k == "high":
        pos[1] -= v * 0.352
        pos[0] += 0.22 - 0.38 * v
        aim[1] += 0.019
    pos[0] += 0.026 * (v - 0.5)
    pos = mix(pos, aim, 0.043 * v)
    return pos, aim, fov


def setupFrame(f):
    b = Batch()
    for w in "MG":
        player(b, w, f, curves[w][f])
    faceplate(f, art["D"][f][0])
    pr["feet"].write(
        A(
            [
                [plate(f), 0.76, 0.389, 0.131],
                [-0.161, 0.762, 0.721, 0.15],
                [0.059, 0.76, 0.595, 0.061],
                [0.278, 0.76, 0.591, 0.073],
                [0.433, 0.76, 0.514, 0.062],
                [-0.492, 0.76, 0.484, 0.062],
                [-0.31, 0.76, 0.604, 0.083],
                [-0.43, 0.76, 0.723, 0.041],
                [-0.363, 0.76, 0.723, 0.04],
                [-0.61, 0.76, 0.68, 0.046],
                [-0.525, 0.76, 0.683, 0.046],
                [0.245, 0.76, 0.304, 0.016 * ease(f, T("call", -32), T("call", -10))],
            ],
            "f",
        ).tobytes()
    )
    return b


def render(f, custom=None):
    b = setupFrame(f)
    shadow.cast([b, desk, (pancake, (plate(f), 0.76, 0.389))], [0, 1.002, 0.225])
    screen.start()
    camera(*(custom or lenses[f]))
    hall.draw()
    staff(group, f)
    desk.draw()
    pancake.draw((plate(f), 0.76, 0.389))
    b.draw()
    im = screen.read()
    b.release()
    return im


def data():
    global curves, lenses
    curves = {w: [motion(w, f) for f in range(N)] for w in "MG"}
    lenses = [lens(f, s) for f, s in enumerate(cut)]


def log():
    dump(
        "part6/cameras.json",
        dict(
            columns="shot x y z aimX aimY aimZ vFov".split(),
            frames=[[cut[f]["id"], *np.r_[p, t, l].round(6)] for f, (p, t, l) in enumerate(lenses)],
        ),
    )
    dump(
        "part6/animation.json",
        dict(
            columns="x y z bx by bz pitch yaw roll jaw fric round wide smile blink brow gazeX gazeY snore lean".split(),
            actors={w: np.round(c, 6).tolist() for w, c in curves.items()},
            plateX=[round(plate(f), 6) for f in range(N)],
        ),
    )


if __name__ == "__main__":
    w = int(os.getenv("W", "270"))
    h = w * 16 // 9
    setup(w, 4)
    data()
    fs = list(map(int, sys.argv[1:])) or [(s["start"] + s["end"]) // 2 for s in shots]
    cols = int(os.getenv("C", "6"))
    im = Image.new("RGB", (cols * w, h * ((len(fs) + cols - 1) // cols)))
    for i, f in enumerate(fs):
        pic = render(f)
        ImageDraw.Draw(pic).text((4, 5), str(f), font=font(14), stroke_width=2, stroke_fill="black")
        im.paste(pic, (i % cols * w, i // cols * h))
    im.save("out/part6/" + os.getenv("L", "test") + ".jpg", quality=96)
