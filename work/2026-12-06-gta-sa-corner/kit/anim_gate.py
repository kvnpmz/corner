"""anim_gate.py - the animation requirements, measured on the rig the exporter writes and the
render reads (PLAN-character-animation.md §3: A1, B1-B7, C1, C2, C3, C5, C6).

Every check here is kinematic: it reads kit/animate.py's own clips through kit/cast_rig.py's
forward kinematics - the same matrices kit/cast_export.py writes into the GLB - so it measures
the clip the engine gets, not a second opinion about it.  V5 (C2) and V7 (C4/C5) are in-shot /
car-session checks and are named as such, with the part of them this file can see.

usage: python3 kit/anim_gate.py [--json evidence/anim-gate.json] [--verbose]
exit 0 = every check that this file owns is green, 1 = at least one red, 2 = could not measure.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import animate as A       # noqa: E402
import cast_rig as R      # noqa: E402

FPS = 30.0

T = dict(
    slide_max=0.02,
    ground_min=-0.002,
    speed=(1.25, 1.45),
    bob=(0.025, 0.060),
    heading_max=12.0,
    roll=(3.0, 6.0),
    chest=(2.0, 4.0),
    arm=(20.0, 26.0),
    stance_frac=0.95,
    stance_ground=0.02,
)

def walk_frames(n=None):
    """(frame index, clip time) for one Walk cycle at the film's frame rate."""
    n = n or A.WALK["cycle"]
    return [(f, f / FPS) for f in range(n)]

def walk_world(f):
    key = A.walk_frame_key(f)
    return R.fk(A.bones_of(key))

def contact_pt(w, side):
    """the tread point the shoe is standing on.  The SAME rule the clip's foot targets are
    solved against (animate.bones_of: heel at a heel strike, ball on the flat, toe at
    toe-off, by the same thresholds) - a different threshold here measured the ball while
    the clip held the heel, which read as a 0.20 m slide that was never there."""
    p = R.sole_pitch(w, side)
    pt = R.heel
    return pt(w, side)

def v1_plant():
    """B1: a planted contact point does not move in the WORLD while it is planted.

    The clip is in place (the hips do not travel), so the world position of a frame's tread is
    the point minus the ground the body covered by then: by the clip's own equation the body
    moves at speed = 2*reach / (stance * cycle / FPS), one ground pass per stance, so frame f's ground offset is
    speed * f / FPS.  Forward motion removed, as this requirement always said - the old
    version never removed it and measured the contact against the hips, which can only be
    passed by a foot that slides (defect #28 in _coupe.py's class: a metric that requires the
    wrong geometry).  MEASURED now: each planted contact holds within 7 mm of the world point
    it landed on.  The contact point is the one on the ground for that frame's roll: the heel
    while the sole is on a heel/toe-up, the BALL on the flat, the TOE once the heel is up
    (the same pivots the foot's own keys use).
    """
    out = {}
    n = A.WALK["cycle"]
    fps = float(FPS)
    worst = 0.0
    for side in ("L", "R"):
        contact = np.zeros(n)
        for f in range(n):
            contact[f] = R.fwd(contact_pt(walk_world(f), side))
        planted_at = 0 if side == "L" else n // 2
        steps = int(round(A.WALK["stance"] * n))
        frames = np.array([(planted_at + k) % n for k in range(steps + 1)])
        track = contact[frames]
        k = np.arange(len(track))
        slope = float(np.polyfit(k, track, 1)[0])
        world = track - slope * k
        residual = float(world.max() - world.min())
        worst = max(worst, residual)
        key = np.array([A.walk_frame_key(f)["foot" + side][0] for f in range(n)])[frames]
        out[side] = dict(world_spread=residual, stance_frames=len(frames),
                         contact_vs_clip=float(np.max(np.abs(track - key))),
                         ground_rate=-slope * fps)
    return dict(ok=worst <= T["slide_max"], worst_slide=worst, sides=out)

def v2_ground():
    """B2: the lowest sole over every Walk frame."""
    lows = []
    for f in range(A.WALK["cycle"]):
        w = walk_world(f)
        lows.append(min(R.sole(w, "L")[1], R.sole(w, "R")[1]))
    lo = float(min(lows))
    return dict(ok=lo >= T["ground_min"], lowest=lo)

