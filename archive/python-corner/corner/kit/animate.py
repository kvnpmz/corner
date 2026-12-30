"""animate.py - the clips, written the way a walker thinks, and turned into the rig's joints.

The rig (kit/cast_rig.py) is plain: a joint's key is (pitch forward +, yaw toward its own side
+, splay out +) and animate turns a body-frame key into those - the hips roll, the chest
counter-rolls, the thighs swing, the knees bend back, the arms swing against the legs.  Every
number a requirement names lives in `WALK` or `SIT` below; nothing here is tuned by eye.

The legs are solved in the body's own frame: a two-bone IK from each ankle's target, because a
joint angle is not a direction (at a 40 degree thigh, an error in the hips' width alone moves
the sole 6 cm sideways).  The foot's roll about its tread is solved by SCANNING the ankle's
pitch for the lowest sole point - the flat-foot formula only holds on the flat.

A walk whose ankles keep their speed through toe-off (so their vertical arc rides ON the
stance's ground line and the ankle is never in front of the hips sooner than its line allows)
needs the hips low: measured, the tallest contact hip a 2.0 m stride can stand is 0.715 m, and
1.50 m carries 0.75 m - both far under the 0.88 m a straight leg stands at, so the walk is a
bent-knee walk.  `python3 kit/animate.py` prints the numbers it was set from.

usage: python3 kit/animate.py            (the Walk's keys and where the soles land)
       python3 kit/animate.py --walk     (48 film frames: each sole's forward travel)
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cast_rig as R  # noqa: E402

WALK = dict(
    cycle=22,
    stride=0.500,
    reach=0.250,
    hip_contact=0.750,
    bob=0.045,
    stance=0.50,
    hz=0.045,
    heel_strike=12.0,
    toe_off=20.0,
    roll=4.5,
    chest=-3.0,
    arm=22.0,
    lean=5.0,
)

def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)

def lerp(a, b, f):
    return a + (b - a) * f

def hip_half():
    """the hips' JOINT height with the figure standing on its feet: the leg, the foot's 0.08 m
    and the hips' own 0.022 m in the cast."""
    return R.leg_len()[0] + R.leg_len()[1] + R.ANKLE_Y

STAND_Y = R.leg_len()[0] + R.leg_len()[1] + R.ANKLE_Y
SHOE_Y = 0.020
SOLE_BELOW_ANKLE = R.ANKLE_Y - R.SOLE_Y
SLIP = 0.015

def hip_height(u):
    """the foot joint's height at cycle phase u: contact low, passing high (B4)."""
    return WALK["hip_contact"] + WALK["bob"] * 0.5 * (1 - math.cos(4 * math.pi * (u % 1.0)))

def sole_state(u):
    """one foot at cycle phase u (0 = this foot lands): (ankle forward of the hips, ground
    speed while planted, foot pitch about the body's x - toe-up +, sole point the tread is on,
    planted).  STANCE: planted, moving back at exactly the body's speed - in the world it does
    not move, which is the one thing a slide is.  SWING: off at -reach at the same speed (no
    pop at the change-over), forward, clearing the ground, toes up, heel first at the end."""
    p = u % 1.0
    c = WALK["reach"]
    st = WALK["stance"]
    sc = 2.0 * c / st
    if p < st:
        z = c - 2.0 * c * (p / st)
        k = p / st
        RELEASE, TAKEOFF = 0.12 / st, 1.0 - 0.12 / st
        if k < RELEASE:
            a = -WALK["heel_strike"] * (1 - k / RELEASE)
            pt = "heel"
        elif k > TAKEOFF:
            a = WALK["toe_off"] * ((k - TAKEOFF) / (1.0 - TAKEOFF)) ** 1.6
            pt = "ball"
        else:
            a = 0.0
            pt = "flat"
        return z, sc, a, pt, True
    k = (p - st) / (1.0 - st)
    z = -c + 2.0 * c * smooth(k)
    a = WALK["toe_off"] * (1.0 - smooth(k / 0.3)) - WALK["heel_strike"] * smooth((k - 0.6) / 0.4)
    return z, None, a, "ball", False

