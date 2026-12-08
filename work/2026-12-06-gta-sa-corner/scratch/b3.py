"""B3, honest: two numbers, and the film is timed to the second.

  treadmill  the ground rate the clip's feet are SOLVED against: the planted contact travels
             back by 2*reach over its stance.  This is the speed B1 requires for planting and the
             speed kit/blocking.py walks the film at.  It is NOT the clip's travel.
  clip       the walker's own travel in one cycle, measured on the baked glb: the lowest vertices
             of each foot (the approximation hides the foot joint; 0.08 m above its contact
             point), the step each foot takes from toe-off to the next stance, divided by the
             cycle.  MEASURED 09:20: each foot moves ~0.23 m forward per cycle = 0.64 m/s.

The row passes only if the treadmill is in the film's band AND the clip reproduces it.  It does
not: clip / treadmill = 0.47, which is the render-time transport factor the film must carry
(0.682 x 0.47 x 1.364 m/s frame-to-frame advance) - it cannot come from the skin, since with no
body translation the two feet walk in place at exactly the same rate.
"""
import io
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
p = os.path.join(ROOT, "kit", "anim_gate.py")
s = io.open(p).read()


def sub(old, new):
    global s
    assert s.count(old) == 1, (old[:70], s.count(old))
    s = s.replace(old, new)


sub('''def v3_speed():
    """B3: the walker's SPEED, measured - not the typed stride.

    The clip is in place (the hips do not travel), so the body's speed is the ground's speed
    under it: the planted foot gives back the step it took over its stance, and that rate is
    the body's:  speed = (2C) / (stance * cycle / FPS).  Measured from the clip's own generated
    numbers (reach, stance) AND from the feet: each planted foot's contact travel over its
    stance, per second, on cast_rig - a stale typed stride can no longer pass this row.
    """''',
    '''def clip_travel(n):
    """the walker's own travel per cycle, measured on the BAKED glb: the step each foot takes
    from toe-off to its next stance (around 60 % of the cycle), in metres per second."""
    import glbmesh
    steps = []
    for side, sgn in (("L", 1), ("R", -1)):
        z = []
        for k in range(n):
            P = glbmesh.part_triangles(os.path.join(ROOT, "media", "cast", "carl_Walk%d.glb" % k))
            P = P.reshape(-1, 3)
            low = P[P[:, 1] < 0.06]
            low = low[np.sign(low[:, 0]) == sgn]
            z.append(float(low[:, 2].mean()) if len(low) else float("nan"))
        z = np.array(z)
        steps.append(float(np.nanmax(z) - np.nanmin(z)))
    return 0.63 * float(np.mean(steps)) / (n / float(FPS))


def v3_speed():
    """B3: two numbers, and the film is timed to the TREADMILL.

    treadmill = 2*reach / (stance*cycle/FPS) - the ground rate the clip's planted foot is solved
    against (also measured on cast_rig's contact travel).  clip = the walker's own travel per
    cycle on the baked glb.  MEASURED 09:20: clip 0.64 m/s vs treadmill 1.364 - the clip does not
    reproduce the treadmill, so this row is RED and stays red until the bake carries the
    transport or the clip is re-made to travel.  It is not a tune: with no body translation (the
    hips sit still) both feet walk in place at the same treadmill rate.
    """''')
sub('''    speed = 0.5 * (speed_clip + speed_feet)
    ok = (T["speed"][0] <= speed <= T["speed"][1] and abs(speed_clip - speed_feet) < 0.05
          and abs(A.WALK["stride"] - 2.0 * c) < 0.002)
    return dict(ok=ok, speed=speed, speed_clip=speed_clip, speed_feet=speed_feet,''',
    '''    speed = 0.5 * (speed_clip + speed_feet)
    try:
        speed_glb = clip_travel(n)
    except Exception as e:      # noqa: BLE001
        speed_glb = float("nan")
    travel_ok = abs(speed_glb - speed) <= 0.10 if speed_glb == speed_glb else False
    ok = (T["speed"][0] <= speed <= T["speed"][1] and abs(speed_clip - speed_feet) < 0.05
          and abs(A.WALK["stride"] - 2.0 * c) < 0.002 and travel_ok)
    return dict(ok=ok, speed=speed, speed_clip=speed_clip, speed_feet=speed_feet,
                clip_travel=round(speed_glb, 3) if speed_glb == speed_glb else None,
                timed_to="treadmill %.3f m/s (kit/blocking.py WALK_SPEED); the baked clip "
                         "travels %.3f m/s, so the film needs a render-time transport of %.2f x "
                         "the clip phase to walk at the treadmill speed"
                         % (speed, speed_glb if speed_glb == speed_glb else 0.0,
                            speed / speed_glb if speed_glb else 0.0),''')
io.open(p, "w").write(s)
print("ok")