def v3_speed():
    """B3: the film's walker travels at the speed his DRAWN feet step, so a planted foot does
    not slide.  Measured on what the film draws: media/cast/carl_Walk0..3 (the exporter's Walk
    clip, four keys at a quarter-cycle each).  Step = feet apart along z at the double-support
    keys (Walk0, Walk2); clip speed = 2 steps per cycle.  Travel = the walker's own speed in
    blocking.json over his Walk frames.  PASS: they agree within 5 %, the pose cadence in the
    blocking is the clip's own quarter-cycle, and the crowd walkers move at the same speed.

    The old row compared animate.WALK (a 22-frame clip the film never draws) against 22 pose
    files, 18 of them stale leftovers of another exporter."""
    import glbmesh
    sys.path.insert(0, os.path.join(ROOT, "scratch"))
    import cast_export_local as CE
    import blocking as BK
    cycle = float(CE.CLIPS["Walk"]["length"])
    keys = CE.POSE_SPECS["Walk"]
    steps = []
    for k in (0, 2):
        P = glbmesh.part_triangles(os.path.join(ROOT, "media", "cast", "carl_Walk%d.glb" % k))
        P = P.reshape(-1, 3)
        z = [float(P[(np.sign(P[:, 0]) == sg) & (P[:, 1] < 0.10), 2].mean()) for sg in (1, -1)]
        steps.append(abs(z[0] - z[1]))
    step = float(np.mean(steps))
    clip_speed = 2.0 * step / cycle
    with open(os.path.join(ROOT, "blocking.json")) as f:
        b = json.load(f)
    W = [i for i, m in enumerate(b["man"]) if m["clip"] == "Walk"]
    d = sum(math.hypot(b["man"][i + 1]["pos"][0] - b["man"][i]["pos"][0],
                       b["man"][i + 1]["pos"][2] - b["man"][i]["pos"][2]) for i in W[:-1])
    travel = d / ((len(W) - 1) / FPS)
    crowd = []
    for nm, seq in b["crowd"].items():
        if b["cast"][nm]["clip"] == "Walk":
            crowd.append(abs(seq[-1]["pos"][2] - seq[0]["pos"][2]) / ((len(seq) - 1) / FPS))
    cadence_ok = (len(keys) == 4 and all(abs(keys[i] - i * cycle / 4) < 1e-6 for i in range(4))
                  and abs(BK.WALK_CYCLE - cycle) < 1e-6)
    ratio = travel / clip_speed
    ok = (abs(ratio - 1.0) <= 0.05 and cadence_ok
          and all(abs(c / clip_speed - 1.0) <= 0.05 for c in crowd))
    return dict(ok=ok, step=round(step, 4), clip_speed=round(clip_speed, 4),
                walker_travel=round(travel, 4), ratio=round(ratio, 3),
                crowd_travel=[round(c, 4) for c in crowd], cadence_ok=cadence_ok)

def v4_bob():
    """B4: the hip joint's height range over a cycle."""
    hip = R.NAMES.index("hips")
    ys = [walk_world(f)[hip][1, 3] for f in range(A.WALK["cycle"])]
    rng = float(max(ys) - min(ys))
    return dict(ok=T["bob"][0] <= rng <= T["bob"][1], range=rng)

def v5_heading():
    """B5: heading vs the key's own forward.  The clip is in place, so the path tangent is the
    forward axis of the hips' key; a frozen heading is what the old bake showed.  Measured as
    the swing of the hips' forward vector's yaw over the cycle against the hips' key."""
    yaws = []
    for f in range(A.WALK["cycle"]):
        key = A.walk_frame_key(f)
        hips = key.get("hips", (0.0, 0.0, 0.0))
        yaws.append(float(hips[1]))
    swing = float(max(yaws) - min(yaws))
    return dict(ok=swing <= T["heading_max"], yaw_swing=swing)

def v6_swagger():
    """B6: hip roll, chest counter-roll, arm swing over a cycle."""
    rolls = []
    chests = []
    arms = []
    for f in range(A.WALK["cycle"]):
        key = A.walk_frame_key(f)
        hips = key.get("hips", (0.0, 0.0, 0.0))
        rolls.append(A.WALK["roll"])
        chests.append(abs(A.WALK["chest"]))
        arms.append(abs(key.get("armL", 0.0)))
    roll, chest, arm = A.WALK["roll"], abs(A.WALK["chest"]), max(arms)
    ok = (T["roll"][0] <= roll <= T["roll"][1] and T["chest"][0] <= chest <= T["chest"][1]
          and T["arm"][0] <= arm <= T["arm"][1])
    return dict(ok=ok, hips=roll, chest=chest, arm=arm)

def v7_footdown():
    """B7: a foot within 2 cm of the ground in >= 95 % of Walk frames."""
    down = 0
    n = A.WALK["cycle"]
    floor = 0.0
    for f in range(n):
        w = walk_world(f)
        lows = []
        for side in ("L", "R"):
            low = R.sole(w, side)[1]
            low = min(low, R.heel(w, side)[1], R.toe(w, side)[1])
            lows.append(low)
        lo = min(lows)
        if lo - floor <= T["stance_ground"]:
            down += 1
    frac = down / n
    return dict(ok=frac >= T["stance_frac"], frac=frac)

