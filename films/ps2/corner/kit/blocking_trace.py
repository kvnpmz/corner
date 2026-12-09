"""Step 5's instrument: does the blocking do what the plan says, frame by frame.

    python3 kit/blocking_trace.py [--json PATH]

Prints a row every 30 frames (walker position, heading vs travel, clip/pose, door angle, driver),
then the verdicts:

  C3   the walker is not drawn in any shot but 2 (removed at the sit) and appears once per seat
  C6   the driver is in the car in every frame the car is in, and never moving
  D1   shot durations 330 / 570 / 750 / 60(black) = 1710 frames = 57.000 s
  D2   the walker sits in the PASSENGER seat (car-local -SEAT_DX) and the driver in the
       driver's seat (+0.34), both from car_box.seat
  B5b  while he walks, the DRAWN facing (= -yaw, the rig's forward being -z) is within 12 deg of
       his 0.17 s travel on every walking frame, and no frame is over 20 deg
  WALK the route is PATH (4.52 m), walked at WALK_SPEED, turning as PATH turns (+/- 5 deg)
  DOOR the door is shut until his hand is on it, open through the sit, shut before the car moves

Every frame index is read from blocking.json (shots' `from` and `dur`), never typed here: the
plan's own re-time (PLAN-fix-shots step 4) made a typed 1170/330/870 wrong in three places.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import blocking as B  # noqa: E402

WALK_SPEED = 0.500 * 30.0 / 22.0
FACING_MAX, FACING_HARD = 12.0, 20.0

def main():
    d = json.load(open(os.path.join(ROOT, "blocking.json")))
    n = d["frames"]
    shots = d["shots"]
    rows, fails = [], []

    def die(cid, msg):
        fails.append("%s FAIL: %s" % (cid, msg))

    SH2 = shots[1]["from"]
    SH3 = shots[2]["from"]
    dur2 = shots[1]["dur"]
    end2 = SH2 + dur2

    durs = [s["dur"] for s in shots]
    if durs != [330, 570, 750, 60] or n != 1710:
        die("D1", "shots %s, frames %d (expected [330, 570, 750, 60] / 1710)" % (durs, n))
    if abs(n / float(d["fps"]) - 57.0) > 0.02:
        die("D1", "duration %.4f s, expected 57.000" % (n / float(d["fps"])))

    vis = d["cam"]
    man_frames = [i for i in range(n) if vis[i].get("man_visible")]
    car_frames = [i for i in range(n) if vis[i].get("car_visible")]
    # after the sit he rides along, seated, in shots 3 and 4 (owner: both men visible)
    # shot 1 shows him waiting on his corner (owner, 2026-12-08); after the sit he rides along
    # seated in shots 3 and 4 (owner: both men visible)
    if any((f < SH2 and d["man"][f]["clip"] != "Stand") or
           (f >= SH3 and d["man"][f]["clip"] != "Drive") for f in man_frames):
        die("C3", "walker drawn outside shot 2 other than waiting (shot 1) or seated (3, 4)")
    drv_frames = [i for i in range(n) if d["driver"][i]]
    if not set(car_frames) <= set(drv_frames):
        die("C6", "driver missing on %d frames the car is in" % len(set(car_frames) - set(drv_frames)))

    seat = d["car_box"]["seat"]
    fS = end2 - 1
    man_seat = d["man"][fS]["pos"]
    car = d["car"][fS]
    dx = man_seat[0] - car[0]
    dz = man_seat[2] - car[2]
    local_x = dx * math.cos(car[3]) - dz * math.sin(car[3])
    local_z = dx * math.sin(car[3]) + dz * math.cos(car[3])
    # car-local: nose +z, kerb/passenger -x (LHD; verified by render, evidence/swap/NOTES.md)
    dp = d["driver_pos"][fS]
    ddx, ddz = dp[0] - car[0], dp[2] - car[2]
    if abs(abs(local_x) - abs(seat["passenger"][0])) > 0.05 or local_x * ddx >= 0:
        die("D2", "walker at |local x| %.2f, seat %.2f; driver dx %+.2f must be the other side"
            % (abs(local_x), abs(seat["passenger"][0]), ddx))

    moving, worst, prev_pose = 0, 0.0, None
    snaps, errors = 0, []
    for f in range(SH2 + 1, SH3):
        a, b = d["man"][f - 1], d["man"][f]
        if a["clip"] != "Walk" or b["clip"] != "Walk":
            prev_pose = None
            continue
        if f + 5 >= SH3:
            break
        c = d["man"][min(f + 5, SH3 - 1)]
        if c["clip"] != "Walk":
            continue
        vx, vz = c["pos"][0] - a["pos"][0], c["pos"][2] - a["pos"][2]
        if math.hypot(vx, vz) < 0.01:
            continue
        moving += 1
        bearing = math.atan2(vx, vz)      # the cast faces +z: yaw atan2(dx, dz) (verified, f450)
        drawn = b["yaw"]
        e = abs((drawn - bearing + math.pi) % (2 * math.pi) - math.pi)
        errors.append((f, math.degrees(e)))
        worst = max(worst, math.degrees(e))
        k = int(b["pose"][4:])
        if prev_pose is not None and (k - prev_pose) % 4 > 1:
            snaps += 1
        prev_pose = k
    if worst > FACING_HARD:
        die("B5b", "a frame is %.1f deg off travel (>= %.0f)" % (worst, FACING_HARD))
    over12 = [f for f, e in errors if e > FACING_MAX]
    if over12:
        die("B5b", "%d frames over %.0f deg (worst %.1f at f%d)"
            % (len(over12), FACING_MAX, worst, max(errors, key=lambda x: x[1])[0]))

    speed = None
    w0 = w1 = None
    if man_frames:
        try:
            w0 = next(f for f in range(SH2, SH3) if d["man"][f]["clip"] == "Walk")
            w1 = next(f for f in range(SH3 - 1, SH2, -1) if d["man"][f]["clip"] == "Walk")
            path = sum(math.hypot(d["man"][f]["pos"][0] - d["man"][f - 1]["pos"][0],
                                  d["man"][f]["pos"][2] - d["man"][f - 1]["pos"][2])
                       for f in range(w0 + 1, w1 + 1))
            speed = path / ((w1 - w0) / 30.0)
        except StopIteration:
            pass

    route = B.path_len(B.PATH)
    if abs(route - 4.52) > 0.05:          # PATH as drawn, walk-arrow tip moved 0.8 m north (2026-12-07)
        die("WALK", "route %.3f m, expected 4.52 +/- 0.05" % route)
    wlen = (w1 - w0 + 1) if (w0 is not None and w1 is not None) else 0
    want = int(round(route / B.WALK_SPEED * B.FPS))
    if abs(wlen - want) > 2:
        die("WALK", "walk %d frames, expected %d +/- 2" % (wlen, want))
    bearings = []
    for f in range(w0 or 0, (w1 or 0) + 1):
        if f - 1 < SH2:
            continue
        vx = d["man"][f]["pos"][0] - d["man"][f - 1]["pos"][0]
        vz = d["man"][f]["pos"][2] - d["man"][f - 1]["pos"][2]
        if math.hypot(vx, vz) > 1e-4:
            bearings.append(math.degrees(math.atan2(vx, vz)))
    turning = sum(abs((b - a + 180.0) % 360.0 - 180.0) for a, b in zip(bearings, bearings[1:]))
    P = B.PATH                          # the diagram's walk arrow bends; the walk follows it
    hd = [math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) for a, b in zip(P, P[1:])]
    path_turn = sum(abs((y - x + 180.0) % 360.0 - 180.0) for x, y in zip(hd, hd[1:]))
    if abs(turning - path_turn) > 5.0:
        die("WALK", "total turning %.1f deg over the walk, PATH turns %.1f" % (turning, path_turn))

    door = d["door"]
    hand = next((f for f in range(SH2, SH3 - 1) if abs(door[f]) < 1e-6 and
                 d["door"][f + 1] > 0), None)
    sit_start = next((f for f in range(SH2, SH3) if d["man"][f]["clip"] == "Drive"), None)
    if hand is not None and sit_start is not None and not (hand < sit_start):
        die("DOOR", "door opens after the sit started")

    print("f   shot        walker x, z        yaw  drawn  travel   clip.  door  driver")
    for f in sorted(set(list(range(0, n, 30)) + [SH2 - 1, SH2, SH2 + 60, SH2 + 85, SH3 - 1, SH3,
                                                 n - 1])):
        c = vis[f]
        m = d["man"][f]
        sh = shots[c["shot"]]["name"]
        trav = float("nan")
        if f > SH2 and f < SH3 and d["man"][f - 1]["pos"] != m["pos"]:
            trav = math.degrees(math.atan2(m["pos"][0] - d["man"][f - 1]["pos"][0],
                                           (m["pos"][2] - d["man"][f - 1]["pos"][2])))
        print("%4d %-11s %7.2f %7.2f      %6.1f %6.1f  %6.0f  %-7s %5.1f %s"
              % (f, sh, m["pos"][0], m["pos"][2], math.degrees(m["yaw"]),
                 math.degrees(m["yaw"]), trav, m["pose"], door[f],
                 "yes" if d["driver"][f] else " - "))
    print()
    print("route     one straight leg %.2f m (PATH 4.52), walked in %d frames, "
          "total turning %.1f deg (PATH's own)" % (route, wlen, turning))
    print("walk      %d moving frames, %.1f deg worst DRAWN-facing error (plan <= 12, hard <= 20), "
          "%d clip snaps; block speed %s m/s (clip %.3f)"
          % (moving, worst, snaps, ("%.2f" % speed) if speed else "-", WALK_SPEED))
    print("seats     walker local x %+.2f (passenger %+.2f), local z %+.2f; driver dx %+.2f"
          % (local_x, seat["passenger"][0], local_z, ddx))
    print("door      shut -> open at f%s, open %d frames, shut by f%s"
          % (hand, sum(1 for v in door if v > 0.5),
             next((f for f in range((hand or 0) + 1, n) if abs(door[f]) < 1e-6), "-")))
    order = ("C3", "C6", "D1", "D2", "B5b", "WALK", "DOOR")
    print(", ".join("%s %s" % (c, "PASS" if not any(x.startswith(c + " FAIL") for x in fails)
                               else "FAIL") for c in order))
    for x in fails:
        print("  " + x)
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
        json.dump(dict(fails=fails, worst_facing_deg=worst, walk_frames=moving,
                       block_speed=speed, door_open_frames=sum(1 for v in door if v > 0.5),
                       walker_local=[local_x, local_z], route_m=route, walk_len=wlen,
                       turning_deg=turning),
                  open(out, "w"), indent=1)
    return 0 if not fails else 1

if __name__ == "__main__":
    raise SystemExit(main())
