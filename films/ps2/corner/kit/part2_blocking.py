"""part2_blocking.py - The Corner, Part 2: per-frame blocking from storyboard/storyboard.json.

Writes part2/blocking.json (scene coords: y up, the street along z, the car's nose at +z).
Shot timing comes from the board only (frames, start_s); nothing here re-times a shot.
"""
import json, math, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
B = json.load(open(os.path.join(ROOT, "storyboard", "storyboard.json")))
FPS, N = B["fps"], B["frames"]
SH = B["shots"]

PARK = (-3.3, 0.0, -72.0)
PAVE_Y = 0.167
STAND_Y = PAVE_Y + 0.80
SEAT_Y, SEAT_Z = 0.2737, -0.04
MARV_SEAT, GUS_SEAT = (-0.42, SEAT_Y, SEAT_Z), (0.42, SEAT_Y, SEAT_Z)
MARV_EYE, GUS_EYE = (-0.426, 1.06, -0.23), (0.414, 1.06, -0.23)
RADIO = (0.0, 0.72, 0.372)
HINGE, DOOR_OPEN = (-0.955, 0.0, 0.4), 62.0

D = (-7.392, -69.594)
NRM = (0.7071, 0.7071)
TAN = (-0.7071, 0.7071)
DOOR_YAW = math.atan2(-NRM[0], -NRM[1])

DRIVE_V = 6.0
ARRIVE_S, STOP_S = 24.8, 26.4
DECEL = DRIVE_V * (STOP_S - ARRIVE_S) / 2


def club(n=0.0, t=0.0, y=0.0):
    return (D[0] + n * NRM[0] + t * TAN[0], y, D[1] + n * NRM[1] + t * TAN[1])


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def car_z(s):
    if s >= STOP_S:
        return PARK[2]
    if s >= ARRIVE_S:
        u = (s - ARRIVE_S) / (STOP_S - ARRIVE_S)
        return PARK[2] - DECEL * (1 - u) ** 2
    return PARK[2] - DECEL - DRIVE_V * (ARRIVE_S - s)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def face(frm, to):
    return math.atan2(to[0] - frm[0], to[2] - frm[2])


CLUB_LOOK = club(0.0, 0.0, 0.0)

