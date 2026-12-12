"""shotlist.py - the corner film re-cut on the same action, with new cameras.

The action (car, driver, man, door, crowd) is NOT rebuilt here: kit/blocking.py's build() is
imported and its per-frame world state is copied.  Only the camera changes, so every new shot
plays the same performance the first film already solved - a re-shoot from more angles, not a
new animation.

18 shots, 1.0-4.5 s each (mean 2.7 s), where the first cut had 3 shots averaging 19 s.
Each camera move is short and lands (a 20 cm push, a dolly that settles with the car, a 1.5 m
crane drop), and every camera carries a small hand-held wobble, because a locked-off render
reads as CGI.

Usage: python3 kit/shotlist.py      writes dynamic/blocking.json + a framing report.

The car, in sculta coords (x east-west, y north, z up):
    parked centre (-3.30, 72.00), nose south at y 69.68, rear at 74.32,
    flank (kerb side) x -4.29, door hinge (-4.26, 71.60), door opening y 71.6-72.4,
    open door leaf swings back to x -4.07..-4.93, y 72.6-73.2.
The man:
    waits at (-7.05, 69.02) on the west pavement, walks north to (-4.60, 72.20),
    sits at (-3.72, 72.05).  Standing eye 1.68 m, seated eye 1.06 m.
Free space for cameras is the road (|x| < 5.2) and the pavements (5.2 < |x| < 7.0): the
facades are at |x| = 7.0, so a camera west of -7.0 is inside a building.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import blocking as B                                       # noqa: E402

FPS = 30

def F(x, y, h):
    """sculta (x east-west, y north, z up) -> raea (x, y up, z)."""
    return (x, h, -y)

def vadd(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])

def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)

def point(spec, g, S):
    """a world point at source frame g.  spec is ('abs', P) or ('rel', who, D)."""
    if spec[0] == "abs":
        return spec[1]
    who, d = spec[1], spec[2]
    m = S["man"][g]
    seated = m["pos"][1] < 0.05
    if who == "car":
        base = S["car"][g][:3]
    elif who == "man":
        base = m["pos"]
    elif who == "head":
        base = (m["pos"][0], m["pos"][1] + (1.06 if seated else 1.68), m["pos"][2])
    else:
        raise ValueError(who)
    return vadd(tuple(base), d)

def shake(i, seed, amp, dist=6.0):
    """slow hand-held wobble: two incommensurate drifts, in metres on the camera and a
    proportional nudge on the aim, so the frame breathes rather than sliding."""
    s = seed * 2.399
    a = math.sin(i * 0.0971 + s) + 0.55 * math.sin(i * 0.2313 + 2.1 * s)
    b = math.sin(i * 0.0837 + 1.7 * s) + 0.55 * math.sin(i * 0.1949 + 3.3 * s)
    c = math.sin(i * 0.0613 + 2.9 * s) + 0.55 * math.sin(i * 0.1571 + 0.7 * s)
    dp = (a * amp, b * amp * 0.6, c * amp)
    dt = (a * amp * 0.00022 * dist, b * amp * 0.00022 * dist, c * amp * 0.00022 * dist)
    return dp, dt

SHOTS = [
    dict(name="arrive_detail", src=60, dur=45, lens=(50, 50), shake=0.008,
         cam=("abs", F(-5.75, 120.0, 0.42)),
         tgt=("rel", "car", (0, 0.62, 0)),
         note="low by the west kerb: the car comes down the lane and sweeps past the lens"),

    dict(name="wait_face", src=105, dur=75, lens=(85, 95), shake=0.006,
         cam=("move", F(-5.70, 70.70, 1.58), F(-5.95, 70.35, 1.62)),
         tgt=("rel", "head", (0.02, -0.04, 0.03)),
         note="85->95 on his face, three-quarter, 25 cm push: the first real look at him"),

    dict(name="arrive_wide", src=180, dur=90, lens=(26, 26), shake=0.009,
         cam=("abs", F(5.30, 66.20, 1.35)),
         tgt=("move", F(-6.90, 69.20, 1.25), F(-5.30, 70.60, 1.15)),
         note="across the street: car enters left and stops at the kerb, the man holds still"),

    dict(name="rear_quarter", src=270, dur=75, lens=(24, 24), shake=0.008,
         cam=("abs", F(1.85, 77.60, 2.10)),
         tgt=("move", F(-4.90, 71.30, 1.05), F(-5.35, 70.90, 1.00)),
         note="from the north-east, the car's rear three-quarter with the man beyond it"),

    dict(name="kerb_wait", src=345, dur=75, lens=(30, 30), shake=0.009,
         cam=("move", F(-6.90, 65.00, 1.02), F(-6.75, 65.45, 1.06)),
         tgt=("rel", "head", (0.35, -0.30, 0.0)),
         note="low on the pavement: he waits, the car at the kerb in one frame"),

    dict(name="high_wait", src=420, dur=90, lens=(32, 34), shake=0.012,
         cam=("move", F(0.90, 77.80, 5.10), F(0.30, 77.20, 4.70)),
         tgt=("move", F(-4.70, 71.40, 0.90), F(-5.20, 70.90, 0.85)),
         note="four storeys up, looking down the street at the car and the wait"),

    dict(name="walk_low", src=510, dur=75, lens=(35, 35), shake=0.010,
         cam=("abs", F(-5.40, 65.60, 0.56)),
         tgt=("rel", "head", (0.0, -0.42, 0.0)),
         note="low from the crossing; he starts to walk and comes past the lens"),

    dict(name="walk_track", src=585, dur=90, lens=(40, 40), shake=0.008,
         cam=("rel", "man", (3.10, 1.30, 0.20)),
         tgt=("rel", "head", (0.0, -0.16, 0.0)),
         note="camera in the road, walking him north: a profile with the street running behind"),

    dict(name="walk_wide", src=675, dur=75, lens=(30, 30), shake=0.009,
         cam=("abs", F(4.55, 67.60, 1.50)),
         tgt=("move", F(-6.40, 70.60, 1.05), F(-5.40, 71.60, 1.00)),
         note="from the east pavement, he crosses the frame to the car: geography beat"),

    dict(name="reach_insert", src=750, dur=75, lens=(45, 45), shake=0.006,
         cam=("abs", F(-6.70, 69.20, 1.55)),
         tgt=("abs", F(-4.50, 71.90, 1.05)),
         note="100 mm insert on his hand at the handle while the door swings open"),

    dict(name="door_open", src=820, dur=55, lens=(40, 40), shake=0.007,
         cam=("abs", F(-6.45, 70.75, 1.30)),
         tgt=("abs", F(-3.90, 72.10, 1.06)),
         note="through the open door as he folds into the seat, the leaf framing the right"),

    dict(name="slam", src=875, dur=30, lens=(35, 35), shake=0.005,
         cam=("abs", F(-6.70, 69.90, 1.35)),
         tgt=("abs", F(-4.40, 72.10, 0.95)),
         note="one second, tight on the door edge: the loudest sound on the clearest image"),

    dict(name="pull_away", src=900, dur=75, lens=(30, 30), shake=0.010,
         cam=("rel", "car", (-3.15, 1.20, 0.35)),
         tgt=("rel", "car", (0.05, 0.82, 0.0)),
         note="running the west pavement beside the car as it pulls out and goes"),

    dict(name="passenger_win", src=975, dur=90, lens=(85, 85), shake=0.008,
         cam=("rel", "car", (-2.55, 1.14, -0.25)),
         tgt=("rel", "head", (0.0, -0.04, 0.0)),
         note="85 through the passenger window, tracking: his face against the passing street"),

    dict(name="cross_lens", src=1065, dur=90, lens=(24, 24), shake=0.011,
         cam=("abs", F(-5.90, 1.20, 0.36)),
         tgt=("abs", F(-3.55, -2.60, 0.78)),
         note="camera on the asphalt; the car comes at the lens and fills the frame"),

    dict(name="high_pass", src=1155, dur=120, lens=(28, 28), shake=0.013,
         cam=("rel", "car", (1.30, 8.40, 2.60)),
         tgt=("rel", "car", (-0.20, 0.35, 0.20)),
         note="crane height, tracking down onto the roof as it runs the empty street"),

    dict(name="recede", src=1275, dur=120, lens=(28, 28), shake=0.010,
         cam=("abs", F(-6.20, -1.50, 1.72)),
         tgt=("rel", "car", (0.10, 0.55, 0.0)),
         note="held from the pavement: it drives away and the street closes behind it"),

    dict(name="final_wide", src=1395, dur=135, lens=(20, 20), shake=0.011,
         cam=("abs", F(-4.60, -2.60, 1.78)),
         tgt=("abs", F(-2.40, 24.00, 1.30)),
         note="the last wide: the car gets small, the street stays"),
]

BLACK = dict(name="black", src=1650, dur=45, lens=(20, 20), shake=0.0,
             cam=("abs", F(-4.0, 0.0, 1.7)), tgt=("abs", F(-4.0, 10.0, 1.6)),
             note="cut to black")

def evaluate(sh, i, S):
    g = min(sh["src"] + i, len(S["cam"]) - 1)
    cam_spec, tgt_spec = sh["cam"], sh["tgt"]
    k = smooth(i / max(1, sh["dur"] - 1))
    if cam_spec[0] == "move":
        c = tuple(a + (b - a) * k for a, b in zip(cam_spec[1], cam_spec[2]))
    else:
        c = point(cam_spec, g, S)
    if tgt_spec[0] == "move":
        t = tuple(a + (b - a) * k for a, b in zip(tgt_spec[1], tgt_spec[2]))
    else:
        t = point(tgt_spec, g, S)
    lens = sh["lens"][0] + (sh["lens"][1] - sh["lens"][0]) * k
    if sh["shake"]:
        dist = math.dist(c, t)
        dp, dt = shake(i, (sum(sh["name"].encode()) % 97) + 1, sh["shake"], dist)
        c = vadd(c, dp)
        t = vadd(t, dt)
    return g, c, t, lens

DEPART = ("pull_away", "passenger_win", "cross_lens", "high_pass", "recede",
          "final_wide", "black")

def build():
    S = B.build()
    shots, cam, car, man, driver, door, drvpos = [], [], [], [], [], [], []
    crowd = {k: [] for k in S["crowd"]}

    for sh in SHOTS + [BLACK]:
        start = len(cam)
        lag = None
        for i in range(sh["dur"]):
            g, c, t, lens = evaluate(sh, i, S)

            lag = t if lag is None else tuple(l + (x - l) * 0.12 for l, x in zip(lag, t))
            t = lag
            clag = c if i == 0 else tuple(l + (x - l) * 0.2 for l, x in zip(clag, c))
            c = clag
            cam.append({"cam": list(c), "target": list(t), "shot": len(shots),
                        "lens": lens, "man_visible": True, "car_visible": True})
            car.append(list(S["car"][g]))
            man.append(dict(S["man"][g]))
            driver.append(S["driver"][g])
            door.append(0.0 if sh["name"] in DEPART else S["door"][g])
            drvpos.append(list(S["driver_pos"][g]))
            for k in crowd:
                crowd[k].append(dict(S["crowd"][k][g]))
        shots.append({"name": sh["name"], "from": start, "dur": sh["dur"],
                      "lens": float(sh["lens"][1])})

    return {"fps": FPS, "frames": len(cam), "shots": shots, "cam": cam, "car": car,
            "man": man, "driver": driver, "crowd": crowd, "door": door,
            "driver_pos": drvpos, "cast": S["cast"], "car_box": S["car_box"]}

def report(data):
    """framing: where the man's head and the car land, as fractions of the 9:16 frame."""
    W, H = 720.0, 1280.0
    print("shot              t     head x,y (0-1)   man h%  car w%  lens  cam-in-solid")
    for sh in data["shots"]:
        for frac in (0.0, 0.5, 0.95):
            f = sh["from"] + int(frac * (sh["dur"] - 1))
            c = data["cam"][f]
            m = data["man"][f]["pos"]
            head = (m[0], m[1] + (1.70 if m[1] > 0.05 else 1.12), m[2])
            p = B.project(head, c["cam"], c["target"], c["lens"])
            bm = B.box_on_screen(data, f, (m[0], m[1], m[2]), 0.30, 1.80)
            cp = data["car"][f]
            bc = B.box_on_screen(data, f, (cp[0], cp[1], cp[2]), 0.99, 1.22, 2.33, cp[3])
            hx = "   -    " if not p else "%5.2f %5.2f" % (p[0] / W, p[1] / H)
            mh = "  -  " if not bm else "%5.2f" % ((bm[3] - bm[1]) / H)
            cw = "  -  " if not bc else "%5.2f" % ((bc[2] - bc[0]) / W)
            cam = c["cam"]
            inside = ""
            if abs(cp[0] - cam[0]) < 1.0 and abs(cp[2] - cam[2]) < 2.35 and cam[1] < 1.25:
                inside = "CAR"
            if abs(cam[0]) > 6.95:
                inside += " FACADE"
            print("%-16s %4.1f  %s     %s  %s   %4.1f  %s" %
                  (sh["name"], frac * sh["dur"] / FPS, hx, mh, cw, c["lens"], inside))
    print("frames %d  = %.2f s   shots %d   mean shot %.2f s" %
          (data["frames"], data["frames"] / FPS, len(data["shots"]),
           sum(s["dur"] for s in data["shots"]) / len(data["shots"]) / FPS))

def main():
    data = build()
    out = os.path.join(ROOT, "dynamic", "blocking.json")
    with open(out, "w") as f:
        json.dump(data, f)
    print("wrote %s (%d frames, %.0f KB)" % (out, data["frames"],
                                             os.path.getsize(out) / 1024))
    report(data)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