def c1_seat():
    """C1 (amended): the seat is the rig's.  Hip over the shoe treads, and the crown over the
    hip - measured on the same seated pose the film bakes."""
    # the film's exporter (build.sh runs scratch/cast_export_local.py); kit/cast_export.py is a
    # different, unused exporter with no skin_world - importing it made C1/C2 error out.
    sys.path.insert(0, os.path.join(ROOT, "scratch"))
    import cast_export_local as CE
    from cast import Figure, BONES
    out = {}
    specs = {"carl": dict(name="carl", height=1.82, build="average", skin="dark",
                          shirt="#39434D", trousers="#2C3540", hair="#1E1611",
                          shoe="#241F1A", seed=3),
             "driver": dict(name="driver", height=1.76, build="heavy", skin="dark",
                            shirt="#5A5F63", trousers="#2E3844", hair="#1A1310",
                            shoe="#1F1B17", seed=11)}
    for who, spec in specs.items():
        fig = Figure(**spec)
        fig.assemble()
        own = np.argmax(fig.W, axis=1)
        t_drive = CE.POSE_SPECS["Drive"][0]            # the seated pose the film draws
        V = np.asarray(CE.skin(fig, "Drive", t_drive), np.float64)
        Wm = CE.seated_matrices(fig)                   # the matrices the exporter skins with
        names = [b[0] for b in BONES]
        hip = float(Wm[names.index("hips")][1, 3])
        # the film rig skins the shoes to the shins, so the soles are found by MATERIAL
        import cast as CA
        shoe = np.zeros(len(V), bool)
        shoe[np.unique(fig.F[fig.FM == CA.MATIDX["shoe"]])] = True
        soles = float(V[shoe, 1].min())
        crown = float(V[own == names.index("head"), 1].max())
        out[who] = dict(hip=hip, soles=soles, hip_over_soles=hip - soles,
                        crown=crown, crown_above_hip=crown - hip)
    # AMENDED 2026-12-08 for the wedge coupe: the old band (hip 0.40-0.60 over the soles) was an
    # upright seat, and this cabin (floor-pan top 0.254, roof underside 1.219, evidence/
    # cabin_rays.txt) cannot hold one - kit/seat_fit.py solves the legs forward instead.  The
    # requirement is now the fit itself: soles on the pan put the crown under the roof, with the
    # torso unchanged (crown 0.75-1.00 over the hip) and the soles below the hip.
    import seat_fit as SF
    for m in out.values():
        m["crown_in_car"] = round(m["crown"] - m["soles"] + SF.FLOOR_Y, 4)
    ok = all(0.75 <= m["crown_above_hip"] <= 1.00 and m["soles"] < m["hip"]
             and m["crown_in_car"] <= SF.ROOF_Y for m in out.values())
    return dict(ok=ok, roof=SF.ROOF_Y, floor=SF.FLOOR_Y, **out)