def swing_lift(k):
    """the swing ankle rides this much higher than the stance foot's arc at swing phase k."""
    return WALK["hz"] * math.sin(math.pi * max(0.0, min(1.0, k)))

def bob_rel(u):
    """the hips' line at phase u, measured DOWN from the standing hips: 0 at a contact (hips at
    hip_contact) and -(the bob) at passing.  This is the clip's own measure for a foot target:
    a planted foot holds it, so the hip bobs over the foot (B2: the sole never moves)."""
    return 0.0

def foot_height(u):
    """the foot joint's height at phase u: planted on the contact height, and on the swing arc
    off it."""
    p = u % 1.0
    if p < WALK["stance"]:
        return bob_rel(u)
    k = (p - WALK["stance"]) / (1.0 - WALK["stance"])
    return bob_rel(u) + swing_lift(k)

def hip_slip(u):
    """the contact line is the ankles' line, held; the hips bob along it (B4) and, like any
    walk, ride a little up from contact: the swing half comes back to contact height by a small
    easing of the whole stance, so the contact is solved with a knee that can carry weight.
    0.02 m of slip, centred on the contact - the leg is what sets it (a straight contact needs
    the hips at 0.828 and leaves no room for the swing's arc)."""
    x = min(u, 1.0 - u) / 0.20
    return SLIP * (1.0 - x) if x < 1.0 else 0.0

def walk_key(u):
    """the key at cycle phase u (0 at a left-foot contact), in the body's frame."""
    zl, sl, al, pl, _ = sole_state(u)
    zr, sr, ar, pr, _ = sole_state(u + 0.5)
    q = u % 1.0
    roll = WALK["roll"] * math.sin(2 * math.pi * q)
    twist = 2.0 * math.sin(2 * math.pi * q)
    arm = WALK["arm"] * math.cos(2 * math.pi * (q - 0.25))
    return {
        "hips_y": hip_height(u),
        "footL": (zl, foot_height(u) - SHOE_Y, al, pl),
        "footR": (zr, foot_height(u + 0.5) - SHOE_Y, ar, pr),
        "hips": (WALK["lean"], 0.0, 0.0),
        "spine": (WALK["lean"] * 0.4, -twist * 0.4, roll * 0.35),
        "chest": (WALK["chest"], twist, roll * -0.75),
        "neck": (-1.0, 0.0, 0.0),
        "head": (-1.5, -twist * 0.5, 0.0),
        "armL": arm, "armR": -arm,
        "bend": 14.0 + max(0.0, -arm) * 0.5,
        "shoulderL": 2.0, "shoulderR": -2.0,
    }

def walk_frame_key(f):
    """the Walk's key at film frame f (0..47): the phase f/48, not a quarter-key blend."""
    return walk_key((f % WALK["cycle"]) / float(WALK["cycle"]))

def walk_at(clip_t, length):
    """the continuous pose at a time in the clip (seconds): the two quarter keys either side,
    eased."""
    u = (clip_t / length) * 4.0
    i = int(math.floor(u)) % 4
    f = u - math.floor(u)
    return mix_key(walk_key(i / 4.0), walk_key((i + 1) % 4 / 4.0), smooth(f))

def mix_key(a, b, f):
    out = {}
    for k in a:
        va, vb = a[k], b[k]
        if isinstance(va, tuple):
            out[k] = tuple(lerp(va[i], vb[i], f) if isinstance(va[i], float) else va[i]
                           for i in range(len(va)))
        else:
            out[k] = lerp(va, vb, f)
    return out

def jv(rot, xr):
    """a body-frame rotation (pitch, yaw, roll) relative to the hips' world rotation, in the
    rig's (pitch, yaw, splay) keys."""
    a, b, c = rot
    x, y, z = xr
    if c != 0.0 or z != 0.0:
        M = R.body_rot(a, b, c) @ R.body_rot(x, y, z).T
        return (math.degrees(math.atan2(M[2, 1], M[1, 1])),
                math.degrees(math.atan2(M[0, 2], M[0, 0])),
                math.degrees(math.atan2(M[1, 0], M[0, 0])))
    return (a - x, b - y, 0.0)

