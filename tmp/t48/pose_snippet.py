# --- t48 pilot: articulated primitive soldier (pilot-only injection) --------
# Replaces make_soldier() in the production render script.  One root empty,
# separate rigid parts (no armature, no skin, no new mesh).  pose_apply() is
# called from apply() once per rendered frame with the joint dict computed by
# the pilot driver (tmp/t48/pilot_shot005.py), so the picture and the measured
# foot positions come from the same numbers.


def _seg(name, radius, material, parent):
    # unit-length cylinder along local +Z: scale z -> length, rotate -> direction
    return capsule(name, (0, 0, 0), radius, 1.0, material, parent)


def _ball(name, radius, material, parent):
    return sphere(name, (0, 0, 0), radius, material, parent)


def _box(name, size, material, parent):
    return box(name, (0, 0, 0), size, material, parent)


def make_soldier(aid, colour, state):
    root = bpy.data.objects.new("actor_" + aid, None)
    scene.collection.objects.link(root)
    body = mat("body_" + aid, colour, 0.26)
    armour = mat("armour_" + aid, P["tan"], 0.26)
    helmet = mat("helmet_" + aid, P["grey"], 0.3)
    dark = m_dark
    _ball(aid + "_pelvis", 0.125, armour, root)
    _seg(aid + "_torso", 0.165, armour, root)
    _ball(aid + "_chest", 0.175, armour, root)
    _ball(aid + "_head", 0.135, m_skin, root)
    h = _ball(aid + "_helmet", 0.175, helmet, root)
    h.scale = (1.0, 1.0, 0.66)
    for tag in ("l", "r"):
        _seg(aid + "_thigh_" + tag, 0.075, armour, root)
        _ball(aid + "_knee_" + tag, 0.07, armour, root)
        _seg(aid + "_shin_" + tag, 0.058, armour, root)
        _box(aid + "_boot_" + tag, (0.15, 0.24, 0.10), dark, root)
        _ball(aid + "_shoulder_" + tag, 0.075, armour, root)
        _seg(aid + "_upper_" + tag, 0.05, armour, root)
        _ball(aid + "_elbow_" + tag, 0.05, armour, root)
        _seg(aid + "_fore_" + tag, 0.045, armour, root)
        _ball(aid + "_hand_" + tag, 0.045, dark, root)
    _seg(aid + "_rifle", 0.03, dark, root)
    return root


def _place_seg(name, a, b):
    o = bpy.data.objects.get(name)
    if o is None:
        return
    d = Vector(b) - Vector(a)
    L = max(0.01, d.length)
    o.location = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.scale = (1.0, 1.0, L)


def _place_ball(name, p):
    o = bpy.data.objects.get(name)
    if o is not None:
        o.location = (p[0], p[1], p[2])


def pose_apply(root, aid, J):
    if not J:
        return
    _place_ball(aid + "_pelvis", J["pelvis"])
    _place_ball(aid + "_chest", J["chest"])
    _place_ball(aid + "_head", J["head"])
    _place_ball(aid + "_helmet", (J["head"][0], J["head"][1], J["head"][2] + 0.055))
    _place_seg(aid + "_torso", J["pelvis"], J["chest"])
    _place_seg(aid + "_rifle", J["rifle"][0], J["rifle"][1])
    for tag in ("l", "r"):
        _place_seg(aid + "_thigh_" + tag, J["hip_" + tag], J["knee_" + tag])
        _place_ball(aid + "_knee_" + tag, J["knee_" + tag])
        _place_seg(aid + "_shin_" + tag, J["knee_" + tag], J["foot_" + tag])
        b = bpy.data.objects.get(aid + "_boot_" + tag)
        if b is not None:
            f = J["foot_" + tag]
            b.location = (f[0], f[1] - 0.035, f[2] + 0.035)
        _place_seg(aid + "_upper_" + tag, J["shoulder_" + tag], J["elbow_" + tag])
        _place_seg(aid + "_fore_" + tag, J["elbow_" + tag], J["hand_" + tag])
        _place_ball(aid + "_shoulder_" + tag, J["shoulder_" + tag])
        _place_ball(aid + "_elbow_" + tag, J["elbow_" + tag])
        _place_ball(aid + "_hand_" + tag, J["hand_" + tag])


# --- t48 pilot: the stair flight the descent is staged on -------------------
# The production set's own stair run is ~7 m off the tuned camera axis (see
# REPORT), so the pilot stages the descent on a flight built here, pilot only.
PILOT_STAIR_X = -0.325
PILOT_TREAD = 0.55
PILOT_RISE = 0.34
PILOT_STEPS = 4


def build_pilot_stairs():
    for k in range(PILOT_STEPS):
        top = PILOT_RISE * (k + 1)
        y0 = -0.05 + PILOT_TREAD * k
        box("pilot_step_%d" % k,
            (PILOT_STAIR_X, y0 + PILOT_TREAD / 2.0, top / 2.0),
            (1.6, PILOT_TREAD, top), m_white)
    box("pilot_stair_side_l",
        (PILOT_STAIR_X - 0.9, 1.05, 0.68), (0.12, 2.5, 1.36), m_grey)
    box("pilot_stair_side_r",
        (PILOT_STAIR_X + 0.9, 1.05, 0.68), (0.12, 2.5, 1.36), m_grey)


build_pilot_stairs()