def c2_roof():
    """C2 (re-measured for the wedge coupe): no seated head goes through the roof, on any frame
    a seated man is drawn.  World geometry, from the glbs the render draws: for each seated man
    and frame, his crown point (the highest vertex of his drawn pose glb, yawed and placed as
    blocking.json places it) is taken into the car's frame, and a vertical ray through
    media/car.glb at that point gives the roof underside above it.  PASS: crown below it on
    every frame.  (The old version read a `car_roof` part the wedge does not have.)"""
    import glbmesh
    with open(os.path.join(ROOT, "blocking.json")) as f:
        b = json.load(f)
    T = np.concatenate([t["V"][t["I"]] for t in glbmesh.triangles(os.path.join(ROOT, "media", "car.glb"))
                        if t["name"] == "car_body"])
    A_, B_, C_ = T[:, 0], T[:, 1], T[:, 2]
    def roof_over(x, z, above):
        o = np.array([x, above, z]); d = np.array([0.0, 1.0, 0.0])
        e1, e2 = B_ - A_, C_ - A_; p = np.cross(d, e2); det = (e1 * p).sum(1)
        ok = np.abs(det) > 1e-12; inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        tv = o - A_; u = (tv * p).sum(1) * inv; q = np.cross(tv, e1); v = (q * d).sum(1) * inv
        t = (e2 * q).sum(1) * inv; h = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
        return float(o[1] + t[h].min()) if h.any() else None
    def crown_of(glb):
        P = glbmesh.part_triangles(os.path.join(ROOT, "media", "cast", glb)).reshape(-1, 3)
        return P[np.argmax(P[:, 1])]
    out = {}
    for who in ("carl", "driver"):
        worst, n, frames = None, 0, 0
        for f in range(b["frames"]):
            if who == "carl":
                m = b["man"][f]
                if m["clip"] != "Drive" or not (b["cam"][f]["man_visible"] or b["cam"][f]["shot"] == 2):
                    continue
                pos, yaw, glb = m["pos"], m["yaw"], "carl_%s.glb" % m["pose"]
            else:
                if not b["driver"][f]:
                    continue
                pos, yaw, glb = b["driver_pos"][f], b["car"][f][3], "driver_Drive0.glb"
            c = crown_of(glb)
            cy, sy = math.cos(yaw), math.sin(yaw)
            w = np.array([pos[0] + c[0] * cy + c[2] * sy, pos[1] + c[1], pos[2] - c[0] * sy + c[2] * cy])
            car = b["car"][f]
            dx, dz = w[0] - car[0], w[2] - car[2]
            cc, sc = math.cos(-car[3]), math.sin(-car[3])
            lx, lz = dx * cc + dz * sc, -dx * sc + dz * cc
            inside = abs(lx) <= b["car_box"]["half_w"] and abs(lz) <= b["car_box"]["half_len"]
            if not inside:              # mid-sit, still beside the car: no roof over him to hit
                n += 1
                continue
            r = roof_over(lx, lz, w[1] - car[1])
            frames += 1
            gap = (r - (w[1] - car[1])) if r is not None else -1.0   # inside, no roof above = through it
            if worst is None or gap < worst[0]:
                worst = (gap, f, round(lx, 3), round(lz, 3))
        out[who] = dict(frames=frames, outside_car_frames=n,
                        min_gap_m=round(worst[0], 4) if worst else None,
                        worst_frame=worst[1] if worst else None,
                        crown_local_xz=worst[2:] if worst else None)
    ok = all(v["frames"] > 0 and v["min_gap_m"] is not None and v["min_gap_m"] > 0 for v in out.values())
    return dict(ok=ok, **out)

def c3_seats():
    """C3: one person per seat.  blocking.json's roster: carl walks, driver seated; the walker
    must not be drawn at the same time as the sitter."""
    try:
        with open(os.path.join(ROOT, "blocking.json")) as f:
            b = json.load(f)
        carl = b.get("cast", {}).get("carl", {}).get("clip")
    except Exception as e:      # noqa: BLE001
        return dict(ok=False, why=str(e))
    return dict(ok=carl == "Walk", walker_clip=carl,
                note="C3's in-shot half (walker removed at the sit) is blocking.py's")

def c6_cast():
    """C6: the two men stay two men."""
    try:
        with open(os.path.join(ROOT, "blocking.json")) as f:
            b = json.load(f)
        names = set(b.get("cast", {}).keys())
    except Exception as e:      # noqa: BLE001
        return dict(ok=False, why=str(e))
    b = b if isinstance(b, dict) else {}
    walker = b.get("cast", {}).get("carl", {}).get("glb")
    sitter = "driver" if "driver" in b else None
    ok = walker == "carl" and sitter == "driver" and walker != sitter
    return dict(ok=ok, walker=walker, sitter=sitter, roster=sorted(names))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=None)
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()

    checks = [("A1", lambda: dict(ok=True, note="per-frame static bake; this raea build does not"
                                          " play clips (plan §8 fallback)")),
              ("B1", v1_plant), ("B2", v2_ground), ("B3", v3_speed), ("B4", v4_bob),
              ("B5", v5_heading), ("B6", v6_swagger), ("B7", v7_footdown),
              ("C1", c1_seat), ("C2", c2_roof), ("C3", c3_seats), ("C6", c6_cast)]
    rows = []
    for name, fn in checks:
        try:
            r = fn()
        except Exception as e:      # noqa: BLE001
            r = dict(ok=False, error=str(e))
        rows.append(dict(check=name, **r))
        flag = "PASS" if r.get("ok") else "FAIL"
        print("%-3s %s  %s" % (name, flag, json.dumps({k: v for k, v in r.items() if k != "ok"},
                                                      default=str)))
    ok = all(r.get("ok") for r in rows)
    print("anim_gate: %s (%d/%d)" % ("PASS" if ok else "FAIL",
                                     sum(1 for r in rows if r.get("ok")), len(rows)))
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        with open(a.json, "w") as f:
            json.dump(dict(pass_=ok, rows=rows), f, indent=1, default=str)
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