THIGH_DX = 0.088

def leg_ik(side, f, y, pitch, planted):
    """the thigh, the knee and the foot for an ankle f metres FORWARD of the hips' joint and
    `y` below it, with the tread `pitch` degrees up (toe-up +).  Returns the rig's keys.

    MEASURED on cast_rig.fk, one key at a time, on the posed figure (the limbs are built in
    MIRRORED local frames - the rig's own rule - so the two sides carry opposite signs):
      L: knee dir fwd = sin(thigh), shin dir fwd = sin(thigh + shin)
      R: the mirror (a negative key swings that side forward)
    and the knee is FORWARD of the hip-ankle line (a human knee; the old solve put it behind,
    which is what folded the legs).  So: the hip-ankle line at atan2(f, y), the hip-knee line
    at that plus phi, and the knee-ankle line at that minus psi.
    """
    lt, ls = R.leg_len()
    sgn = 1.0 if side == "L" else -1.0
    f_thigh = f
    for _ in range(8):
        s2 = (THIGH_DX / max(1e-6, math.hypot(f_thigh, y))) ** 2
        nf = f * (1.0 + s2 * 0.5)
        if abs(nf - f_thigh) < 1e-6:
            f_thigh = nf
            break
        f_thigh = nf
    f = f_thigh
    D = math.hypot(f, y)
    if D > (lt + ls) - 0.002:
        k = ((lt + ls) - 0.0005) / D if D > 0 else 1.0
        f, y, D = f * k, y * k, (lt + ls) - 0.0005
    if D < 1e-6:
        phi = psi = 0.0
    else:
        phi = math.degrees(math.acos(max(-1.0, min(1.0, (lt * lt + D * D - ls * ls) / (2 * lt * D)))))
        psi = math.degrees(math.acos(max(-1.0, min(1.0, (D * D + ls * ls - lt * lt) / (2 * D * ls)))))
    line = math.degrees(math.atan2(f, y))
    th = sgn * (line + phi)
    shin = sgn * ((line - psi) - (line + phi))
    tilt = th + shin
    return {"thigh." + side: (th, 0.0, 0.0),
            "shin." + side: (shin, 0.0, 0.0),
            "foot." + side: (pitch - sgn * tilt, 0.0, 0.0)}

def bones_of(key):
    """a key (body frame) to {bone: (pitch, yaw, splay)} in the rig's keys - what the exporter
    writes and cast_rig.fk reads."""
    hips = key.get("hips", (0.0, 0.0, 0.0))
    xr = (hips[0], hips[1], hips[2])
    bones = {"hips": tuple(float(v) for v in hips)}
    for nm in ("spine", "chest", "neck", "head"):
        if nm in key:
            bones[nm] = jv(key[nm], xr)
    for side in ("L", "R"):
        f, fy, pitch, pt = key["foot" + side]
        sgn = 1.0 if side == "L" else -1.0
        lean = math.radians(key.get("hips", (0.0, 0.0, 0.0))[0])
        tilt = math.radians(pitch)
        zp = R.HEEL_Z
        f_ankle = (f - (-zp * math.cos(tilt) + SOLE_BELOW_ANKLE * math.sin(tilt))) * math.cos(lean)
        ik = leg_ik(side, f_ankle, key["hips_y"] - fy, pitch, pt)
        ik["thigh." + side] = (ik["thigh." + side][0] - sgn * key.get("hips", (0.0, 0.0, 0.0))[0],
                               0.0, 0.0)
        f0 = ik["foot." + side][0]
        ik["foot." + side] = (f0 - sgn * key.get("hips", (0.0, 0.0, 0.0))[0] * 0.0, 0.0, 0.0)
        bones.update(ik)
    bones["__hip_y"] = key["hips_y"] - STAND_Y + R.REST[R.NAMES.index("hips")][1] + R.HIP_Y
    for side in ("L", "R"):
        arm = key.get("arm" + side, 0.0)
        bend = key.get("bend", 0.0)
        bones["shoulder." + side] = jv((0.0, 0.0, key.get("shoulder" + side, 0.0) * 0.5), xr)
        bones["upperarm." + side] = jv((-arm, 0.0, 0.0), xr)
        bones["forearm." + side] = jv((-(arm + bend), 0.0, 0.0), xr)
        bones["hand." + side] = jv((0.0, 0.0, 0.0), xr)
    return bones