SHOTS = {
    "01": dict(frame="car", cam=(0.0, 0.97, 1.12), tgt=(0.0, 0.90, -0.25), marv="sit", gus="sit"),
    "02": dict(frame="car", cam=(-0.05, 1.19, 0.30), tgt=add(MARV_EYE, (0, -0.06, 0)), marv="sit", gus="sit", side=1),
    "03": dict(frame="car", cam=(0.10, 1.06, 0.30), tgt=MARV_EYE, marv="sit", gus="sit", side=-1),
    "04": dict(frame="car", cam=(-0.05, 0.88, 0.30), tgt=add(GUS_EYE, (0, -0.04, 0)), marv="sit", gus="sit", side=1),
    "05": dict(frame="car", cam=(-0.12, 1.19, 0.25), tgt=MARV_EYE, marv="sit", gus="sit", side=-1),
    "06": dict(frame="car", cam=(0.00, 1.07, 0.33), tgt=GUS_EYE, marv="sit", gus="sit", side=-1),
    "07": dict(frame="car", cam=(0.12, 0.88, 0.34), tgt=add(GUS_EYE, (0, -0.04, 0)), marv="sit", gus="sit", side=1),
    "08": dict(frame="car", cam=(-0.05, 1.06, 0.33), tgt=MARV_EYE, marv="sit", gus="sit", side=1),
    "09": dict(frame="car", cam=(0.30, 1.17, 0.05), tgt=(-0.426, 1.00, -0.23), marv="sit", gus="sit"),
    "10": dict(frame="car", cam=(-0.20, 1.06, 0.30), tgt=GUS_EYE, marv="sit", gus="sit"),
    "11": dict(frame="world", cam=(-5.7, 0.40, -65.5), tgt=(-3.3, 0.85, -74.0), marv="sit", gus="sit"),
    "12": dict(frame="world", cam=(-6.3, 1.60, -70.4), tgt=(-3.6, 1.10, -72.0), marv="stand_12", gus="sit", door=DOOR_OPEN),
    "13": dict(frame="world", cam=club(1.3, 1.9, 0.45), tgt=club(0.45, 0.0, 1.50), marv="stand_club", gus="sit", door=DOOR_OPEN),
    "14": dict(frame="car", cam=(-0.35, 1.19, 0.25), tgt=GUS_EYE, gus="sit", side=-1, door=DOOR_OPEN),
    "15": dict(frame="world", cam=club(1.7, -1.6, 1.60), tgt=club(0.45, 0.0, 1.45), marv="stand_club", gus="sit", door=DOOR_OPEN),
    "16": dict(frame="car", cam=(0.25, 0.86, 0.36), tgt=(0.42, 1.05, -0.25), gus="sit", door=DOOR_OPEN),
    "17": dict(frame="car", cam=(0.00, 1.06, 0.32), tgt=GUS_EYE, gus="sit", side=-1, door=DOOR_OPEN),
    "18": dict(frame="car", cam=(0.20, 1.19, 0.30), tgt=GUS_EYE, gus="sit", side=1, door=DOOR_OPEN),
    "19": dict(frame="world", cam=(-2.4, 1.60, -67.8), tgt=(-5.6, 1.20, -71.4), marv="stand_kerb", gus="stand_kerb", door=DOOR_OPEN),
    "20": dict(frame="world", cam=(-5.6, 0.45, -68.4), tgt=(-4.7, 0.95, -72.4), marv="stand_kerb2", gus="stand_slam", door="slam"),
    "21": dict(frame="world", cam=club(-0.15, -1.40, 2.90), tgt=club(-1.8, 0.10, 0.90), marv="stand_in", gus="stand_in", door=0.0, inside=True),
    "22": dict(frame="car", cam=(-0.01, 0.84, -0.12), tgt=(-0.01, 0.725, 0.372), door=0.0, fade=12),
}

SLAM_S = 50.4


def figures(spec, s, u, car):
    out = {}
    for who in ("marv", "gus"):
        k = spec.get(who)
        if not k:
            continue
        if k == "sit":
            seat = MARV_SEAT if who == "marv" else GUS_SEAT
            out[who] = dict(pose="sit_car", pos=list(add(car, seat)), yaw=0.0)
            continue
        if k == "stand_12":
            p = (-5.3, STAND_Y, -71.3)
            out[who] = dict(pose="stand_door", pos=list(p), yaw=math.pi / 2)
        elif k == "stand_club":
            p = club(0.45, 0.0, STAND_Y)
            out[who] = dict(pose="stand_door", pos=list(p), yaw=0.15)
        elif k == "stand_kerb":
            p = (-5.6, STAND_Y, -70.6) if who == "marv" else (-5.35, STAND_Y, -72.85)
            out[who] = dict(pose="stand_door", pos=list(p), yaw=face(p, CLUB_LOOK))
        elif k == "stand_kerb2":
            p = (-6.3, STAND_Y, -70.4)
            out[who] = dict(pose="stand_door", pos=list(p), yaw=face(p, CLUB_LOOK))
        elif k == "stand_slam":
            a = ease((s - (SLAM_S - 0.6)) / 0.6)
            p = (-5.40 + 0.30 * a, STAND_Y, -72.90 + 0.20 * a)
            out[who] = dict(pose="stand_door", pos=list(p), yaw=0.927)
        elif k == "stand_in":
            walk = 0.35 * u
            p = club(-1.5 - walk, 0.25, STAND_Y) if who == "marv" else club(-1.05 - walk, -0.30, STAND_Y)
            out[who] = dict(pose="stand_door", pos=list(p), yaw=DOOR_YAW)
    return out


