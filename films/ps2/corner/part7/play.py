from coupe import *
import tabby
from scipy.spatial.transform import Rotation
from props import *
import stage
from pathlib import Path
from sound import dump

B = json.load(open("part7/shots.json"))
shots = B["shots"]
N = B["frames"]
events = json.load(open("part7/performance.json"))
art = json.load(open("part7/articulation.json"))
T = anchored(events)
cut = [s for s in shots for _ in range(s["duration"])]
start = {s["id"]: s["start"] for s in shots}
cat_in = start["hours"] - 34
# The wake and reach share a performance clock with the dial insert.
wake_origin = T("food", -81)


def cat_pose(f):
    # Hold the tucked pose through the cutaway. Resume the existing ear,
    # eye and departure keys on the very same frames as the phone pickup.
    elapsed = min(f - cat_in, 30) + max(0, f - start["noon"])
    return tabby.pose(elapsed, 0)


def setup(w, aa):
    global screen, cast, world, car, passenger, driver, wheel, auto, lining, shop, bed
    assert w % 18 == 0
    screen = Screen(w, w * 16 // 9, aa)
    cast = {w: Actor(w) for w in "MG"}
    world = street()
    car, passenger, driver, wheel = cabin()
    auto = coupe()
    lining = liner()
    paintroom()
    shop = shoproom()
    bed = bedroom()


def poses(w):
    # eye lead, pitch, yaw, roll, smile, brow, target, shift
    track = []

    def beat(k, o, y, p=0, r=0, s=0.05, b=0, g=0, v=0, l=0):
        track.append((T(k, o), y, p, r, s, b, g, v, l))

    if w == "M":
        beat("done", -58, 44, -2, 1, 0.47, 0.2, 12, 1)
        beat("done", -37, 19, 0, 3, 0.47, 0.5, -21, -14)
        beat("done", -21, -18, 20, 1, 0.62, 0.48, -6, -13)
        beat("done", 12, -15, 6, 1, 0.65, 0.23, -8, -6)
        beat("done", 32, 1, 0, -3, 0.54, 0.23, 2, 0)
        beat("done", 53, 0, 2, -3, -0.08, 1.26, 1, 2)
        beat("fit", 10, -3, -3, 0, -0.12, 0.93, 21, 4)
        beat("fit", 29, 49, 0, 2, -0.08, 0.71, 18, 2)
        beat("time", 5, 57, 3, -3, 0.06, 0.34, 14, 0)
        beat("time", 48, 53, -2, 2, 0.48, 0.45, 16, 1)
        beat("wear", 5, 42, 1, 3, 0.21, 0.4, -19, -15)
        beat("wear", 29, -18, 10, 0, 0.08, 0.7, -7, -13)
        beat("coat", -6, -12, 5, 5, 0.25, 0.59, -8, -8)
        beat("coat", 23, 4, -5, 0, 0.42, 0.84, 3, 0, 0.014)
        beat("yours", 12, 10, -3, -3, 0.84, 0.27, 2, 3, 0.016)
        beat("under", 6, 1, 12, 0, 0.55, 0.38, 5, -21)
        beat("met", -3, 3, 26, -3, 0.2, 0.15, 3, -14)
        beat("met", 21, 10, 2, 3, 0.86, 0.08, -5, -7, 0.014)
        beat("hell", -5, 0, -3, 5, 0.81, 0.14, -9, -8, 0.008)
        beat("hell", 21, -14, 4, 1, 0.51, 0.45, -11, -14)
        beat("hell", 48, -17, 10, 0, -0.11, 1.2, -13, -18)
        beat("hell", 76, -11, 8, 2, -0.16, -0.35, -13, -13, -0.013)
        beat("change", -14, -9, 4, 2, -0.14, 0.37, 23, 1)
        beat("change", 7, 51, 1, -1, -0.12, 1, 19, 0, 0.014)
        beat("change", 30, 59, -3, 5, -0.07, 0.93, 21, 4, 0.021)
        beat("both", 20, 57, 6, 4, 0.08, 0.72, 15, -16)
        beat("video", 26, 49, 0, 6, 0.16, 0.08, -18, -17)
        beat("no", -4, -16, 19, -4, 0.03, -0.45, -14, -17)
        beat("no", 13, 35, 1, 3, 0, 0.88, 23, 3)
        beat("rules", 17, 56, 2, 1, 0.03, 0.34, 18, 0)
        beat("rules", 45, 4, 18, 0, -0.15, 0.16, -10, -21)
        beat("shop", -8, -7, 13, 0, -0.1, -0.26, 19, 3)
        beat("shop", 18, 34, -3, 1, 0.13, 0.45, 12, 6)
        beat("ring", -38, 48, 14, 1, 0.03, -0.05, 16, -10)
        beat("ring", 15, 59, 9, -2, 0.17, 0, 19, -15)
        beat("safe", -8, 63, -1, 1, 0.19, 0.32, 19, 3)
        beat("safe", 8, 36, 2, -1, 0.32, 0.45, 5, 0)
        beat("safe", 25, 7, -5, -4, 0.11, 0.7, -11, 1)
        beat("safe", 44, 52, 3, -2, 0.31, 0.45, 19, 3)
        beat("plum", -6, 49, 16, 0, 0.25, 0.06, 12, -15)
        beat("plum", 22, 63, 0, 2, 0.76, 0.77, 19, 5, 0.026)
        beat("effort", 11, 65, 1, 2, 0.63, 0.01, 17, 4)
        beat("effort", 55, 60, 4, 1, 0.06, -0.12, 16, 3)
        beat("help", -12, 42, 11, 1, 0.08, 0.13, 14, -15)
        beat("help", 3, 54, 3, 4, 0.37, 0.64, 19, 2)
        beat("help", 32, 60, -3, 6, 0.61, 0.19, 18, 3, 0.016)
        beat("two", 12, 61, 0, 3, 0.67, 0.17, 19, 1, 0.013)
        beat("yeah", 4, 57, 5, 2, 0.61, 0.65, 18, 0)
        beat("yeah", 13, 55, -2, 1, 0.62, 0.24, -19, -17)
        beat("yeah", 36, -40, 12, 0, 0.76, 1.15, -18, -14)
        beat("shirts", -72, 0, 12, 0, 0.06, 0.21, 1, -15)
        beat("shirts", -30, 3, -3, -2, 0.11, 0.15, 3, 0)
        beat("shirts", -7, 32, 10, 1, 0.12, 0.1, 17, -14)
        beat("did", -11, 51, 0, 1, 0.12, 0.4, 19, 1)
        beat("did", 9, 55, 0, -5, 0.22, 0.56, 18, 3)
    else:
        beat("done", -60, 2, -3, 0, 0.33, 0.13, 0, 0)
        beat("done", -24, 1, 1, 0, 0.29, 0.35, -9, 0)
        beat("done", 26, 0, 0, 1, 0.22, 0.2, -5, 1)
        beat("fit", -6, -4, 1, 1, -0.17, 1.12, -13, 1)
        beat("fit", 15, -16, 0, 1, -0.08, 1.02, -12, 1)
        beat("fit", 35, 0, 3, 1, -0.02, 0.3, 1, 0)
        beat("time", 9, -5, -2, 0, 0.05, 0.21, -8, 1)
        beat("time", 36, -14, 0, -2, 0.32, 0.68, -9, 3)
        beat("time", 53, 2, -3, 1, 0.48, 0.35, 3, 1)
        beat("wear", 7, 0, 0, 0, 0.24, 0.23, 1, 1)
        beat("under", 16, -9, 2, 0, 0.11, 0.3, -12, -10)
        beat("met", 28, 4, 0, 1, 0.21, 0.05, 5, 0)
        beat("hell", 67, -3, 1, 2, 0.11, 0.21, -12, 0)
        beat("change", 8, 0, -1, 0, 0.12, 0.1, 2, 3)
        beat("both", 8, 0, 0, 1, 0.18, 0.18, 1, 2)
        beat("both", 15, 0, 0, 1, 0.04, 0.73, -23, -11)
        beat("both", 22, -3, 0, 1, -0.07, 1.08, -24, -11)
        beat("both", 36, -31, 6, -3, -0.15, 1.15, -21, -9)
        beat("video", 5, -32, 8, -5, -0.14, -0.17, -18, -4)
        beat("video", 18, -20, 3, -2, -0.13, 0.61, 13, 3)
        beat("video", 32, -2, 0, -3, 0.06, 1.26, 3, 2)
        beat("no", 12, 2, -1, 2, -0.07, -0.29, 3, 1)
        beat("rules", 17, -3, 0, 1, -0.08, -0.16, -11, 1)
        beat("rules", 44, 4, -1, 2, -0.06, 0.07, 2, 0)
        beat("rules", 70, 6, -3, 0, 0.1, 0.65, 13, 7)
        beat("shop", 6, 13, -4, -3, 0.15, 0.63, 13, 7, 0.026)
        beat("shop", 29, 2, 0, 0, 0.16, 0.13, 0, 0, 0.011)
        beat("ring", -41, 34, 11, -1, 0.1, 0.12, 9, -13)
        beat("ring", 6, 36, 21, -7, 0.06, -0.24, 11, -15)
        beat("ring", 25, 10, 14, -2, -0.13, 0.62, -16, -11)
        beat("safe", 4, -41, 1, 0, -0.09, 0.12, -19, 2)
        beat("safe", 41, 23, 15, -2, -0.15, -0.05, 14, -19)
        beat("plum", -16, 29, 23, 4, 0.02, 0.11, 13, -15)
        beat("plum", 19, 18, 19, 0, -0.08, -0.36, 5, -16)
        beat("plum", 33, 19, 17, -1, -0.09, 0.03, -22, 4)
        beat("effort", -7, -36, 4, -2, 0.07, 0.5, -18, 0)
        beat("effort", 16, -49, 3, 1, 0.08, 0.2, -15, 2)
        beat("effort", 36, -25, 15, -5, -0.17, -0.16, 4, -15)
        beat("effort", 57, -16, 12, -4, -0.13, 0.76, -19, 2)
        beat("effort", 76, -54, 1, -2, 0.05, 0.54, -17, 2)
        beat("help", 20, -57, 3, -1, -0.07, 0.08, -18, 1)
        beat("two", -9, -54, 1, -1, 0.07, 0.08, -18, 2)
        beat("two", 9, -53, -4, 4, 0.51, 0.95, -17, 4)
        beat("yeah", 13, -58, 1, 0, 0.7, 0.11, -18, 3)
        beat("shirts", -60, 2, 9, 1, 0.11, 0.11, -2, -12)
        beat("shirts", -28, -4, -4, 0, 0.03, 0.13, -1, 0)
        beat("shirts", -19, -8, -1, 0, 0.05, 0.23, -19, -6)
        beat("shirts", -5, -41, 4, 0, 0.03, 0.18, -19, -6)
        beat("shirts", 20, -52, -1, -2, 0.14, 0.45, -18, 3)
        beat("did", 6, -56, 1, 1, 0.04, 0.33, -18, 0)
    sign = 1 if w == "M" else -1
    beat("did", 17, 54 * sign, 1, 1, 0.22, 0.08, -12 * sign, 0)
    beat("did", 37 + sign * 4, 1, -4, 0, 0.25, 0.45, 1, 0)
    beat("did", 47 + sign * 3, 0, 4, 0, 0.34, 0.27, 0, -4)
    beat("did", 62, 0, -2, -sign, 0.56, 0.21, 1, 1)
    return track


tracks = {w: poses(w) for w in "MG"}


def motion(w, f):
    y, p, r, s, b, g, v, l = keys(f, tracks[w])
    m = w == "M"
    nod = sum(
        pulse(f, e["start"] + 6, 4) + 0.61 * pulse(f, e["end"] - 5, 5) for e in events if e["speaker"] == w
    )
    blink = max(
        pulse(f, T(k, o), 2.3)
        for k, o in (
            [
                ("fit", 22),
                ("wear", 14),
                ("coat", 26),
                ("met", -2),
                ("hell", 32),
                ("change", -4),
                ("no", 5),
                ("rules", 34),
                ("ring", 23),
                ("safe", 28),
                ("plum", 8),
                ("help", -6),
                ("yeah", 19),
                ("did", 25),
            ]
            if m
            else [
                ("done", 31),
                ("time", 32),
                ("wear", 22),
                ("hell", 69),
                ("both", 26),
                ("video", 28),
                ("rules", 13),
                ("shop", 25),
                ("ring", 9),
                ("plum", 42),
                ("effort", 28),
                ("two", -4),
                ("shirts", -10),
                ("did", 21),
            ]
        )
    )
    yaw = y + 1.46 * sin(f * 0.091)
    pitch = p + 1.035 * sin(f * 0.142) + nod * 2.28
    roll = r + 0.72 * cos(f * 0.124)
    bx, by, bz = 0.0, 0.0, 0.0
    side = -1 if m else 1
    if f < start["curb"]:
        # Rotate the spine about the upholstered hip. The head lags the first lift,
        # overshoots and sinks into the pillow on the return.
        u = ease(f, T("shout", -16), T("shout", -3)) - ease(f, start["drop"] + 1, start["drop"] + 11)
        hit = pulse(f, start["drop"] + 11, 2.4)
        noon = f >= wake_origin
        bx = -85 + 82 * u + 9 * pulse(f, T("shout", -2), 4) + 1.33 * cos(0.15 * f)
        H = A([-0.038, 0.811 - 0.013 * hit + 0.003 * cos(f * 0.21), 0.487]) + rot(bx) @ [0, 0.532, 0]
        pitch = (
            bx
            + 7
            + 6 * pulse(f, 16, 4)
            - 11 * pulse(f, T("shout", 5), 6)
            + 4 * pulse(f, start["drop"] + 5, 3)
            + 1.4 * sin(0.18 * f)
            + 1.5 * nod
        )
        yaw = 3 + 6 * u
        roll = 4 * (1 - u) + 2 * sin(0.157 * f)
        blink = 1 - ease(f, 9, 13) + ease(f, start["drop"] - 3, start["drop"] + 2)
        blink = max(blink, pulse(f, T("shout", 12), 2.42), pulse(f, T("hello", 31), 2.8))
        b = 0.15 + 1.08 * pulse(f, 24, 10) + 0.55 * pulse(f, 107, 9)
        s = (
            0.03
            + 0.12 * pulse(f, 46, 9)
            + 0.81 * ease(f, T("hello", 38), T("hello", 53)) * (1 - ease(f, 122, 132))
        )
        g, v = 3 + 4 * sin(0.091 * f), -3 + 9 * pulse(f, 73, 15)
        glance = ease(f, start["hangup"] - 7, start["hangup"] + 1) * (
            1 - ease(f, start["drop"], start["drop"] + 7)
        )
        pitch += 14 * glance
        yaw += 17 * glance
        g += 13 * glance
        v -= 15 * glance
        if noon:
            d = f - wake_origin
            blink = 1 - ease(d, 32, 39)
            blink = max(blink, pulse(f, T("again", 15), 2.5), 0.66 * ease(f, T("slept", 12), T("slept", 29)))
            roll += 13 * ease(d, 34, 52)
            pitch += 15 * pulse(d, 49, 14)
            yaw += 20 * pulse(d, 47, 10)
            s = 0.08 + 0.54 * ease(f, T("slept", -5), T("slept", 18))
            b = 0.37 + 0.47 * pulse(f, T("food", 8), 8) - 0.51 * pulse(f, T("again", 33), 12)
            g = 8 - 17 * pulse(f, T("slept", 3), 12)
            v = -17 * pulse(d, 42, 13)
    elif f < start["inside"]:
        H = A(
            [
                side * 0.414 + 0.005 * sin(0.104 * f),
                1.055 + 0.0019 * sin(0.48 * f) + 0.003 * sin(0.145 * f) + 0.004 * nod,
                -0.181 + l,
            ]
        )
        bx = -7 + 2 * cos(0.055 * f)
        by = y * 0.18
    else:
        formal = f >= start["straight"]
        H = A(
            [
                side * 0.285 + 0.01 * sin(0.042 * f + side * 1.26),
                1.598 + 0.003 * sin(f * 0.108) + 0.003 * nod,
                -0.014 + l,
            ]
        )
        by = 0 if formal else 17 if m else 7 + 9 * cos(0.046 * f)
        if formal:
            H[0] = side * 0.285 + 0.003 * sin(0.12 * f)
            by = 0.76 * sin(f * 0.042)
        bz = -0.67 * sin(f * 0.067)
    if f >= start["inside"] and not formal:
        H[0] += 0.009 * sin(f * 0.035)
        if not m:
            H[2] += 0.032 * pulse(f, T("ring", 6), 17) + 0.03 * pulse(f, T("plum", -2), 22)
            bz -= 3.1 * pulse(f, T("ring", 6), 18)
    return [
        *H,
        bx,
        by,
        bz,
        pitch,
        yaw,
        roll,
        *art[w][f],
        s,
        blink,
        b + 0.125 * nod,
        g + 1.1 * sin(0.3 * f),
        v + 1.5 * cos(0.12 * f),
    ]


def steer(f):
    return 3.62 * sin(f * 0.047) + 0.91 * sin(f * 0.097) + 10 * ease(f, T("shop", 19), T("shop", 48))


def hanger(f):
    lift = keys(
        f,
        [
            (T("ring", o), h)
            for o, h in [
                (-50, 0),
                (-36, 0),
                (-19, 0.56),
                (0, 0.92),
                (21, 0.53),
                (43, 0),
                (83, 0),
                (109, 0.78),
                (136, 1),
                (157, 0.65),
                (178, 0.38),
                (201, 0.62),
                (342, 0.65),
            ]
        ],
    )[0]
    return A(
        [0.842 - 0.337 * lift, 1.534 + 0.041 * lift + 0.025 * sin(lift * pi), 0.397 + 0.013 * lift]
    ), rot(0, -59 + 42 * lift)


def person(b, w, f):
    m = w == "M"
    a = cast[w]
    row = curves[w][f]
    H = A(row[:3])
    R = rot(*row[3:6])
    Q = rot(*row[6:9])
    jaw, hiss, rnd, wide, sm, bl, br, g, v = row[9:]
    place = cut[f]["location"]
    night = place == "bedroom"
    auto = place == "coupe"
    formal = place == "shop" and f >= start["straight"]
    if night and f < T("hello"):
        jaw *= 1.40
    a.head(
        b, H + (R @ [0, 0.016, 0] if night else [0, 0.027, 0]), Q, jaw, sm, bl, br, (g, v), hiss, 0, rnd, wide
    )
    adj = ease(f, start["straight"] + 3, start["straight"] + 20)
    tr = (
        suit(b, w, H, R, 0.054 * (1 - adj) * m + 0.009 * sin(f * 0.1))
        if formal
        else torso(b, a, H, R, auto and m)
    )
    if auto:
        ball(b, tr([0, -0.56, 0.049]), [0.171, 0.098, 0.135], [0.235, 0.25, 0.306], "twill", R=R, res=16)
    if place == "shop":
        legs(b, w, H, formal)
    if night:
        bedside_call(b, f, row, tr)
        S = tr([-0.188, -0.165, -0.021])
        E = tr([-0.252, -0.389, 0.033])
        W = tr([-0.173, -0.479, 0.203])
        arm(b, w, S, E, W, R @ rot(111, 12, 49), "loose", -1)
        return
    for side in [-1, 1]:
        S = tr([side * 0.189, -0.165 + 0.004 * cos(f * 0.172), -0.022])
        E = tr([side * 0.244, -0.432, -0.016])
        W = tr([side * 0.226, -0.667, 0.071])
        HR = rot(171, side * 77)
        style = "loose"
        if auto:
            hip = tr([side * 0.086, -0.557, -0.024])
            tube(
                b,
                [
                    hip,
                    hip + [side * 0.013, -0.01, 0.146],
                    hip + [side * 0.068, -0.016, 0.337],
                    hip + [side * 0.074, -0.061, 0.369],
                    hip + [side * 0.074, -0.196, 0.452],
                ],
                [0.109, 0.1, 0.084, 0.075, 0.046],
                [0.286, 0.292, 0.347],
                "twill",
                res=14,
                axis=[1, 0, 0],
            )
            if not m:
                E = A([0.42 + side * 0.248, 0.64, -0.042])
                W = driving_hand(b, side, steer(f))
                style = "custom"
            else:
                E = S + [0.035 * side, -0.231, 0.055]
                if side == -1:
                    P = A(
                        [
                            -0.562,
                            0.913
                            + 0.022 * cos(0.088 * f)
                            - 0.113 * ease(f, T("under", -8), T("under", 16))
                            + 0.13 * ease(f, T("hell", -15), T("hell", 20)),
                            0.134 + 0.017 * sin(0.061 * f),
                        ]
                    )
                    phone(
                        b,
                        P,
                        rot(0, 180) @ rot(-69, 0, 1),
                        f,
                        "INCOMING" if f < T("done", -6) else "SPEAKER",
                        "DESTINY",
                        "ANSWER" if f < T("done", -6) else "00:%02d" % ((f - T("done", -6)) // 30),
                        art["D"][f][0],
                    )
                    W = P + [-0.017, -0.046, -0.059]
                    HR = rot(68, 0, -9)
                    style = "custom"
                    cradle(b, P, rot(0, 180) @ rot(-69, 0, 1), W, pulse(f, T("done", -6), 4))
                else:
                    lift = pulse(f, T("yours", 3), 21) + 0.81 * pulse(f, T("change", 25), 16)
                    W = E + [-0.084 - 0.057 * lift, -0.047 + 0.151 * lift, 0.182 + 0.014 * lift]
                    HR = rot(102 - 73 * lift, 27 + lift * 119, 37 * lift)
        elif not formal and not m and side == 1:
            P, L = hanger(f)
            W = drape(b, P, L)
            E = 0.47 * S + 0.53 * W + [0.054, -0.178, -0.035]
            HR = L @ rot(22, 178, 42)
            style = "custom"
        elif formal and m and side == 1:
            W = mix(tr([0.09, -0.208, 0.177]), W, adj)
            E = mix(tr([0.272, -0.376, 0.122]), E, adj)
            HR = rot(16 + 155 * adj, 180 - 103 * adj, 39 * (1 - adj))
            style = "loose"
        elif not formal and m and side == 1:
            u = pulse(f, T("plum", 25), 21) + 0.65 * pulse(f, T("help", 23), 16)
            W += A([0.117, 0.312, 0.209]) * u
            HR = rot(164 - 119 * u, 76, 23 * u)
        if formal:
            sleeve(b, w, S, E, W, HR, side, style)
        else:
            arm(b, w, S, E, W, HR, style, side, auto and m)


def receiver(row):
    Q = rot(*row[6:9])
    pivot = A(row[:3]) + rot(*row[3:6]) @ [0, 0.016, 0]
    # Long axis slopes from the mouth toward the ear.
    return pivot + Q @ [0.099, -0.019, 0.044], Q @ A([[0, 0, -1], [0.84, -0.543, 0], [-0.543, -0.84, 0]])


def orient(a, b, t):
    delta = Rotation.from_matrix(b @ a.T)
    return Rotation.from_rotvec(t * delta.as_rotvec()).as_matrix() @ a


def handset(f, row):
    # One physical prop, from ear to hand to table, then back. During
    # the time lapse the wrist is free and the case rests on its bezel.
    h = start["hangup"]
    d = start["drop"]
    call = T("food")
    P, L = receiver(row)
    show = ease(f, h - 8, h + 2)
    P = mix(P, [0.172, 1.259, 0.76], show)
    L = orient(L, rot(-39, -163, 1), show)
    down = ease(f, d - 1, d + 13)
    P = mix(P, [0.322, 0.737, 0.171], down) + [0.101 * np.sin(np.pi * down), 0.075 * np.sin(np.pi * down), 0]
    L = orient(L, rot(90, 5), down)
    pick = ease(f, call - 33, call - 22)
    if pick > 0:
        screen = A([0.058, 1.238, 0.224]) + [
            0.011 * cos(f * 0.131),
            0.009 * sin(f * 0.23),
            0.009 * sin(f * 0.16),
        ]
        P = mix(P, screen, pick)
        L = orient(L, rot(44 + 2 * sin(0.21 * f), -167, -4 + 4 * cos(0.15 * f)), pick)
        to_ear = ease(f, call - 8, call)
        ear, R = receiver(row)
        P = mix(P, ear, to_ear) + [0.075 * np.sin(np.pi * to_ear), 0, 0]
        L = orient(L, R, to_ear)
    if f < h + 7:
        state = ("8:00 AM", "DESTINY", "End call")
    elif f < d:
        state = ("8:00 AM", "DESTINY", "Ended")
    elif f < call - 30:
        state = ("OFF", "", "")
    else:
        state = (
            "12:00 PM",
            "GUS",
            "CALL" if f < call - 14 else "Calling" if f < call else "00:%02d" % ((f - call) // 30),
        )
    return P, L, state


def bedside_call(b, f, row, tr):
    P, L, screen = handset(f, row)
    phone(b, P, L, f, *screen)
    # Fingers relax beside the handset and close back around its edge
    # before it leaves the nightstand.
    relax = ease(f, start["drop"] + 14, start["drop"] + 23) - ease(f, T("food", -44), T("food", -34))
    rest = ease(f, start["drop"] - 2, start["drop"] + 11) - ease(f, T("food", -34), T("food", -21))
    grip = P + relax * A([-0.020, -0.058, 0.34]) + [0, 0.18 * np.sin(np.pi * relax), 0]
    L = rot(0, -62 * relax, 20 * np.sin(np.pi * relax)) @ L
    W = grip + L @ [-0.052, -0.012, -0.057]
    tap = pulse(f, start["hangup"] + 7, 2.2) + pulse(f, T("food", -14), 2.6)
    cradle(b, grip, L, W, tap, relax)
    S = tr([0.188, -0.165, -0.021])
    E = tr([0.265, -0.266, 0.145])
    E = mix(
        E,
        [0.296, 1.046, 0.593],
        ease(f, start["hangup"] - 7, start["hangup"] + 2) * (1 - ease(f, start["drop"], start["drop"] + 11)),
    )
    E = mix(E, [0.232 - 0.047 * relax, 0.803 - 0.048 * relax, 0.356], rest)
    E = mix(
        E,
        [0.303, 1.043, 0.172],
        ease(f, T("food", -33), T("food", -21)) - ease(f, T("food", -8), T("food", 1)),
    )
    arm(b, "M", S, E, W, rot(), "custom", 1)
    # Round the creases where the forearm and palm change direction.
    ball(b, W, 0.029, skin["M"], "hide", res=9)
    ball(b, E, 0.039, skin["M"], "hide", res=9)


def clock_face(f):
    elapsed = f - start["hours"]
    return ["eight", "nine", "ten", "eleven", "almost", "twelve"][
        sum(elapsed >= i for i in (9, 20, 31, 41, 49))
    ]


def bedside(b, f):
    # Separate prop from the telephone. Remains on the table through both calls.
    R = rot(-25, 6)
    P = A([0.312, 0.811, -0.04])
    box(b, P, [0.108, 0.055, 0.047], [0.185, 0.176, 0.21], "twill", R=R)
    box(b, P + R @ [0, 0.055, -0.002], [0.047, 0.005, 0.022], [0.55, 0.53, 0.49], R=R)
    box(b, [0.312, 0.74, -0.04], [0.096, 0.014, 0.055], [0.12, 0.113, 0.14])
    panel(b, P + R @ [0, 0, 0.048], 0.099, 0.043, R, clock_face(f), m=6)


def lens(f, s):
    pos = A(s["position"], float)
    aim = A(s["target"], float)
    u = (f - s["start"]) / s["duration"]
    k = s["setup"]
    if k == "curb":
        pos[0] -= 0.16 * u
        aim[2] -= 0.64 * (1 - u) ** 2
    elif k == "clockpush":
        pos = mix(pos, [0.363, 1.071, 0.503], u)
        aim = mix(aim, [0.319, 0.832, 0.003], u)
    elif k == "endcall":
        pos[1] -= 0.014 * u
    elif k == "chest":
        u = (f - wake_origin) / (start["dial"] - wake_origin)
        aim[2] += 0.132 * (1 - ease(u, 0, 0.37))
        aim[0] += 0.040 * ease(u, 0.18, 0.47) + 0.052 * ease(u, 0.68, 0.99)
        # Let the audience check the bedside clock and the phone in the same shot.
        pos = mix(pos, aim, -0.31 + 0.064 * np.sin(np.pi * u))
        aim += [0.049, -0.029, 0.004]
    elif k == "wake":
        aim[0] += 0.048
        aim[1] -= 0.046
        if s["id"] == "wake":
            e = ease(f, T("shout", -16), T("shout", -2))
            pos = mix(pos, [0.433, 1.594, 1.336], e)
            aim = mix(aim, [-0.046, 1.286, 0.449], e)
        else:
            pos[2] -= 0.034 * u
    elif k == "collapse":
        t = ease(f, start["drop"] + 1, start["drop"] + 12)
        aim = mix([-0.035, 1.255, 0.41], [0.102, 0.90, 0.079], t)
        pos[1] += 0.022 * pulse(f, start["drop"] + 11, 1.9)
        # Keep the whole curled tail in the same frame as the eight on the clock.
        follow = ease(f, cat_in, cat_in + 17)
        aim += A([-0.046, 0.018, 0.026]) * follow
        pos += A([0.017, 0.116, -0.054]) * follow
    elif k == "dial":
        pos[2] -= 0.012 * u
    elif k == "lunch":
        pos = mix(pos, aim, 0.062 * u)
    elif k == "sit":
        pos[2] -= 0.032 * u
        aim[1] -= 0.018
    elif k == "phone":
        pos[0] += 0.012 * (u - 0.5)
        pos[2] += 0.017 * u
    elif k in ("mcu", "gcu", "him", "friend", "close"):
        pos[0] += 0.046 * (u - 0.5)
        pos = mix(pos, aim, 0.074 * u)
    elif k == "bed":
        pos[2] -= 0.037 * u
    elif k == "entry":
        pos[0] += 0.596 * u
    elif k == "mortified":
        pos = mix(pos, aim, 0.18 * u)
        aim[1] += 0.052 * u
    elif k in ("side", "duo"):
        pos[2] -= 0.013 * u
    elif k == "cream":
        pos[0] += 0.024 * (1 - u)
        aim[1] += 0.032 * (0.5 - u)
    elif k == "pick":
        pos[0] -= 0.356 * u
    elif k == "call":
        pos[0] += 0.005 * u
        aim[1] += 0.015 * cos(0.088 * f)
    elif k == "both":
        pos[2] -= 0.061 * u
        aim[1] += 0.012 * u
    elif k == "blade":
        pos[2] += 0.057 * u
    elif k == "tee":
        aim[1] += 0.057 * (0.5 - u)
    else:
        pos[0] += 0.056 * (u - 0.5)
        pos = mix(pos, aim, 0.042 * u)
    if s["id"] == "privacy":
        pos[1] += 0.032
        pos[0] += 0.074
    if s["id"] == "early":
        pos[0] += 0.286 * (1 - u)
        pos[1] -= 0.142 * (1 - u)
        pos[2] += 0.182 * (1 - u)
        aim[1] += 0.016
    if s["location"] == "coupe":
        pos[1] += 0.002 * sin(f * 0.31)
    return pos, aim, s["vfov"]


def render(f, custom=None):
    b = Batch()
    sh = cut[f]
    s = sh["id"]
    place = sh["location"]
    static = []
    if "interior" in pr:
        pr["interior"].value = {"coupe": 1, "shop": 2, "bedroom": 3}.get(place, 0)
        pr["phase"].value = (f - start["pickup"]) * 0.105
    if place == "shop":
        stage.direction = (-0.79, 0.56, 0.85)
        stage.ambient = (0.512, 0.502, 0.511)
        stage.keycolor = (0.571, 0.517, 0.412)
        stage.warmth = 0.37
        static = [shop]
        curtain(b, ease(f, start["draw"], start["draw"] + 18) if f >= start["draw"] else 0.55)
        if f < start["draw"]:
            coat(b, *hanger(f), cloth["G"])
        if s not in ("letters", "draw"):
            for w in "MG":
                person(b, w, f)
    elif place == "bedroom":
        day = ease(f, start["hours"], start["noon"] - 8)
        stage.direction = (-0.54 + 1.02 * day, 1, 0.312)
        stage.ambient = tuple(mix([0.36, 0.391, 0.51], [0.44, 0.445, 0.462], day))
        stage.keycolor = tuple(mix([0.268, 0.239, 0.214], [0.518, 0.451, 0.317], day))
        stage.warmth = 0.2
        static = [bed]
        bedside(b, f)
        person(b, "M", f)
        if cat_in <= f < wake_origin + 62:
            tabby.cat(b, *cat_pose(f))
    else:
        stage.direction = (-0.84, 0.61, 0.733)
        stage.ambient = (0.546, 0.528, 0.546)
        stage.keycolor = (0.487, 0.45, 0.423)
        stage.warmth = 0.14
        if place == "coupe":
            for w in "MG":
                person(b, w, f)
            static = [car, lining, driver, passenger, wheel]
    pos, aim, l = lenses[f] if custom is None else custom
    shadow.cast(b, aim)
    screen.start()
    camera(pos, aim, l)
    if place == "curb":
        world.draw((2.78, 0, 93))
        auto.draw((0, 0, -3.4 * (1 - ease(f, start["curb"] - 10, start["curb"] + 18))))
    if place == "coupe":
        travel = (f - start["pickup"]) * 0.117
        world.draw((1.685 + 0.12 * cos(0.032 * f), 0, 122 - travel))
    for a in static:
        a.draw()
    b.draw()
    pic = screen.read()
    b.release()
    return pic


def data():
    global curves, lenses
    curves = {w: [motion(w, f) for f in range(N)] for w in "MG"}
    lenses = [lens(f, s) for f, s in enumerate(cut)]


def log():
    dump(
        "part7/cameras.json",
        dict(
            columns="shot x y z aimX aimY aimZ vFov".split(),
            frames=[[cut[f]["id"], *np.r_[p, t, l].round(6)] for f, (p, t, l) in enumerate(lenses)],
        ),
    )
    dump(
        "part7/animation.json",
        dict(
            columns="x y z bx by bz pitch yaw roll jaw fric round wide smile blink brow gazeX gazeY".split(),
            actors={w: np.round(c, 6).tolist() for w, c in curves.items()},
            bedsidePhone=[
                dict(xyz=P.round(6).tolist(), orientation=L.round(6).tolist(), display=label)
                for f in range(start["curb"])
                for P, L, label in [handset(f, curves["M"][f])]
            ],
            cat=[
                dict(frame=f, xyz=list(a[0]), angles_and_pose=list(a[1:]))
                for f in range(cat_in, wake_origin + 62)
                for a in [cat_pose(f)]
            ],
            wheelDegrees=[round(steer(f), 6) for f in range(N)],
            hanger=[np.round(hanger(f)[0], 6).tolist() for f in range(N)],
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
    im.save("out/part7/" + os.getenv("L", "test") + ".jpg", quality=96)