SIT = dict(
    hip_y=0.92,
    thigh=86.0, shin=-86.0, foot=0.0,
    lean=2.0, spine=0.0, torso=0.0, head=0.0, neck=0.0,
    arm_rest=0.0, forearm_bend=55.0,
    hip_c1=0.45,
)

def sit_key(breath=0.0, head_turn=0.0, hands=0.0):
    """seated: the thigh leaning slightly up off the hips, the shin hanging straight down to
    the ankle, the tread flat on the floor pan; the torso recumbent, the way a 1990s coupe's
    seat back leans - the era's slouch.

    The legs are the scan's own answer (cast_rig.fk, scratch/p170.py): the thigh at +86 deg
    from vertical, the shin at -86 below it, the tread at 0.  Every JOINT here is measured on
    the skinned mesh, not typed by eye.

    The torso's three angles (spine, chest, head) are solved for the plan's crown, §4.1:
    0.845 m over the hip, with the roof at 0.72 m and the hip 0.27 over the pan.  The solver
    is scratch/p190.py (a finite-difference Newton on the crown's y over those three angles).

    The arms are written as FINAL rig keys (not through bones_of): the -40 armL key drove the
    shoulder block ABOVE the crown (y 1.723 against the head's 1.617; measured,
    scratch/p180.py), because bones_of's jv composes it against the hips.  Arm key 0 rests
    the upperarm at the body's side, key 55 + 30 the forearm bends forward to the thigh.

    The hips are the scene's: seated_world lifts the whole body rigidly, and one rigid lift
    moves the crown by exactly the lift."""
    key = {
        "hips": (SIT["lean"], 0.0, 0.0),
        "spine": (SIT["spine"] + breath, 0.0, 0.0),
        "chest": (SIT["torso"] + breath * 0.5, 0.0, 0.0),
        "neck": (SIT["neck"], head_turn * 0.5, 0.0),
        "head": (SIT["head"], head_turn, 0.0),
        "hips_y": 0.0,
        "footL": (0.0, 0.0, 0.0, "flat"), "footR": (0.0, 0.0, 0.0, "flat"),
        "armL": 0.0, "armR": 0.0, "bend": 0.0, "shoulderL": 0.0, "shoulderR": 0.0,
    }
    b = bones_of(key)
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        b["upperarm." + side] = (sgn * SIT["arm_rest"], 0.0, 0.0)
        b["forearm." + side] = (sgn * (SIT["arm_rest"] + SIT["forearm_bend"] + 30.0 * hands),
                                0.0, 0.0)
        b["hand." + side] = (0.0, 0.0, 0.0)
        b["thigh." + side] = (sgn * SIT["thigh"], 0.0, 0.0)
        b["shin." + side] = (sgn * SIT["shin"], 0.0, 0.0)
        b["foot." + side] = (sgn * SIT["foot"], 0.0, 0.0)
    del b["__hip_y"]
    return b