def door_angle(spec, s):
    d = spec.get("door", 0.0)
    if d != "slam":
        return float(d)
    a = (s - (SLAM_S - 0.6)) / 0.6
    if a <= 0:
        return DOOR_OPEN
    if a >= 1:
        return 0.0
    return DOOR_OPEN * (1 - a * a)


def club_door(spec, u):
    if not spec.get("inside"):
        return 0.0
    return 80.0 * (1 - ease(u / 0.78))


def jitter(f, amp):
    return (amp * math.sin(f * 0.12), amp * 0.7 * math.sin(f * 0.09 + 2.0), amp * 0.5 * math.sin(f * 0.07 + 0.4))


def main():
    frames, shots = [], []
    for sh in SH:
        f0 = round(sh["start_s"] * FPS)
        n = sh["frames"]
        spec = SHOTS[sh["id"]]
        shots.append(dict(id=sh["id"], name=sh["name"], from_=f0, dur=n, lens=sh["camera"]["lens_mm"],
                          height=sh["camera"]["height"], mirrored=sh["camera"].get("mirrored", False)))
        for i in range(n):
            f = f0 + i
            s = f / FPS
            u = i / max(1, n - 1)
            car = (PARK[0], 0.0, car_z(s))
            cam, tgt = spec["cam"], spec["tgt"]
            push = 1.05 - 0.05 * u
            cam = tuple(t + (c - t) * push for c, t in zip(cam, tgt))
            if spec["frame"] == "car":
                cam, tgt = add(car, cam), add(car, tgt)
                amp = 0.0015 if s < STOP_S else 0.0006
            else:
                amp = 0.004
            cam = add(cam, jitter(f, 0.0))
            side = spec.get("side", 0)
            if side:
                fx, fz = tgt[0] - cam[0], tgt[2] - cam[2]
                L = math.hypot(fx, fz) or 1.0
                rx, rz = -fz / L, fx / L
                dist = math.dist(cam, tgt)
                k = -side * 0.07 * dist
                tgt = (tgt[0] + rx * k, tgt[1], tgt[2] + rz * k)
            fade = 1.0
            if spec.get("fade"):
                left = n - 1 - i
                fade = min(1.0, left / spec["fade"])
            frames.append(dict(
                shot=sh["id"], cam=[round(v, 7) for v in cam], tgt=[round(v, 7) for v in tgt],
                lens=sh["camera"]["lens_mm"], car=[round(v, 7) for v in car],
                door=round(door_angle(spec, s), 3), club_door=round(club_door(spec, u), 3),
                figs=figures(spec, s, u, car), inside=bool(spec.get("inside")),
                radio=s < SLAM_S, fade=round(fade, 3)))
    assert len(frames) == N, (len(frames), N)
    out = dict(fps=FPS, frames=N, width=B["format"]["width"], height=B["format"]["height"],
               shots=[{**x, "from": x.pop("from_")} for x in shots], frame=frames,
               club=dict(door=list(club(0, 0, 0)), yaw=DOOR_YAW, nrm=list(NRM), tan=list(TAN)),
               radio=list(RADIO), hinge=list(HINGE), park=list(PARK), slam_s=SLAM_S)
    os.makedirs(os.path.join(ROOT, "part2"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "part2", "blocking.json"), "w"))
    for x in out["shots"]:
        print("%s %-11s f%04d +%3d  %s %dmm%s" % (x["id"], x["name"], x["from"], x["dur"], x["height"], x["lens"],
                                                 " mirrored" if x["mirrored"] else ""))
    sl = [i for i in range(1, N) if frames[i]["door"] == 0.0 and frames[i - 1]["door"] > 0.0]
    print("frames %d; car door shut (slam) at f%s = %.3f s; car stops at %.2f s" % (N, sl, sl[0] / FPS if sl else -1, STOP_S))


if __name__ == "__main__":
    main()