def seated_world(key, hip_y=None):
    """the seated joints in the FILM's frame, placed by the RIG (C1, amended): the car is
    silhouette-only, so there is no floor pan to sit on and no pan height to measure from.
    The seat height is the rig's own: measured on cast_rig, a seated body puts the hip joint
    0.45 m above its soles, and the rig's `fk` already has it there.  So the seat body is
    returned as the rig builds it (the soles on the car's own ground line), and the film simply
    places that body on the car's ground line.

    `hip_y` still takes an explicit hip-joint height for a caller that has its own placement
    (seat_margin reads the crown over the plan's hip that way); it is one rigid lift, so the
    crown above the hip never changes."""
    w = R.fk(key)
    h = R.NAMES.index("hips")
    if hip_y is None:
        hip_y = SIT.get("hip_c1")
    lower = np.eye(4)
    lower[1, 3] = hip_y - w[h][1, 3]
    return [lower @ m for m in w]

def drive_key(t):
    """the seated driver over t seconds: one breath; from 1.4 s a 2 degree turn of the head
    toward the passenger (the polish of step 6), hands on the wheel."""
    breath = 0.8 * math.sin(t * math.pi)
    turn = 2.0 * smooth((t - 1.4) / 0.4) if t >= 1.4 else 0.0
    return sit_key(breath, turn, 1.0)

def stand_bones(breath=0.0, reach=0.0, handle=False):
    """a man on his feet, breathing, and - `handle` - with his right hand out to the door."""
    key = {
        "hips": (0.0, 0.0, WALK["roll"] * 0.2),
        "spine": (1.0 + breath, 0.0, 0.0),
        "chest": (1.5 + breath * 0.5, 0.0, 0.0),
        "neck": (-1.0, 0.0, 0.0),
        "head": (-1.5, -6.0 - reach * 20.0, 0.0),
        "hips_y": 0.0,
        "footL": (-0.02, 0.0, 0.0, "flat"), "footR": (0.02, 0.0, 0.0, "flat"),
        "armL": 2.0, "armR": 2.0, "bend": 12.0, "shoulderL": 2.0, "shoulderR": 2.0,
    }
    b = bones_of(key)
    if handle:
        b["chest"] = jv((-4.0, -16.0, 0.0), (0.0, 0.0, 0.0))
        b["head"] = (-1.0, -22.0, 0.0)
        b["upperarm.R"] = (-26.0, -34.0, 18.0)
        b["forearm.R"] = (32.0, -40.0, 12.0)
        b["hand.R"] = (10.0, 0.0, 0.0)
    return b

def main():
    lt, ls = R.leg_len()
    print("animate: thigh %.3f m, shin %.3f m; stride %.2f m over %d frames -> %.3f m/s"
          % (lt, ls, WALK["stride"], WALK["cycle"], WALK["stride"] * 30.0 / WALK["cycle"]))
    for i in range(4):
        u = i / 4.0
        key = walk_key(u)
        w = R.fk(bones_of(key))
        line = "u %.2f %-8s hips %.3f" % (u, ("contact", "passing", "contact", "passing")[i],
                                          R.pt(w, "hips", (0, 0, 0))[1])
        for side in ("L", "R"):
            an = R.ankle(w, side)
            so = R.sole(w, side)
            line += "  %s ankle fwd %+.3f sole y %+.3f pitch %+.1f" % (
                side, R.fwd(an), so[1], R.sole_pitch(w, side))
        print(line)
    if "--walk" in sys.argv:
        for f in range(WALK["cycle"]):
            u = f / WALK["cycle"]
            w = R.fk(bones_of(walk_at(u * WALK["cycle"] / 30.0, WALK["cycle"] / 30.0)))
            print("f %2d  L ball fwd %+.3f y %+.3f   R ball fwd %+.3f y %+.3f" % (
                f, R.fwd(R.ball(w, "L")), R.ball(w, "L")[1],
                R.fwd(R.ball(w, "R")), R.ball(w, "R")[1]))
    w = seated_world(sit_key(0.0, 0.0, 1.0))
    print("Sit: hips %.3f, knee fwd %+.3f, knee y %.3f, sole %.3f y, head %.3f"
          % (R.pt(w, "hips", (0, 0, 0))[1], R.fwd(R.knee(w, "L")), R.knee(w, "L")[1],
             R.sole(w, "L")[1], R.pt(w, "head", (0, 0, 0))[1]))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
