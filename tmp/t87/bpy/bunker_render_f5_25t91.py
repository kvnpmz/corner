
import bpy
import json
import math
import os
import sys
from mathutils import Vector

JOB = json.load(open(sys.argv[-1]))


def eval_actor_path(a: dict, now: float):
    """Sample an actor's existing polyline `path` at frame time `now`.

    Path points are [x, y, z] triples; an optional 4th value carries a yaw in
    radians for that waypoint.  `speed` is the fraction of the whole path
    travelled per second (the same meaning facts.py uses), starting at the
    actor's `t0`.  With `loop` the traversal wraps; otherwise the actor holds
    on the last point after one pass.  Interpolation between waypoints is
    linear.  Returns (x, y, z, yaw_or_None), or None when there is no usable
    path.  This is the only motion model: no new state format, no keyframes.
    """
    pts = a.get("path") or []
    if not isinstance(pts, (list, tuple)) or len(pts) < 2:
        return None
    clean = []
    for p in pts:
        try:
            q = [float(p[0]), float(p[1]), float(p[2])]
            if len(p) > 3:
                q.append(float(p[3]))
        except (TypeError, ValueError, IndexError):
            return None
        clean.append(q)
    lengths = []
    total = 0.0
    for i in range(len(clean) - 1):
        d = math.dist(clean[i][:3], clean[i + 1][:3])
        lengths.append(d)
        total += d
    if total <= 1e-9:
        p0 = clean[0]
        return (p0[0], p0[1], p0[2], p0[3] if len(p0) > 3 else None)
    speed = float(a.get("speed") or 0.08)
    t0 = float(a.get("t0") or 0.0)
    u = max(0.0, float(now) - t0) * speed
    if a.get("loop"):
        u = u % 1.0
    else:
        u = min(u, 1.0)
    target = u * total
    acc = 0.0
    seg = len(lengths) - 1
    for i, d in enumerate(lengths):
        if target <= acc + d or i == len(lengths) - 1:
            seg = i
            break
        acc += d
    d = lengths[seg]
    f = 0.0 if d <= 1e-9 else max(0.0, min(1.0, (target - acc) / d))
    p0, p1 = clean[seg], clean[seg + 1]
    yaw = None
    if len(p0) > 3 or len(p1) > 3:
        y0 = p0[3] if len(p0) > 3 else 0.0
        y1 = p1[3] if len(p1) > 3 else y0
        yaw = y0 + (y1 - y0) * f
    return (p0[0] + (p1[0] - p0[0]) * f,
            p0[1] + (p1[1] - p0[1]) * f,
            p0[2] + (p1[2] - p0[2]) * f, yaw)


def actor_pose(actor: dict, state: dict, now: float):
    """Merged actor + per-shot state -> (x, y, z, yaw, scale, visible) at `now`.

    A per-shot `at` is a deliberate blocking pose and wins; otherwise an actor
    with a path of two or more points moves along it.  Without either, the
    actor's static `at` is held for every frame.
    """
    st = dict(actor)
    st.update(state or {})
    at = st.get("at") or actor.get("at") or [0, 0, 0]
    yaw = float(st.get("yaw") or 0.0)
    traced = None if (state or {}).get("at") else eval_actor_path(st, now)
    if traced is not None:
        at = (traced[0], traced[1], traced[2])
        if traced[3] is not None:
            yaw = traced[3]
    return (float(at[0]), float(at[1]),
            float(at[2]) + float(st.get("z_off", 0) or 0), yaw,
            float(st.get("scale") or actor.get("scale") or 1.0),
            float(st.get("t0", 0) or 0) <= float(now) + 0.001)



def srgb(hex_str):
    v = hex_str.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(v[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def mat(name, colour, rough=0.55, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = srgb(colour)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        bsdf.inputs["Emission Color"].default_value = srgb(colour)
        bsdf.inputs["Emission Strength"].default_value = emit
    return m


# t70 content (ported from shorts/kit3d/short2p15.py): procedural grain and
# bump on the set materials.  Object-space noise, no image texture and no
# reference pixels, so it is reproducible frame to frame.
T70_GRAIN = float(os.environ.get("T70_GRAIN", "0.15"))
T70_GRAIN_SCALE = float(os.environ.get("T70_GRAIN_SCALE", "16.0"))
T70_GRAIN_BUMP = float(os.environ.get("T70_GRAIN_BUMP", "0.22"))
T70_WEAR = float(os.environ.get("T70_WEAR", "1.0"))
T70_ACTOR_M = float(os.environ.get("T70_ACTOR_M", "1.0"))


def weathered(name, colour, rough, grain=None, tex_scale=None, bump=None):
    grain = T70_GRAIN if grain is None else grain
    tex_scale = T70_GRAIN_SCALE if tex_scale is None else tex_scale
    bump = T70_GRAIN_BUMP if bump is None else bump
    if grain <= 0.0:
        return mat(name, colour, rough)
    m = mat(name, colour, rough)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = tex_scale
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    base = bsdf.inputs["Base Color"].default_value[:3]
    lo = tuple(max(0.0, c * (1.0 - grain)) for c in base) + (1.0,)
    hi = tuple(min(1.0, c * (1.0 + grain * 1.4)) for c in base) + (1.0,)
    stops = ramp.color_ramp.elements
    stops[0].position, stops[0].color = 0.32, lo
    stops[1].position, stops[1].color = 0.78, hi
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.06
    nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _rng(seed):
    """Deterministic 0..1 stream (LCG) so procedural wear is reproducible."""
    state = [int(seed) & 0xFFFFFFFF]

    def nxt():
        state[0] = (1103515245 * state[0] + 12345) & 0x7FFFFFFF
        return state[0] / float(0x7FFFFFFF)
    return nxt


def box(name, loc, size, material, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = (size[0], size[1], size[2])
    o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def sphere(name, loc, radius, material, parent=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12,
                                         radius=radius, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def capsule(name, loc, radius, depth, material, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius,
                                        depth=depth, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
try:
    scene.render.engine = "BLENDER_EEVEE"
except Exception:
    scene.render.engine = "BLENDER_WORKBENCH"

fmt = JOB["shots"][0]
scene.render.resolution_x = int(fmt["w"])
scene.render.resolution_y = int(fmt["h"])
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
try:
    scene.eevee.taa_render_samples = 16
except Exception:
    pass

world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (
    0.55, 0.56, 0.55, 1.0)
world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

P = JOB["palette"]
m_tan = weathered("tan", P["tan"], 0.62)
m_white = weathered("white", P["white"], 0.58)
m_grey = weathered("grey", P["grey"], 0.5)
m_blue = mat("blue", P["blue"], 0.45)
m_cyan = mat("cyan", P["cyan"], 0.4, emit=2.0)
m_dark = weathered("dark", "#20262E", 0.45)
# Ground planes stay matte: the reference floor carries almost no edge
# energy, so grain there would only add unmatched gradients (t70).
m_tan_flat = mat("tan_flat", P["tan"], 0.62)
m_grey_flat = mat("grey_flat", P["grey"], 0.5)
m_skin = mat("skin", "#B98A6B", 0.6)

# bunker set built from geometry, never from reference image planes
box("floor", (0, 0, -0.15), (30, 30, 0.3), m_tan_flat)
box("back_wall", (0, 8.0, 2.6), (16, 0.4, 5.2), m_grey_flat)
box("left_wall", (-6.0, 2.0, 2.2), (0.4, 12, 4.4), m_grey)
set_right_wall = box("right_wall", (6.0, 2.0, 2.2), (0.4, 12, 4.4), m_grey)
box("parapet_l", (-2.2, 1.6, 0.7), (3.2, 0.5, 1.4), m_tan)
box("parapet_r", (2.4, 1.8, 0.6), (2.6, 0.5, 1.2), m_tan)
for i in range(4):
    box("step_%d" % i, (-1.3, 2.8 + i * 0.55, 0.18 + i * 0.34),
        (4.2, 0.55, 0.36 + i * 0.68), m_white)
box("cover_front", (1.9, -1.4, 0.45), (1.8, 0.6, 0.9), m_grey_flat)
box("cover_side", (-2.3, -1.2, 0.32), (1.0, 0.7, 0.64), m_grey_flat)
box("grid_bb", (0, 7.6, 2.6), (10, 0.12, 4.4), m_blue)
for i in range(9):
    x = -4.4 + i * 1.1
    box("grid_v_%d" % i, (x, 7.52, 2.6), (0.035, 0.04, 4.2), m_cyan)
for j in range(7):
    z = 0.55 + j * 0.65
    box("grid_h_%d" % j, (0, 7.52, z), (9.0, 0.04, 0.035), m_cyan)

# t85/t87: per-shot foreground set pieces (generated blocks only).  A scene
# may declare ``set.extra`` as a list of {name, loc, size, mat}; the blocks are
# built lazily from the scene the shot carries and shown only while that shot
# renders, so one shot can gain a foreground cover mass without touching the
# other thirteen.  (The render payload carries scenes per shot, not a
# top-level list, so this cannot be built at import time.)
EXTRA_BY_SCENE = {}


def scene_extras(sc):
    sid = str(sc.get("id") or "")
    if sid not in EXTRA_BY_SCENE:
        objs = []
        specs = (sc.get("set") or {}).get("extra") or []
        for k, b in enumerate(specs):
            m = m_white if str(b.get("mat") or "white") == "white" else m_grey
            o = box("set_%s_%d" % (sid, k), b["loc"], b["size"], m)
            o.hide_render = True
            objs.append(o)
        EXTRA_BY_SCENE[sid] = objs
    return EXTRA_BY_SCENE[sid]

# t70 content: procedural tread/riser wear.  Tread joints, chip shadows and
# riser streaks on the stair set, deterministic LCG scatter, generated
# geometry only.
if T70_WEAR > 0.0:
    _r = _rng(70)

    def chip(name, size, centre, material):
        box(name, centre, tuple(v * T70_WEAR for v in size), material)

    def wear_tread(tag, y0, z_top, depth, x0, width):
        ny = max(1, int(round(depth / 0.075)))
        for k in range(ny):
            gy = y0 - depth / 2.0 + (k + 0.5) * depth / ny
            chip("%s_joint_%d" % (tag, k), (width, 0.009, 0.006),
                 (x0, gy, z_top + 0.003), m_dark)
        for k in range(7):
            cx = x0 - width / 2.0 + 0.22 + (width - 0.44) * _r()
            cy = y0 - depth / 2.0 + depth * (0.12 + 0.76 * _r())
            chip("%s_chip_%d" % (tag, k),
                 (0.04 + 0.11 * _r(), 0.012 + 0.02 * _r(), 0.004),
                 (cx, cy, z_top + 0.004),
                 m_grey if _r() < 0.6 else m_dark)
        for k in range(3):
            sx = x0 - width / 2.0 + 0.3 + (width - 0.6) * _r()
            chip("%s_risk_%d" % (tag, k),
                 (0.007 + 0.006 * _r(), 0.006, max(0.05, z_top * 0.8)),
                 (sx, y0 - depth / 2.0 - 0.004, z_top * 0.5), m_grey)

    for i in range(4):
        wear_tread("step_wear_%d" % i, 2.8 + i * 0.55, 0.36 + 0.68 * i,
                   0.55, -1.3, 4.2)
    wear_tread("landing_wear", 4.45, 2.4, 0.55, -1.3, 4.2)


def clear_actor(root):
    for child in list(root.children):
        bpy.data.objects.remove(child, do_unlink=True)
    bpy.data.objects.remove(root, do_unlink=True)


def make_soldier(aid, colour, state):
    root = bpy.data.objects.new("actor_" + aid, None)
    scene.collection.objects.link(root)
    body = mat("body_" + aid, colour, 0.26)
    cap = mat("armour_" + aid, P["tan"], 0.26)
    helmet = mat("helmet_" + aid, P["grey"], 0.3)
    # 1.8 m placeholder: legs, torso, helmet, rifle
    for side in (-1, 1):
        capsule(aid + "_leg" + str(side), (side * 0.12, 0, 0.42),
                0.11, 0.8, body, root)
    capsule(aid + "_torso", (0, 0, 1.12), 0.24, 0.72, cap, root)
    sphere(aid + "_head", (0, 0, 1.62), 0.15, m_skin, root)
    sphere(aid + "_helmet", (0, 0, 1.7), 0.19, helmet, root,
           scale=(1, 1, 0.6))
    box(aid + "_rifle", (0.27, -0.35, 1.15), (0.06, 0.06, 0.9), m_dark, root)
    return root


def make_imported(aid, path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    roots = [o for o in bpy.data.objects
             if o not in before and o.parent is None]
    if not roots:
        return None
    root = bpy.data.objects.new("actor_" + aid, None)
    scene.collection.objects.link(root)
    for o in roots:
        o.parent = root
    # normalise height to 1.8 m and put the feet on z=0
    lo = [1e9, 1e9, 1e9]
    hi = [-1e9, -1e9, -1e9]
    for o in roots:
        for corner in o.bound_box:
            w = o.matrix_world @ Vector(corner)
            for k in range(3):
                lo[k] = min(lo[k], w[k])
                hi[k] = max(hi[k], w[k])
    height = max(hi[2] - lo[2], 0.01)
    s = 1.8 / height
    for o in roots:
        o.scale = tuple(v * s for v in o.scale)
        o.location = (o.location[0] * s, o.location[1] * s,
                      (o.location[2] - lo[2]) * s)
    return root


actors = []
for a in JOB.get("actors") or []:
    aid = str(a.get("id") or a.get("kind") or "actor")
    if str(a.get("kind")) == "soldier" and JOB.get("soldier_glb"):
        root = make_imported(aid, JOB["soldier_glb"])
    else:
        root = None
    if root is None:
        root = make_soldier(aid, str(a.get("colour") or "#2E6FA8"),
                            a.get("actor_states") or {})
    actors.append((aid, a, root))

cam_obj = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

sun_data = bpy.data.lights.new("sun", type="SUN")
sun_data.energy = 4.0
sun_data.angle = math.radians(2.0)
sun = bpy.data.objects.new("sun", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(52), 0.0, math.radians(-38))

fill = bpy.data.lights.new("fill", type="AREA")
fill.energy = 220.0
fill.size = 6.0
fo = bpy.data.objects.new("fill", fill)
scene.collection.objects.link(fo)
fo.location = (-4, -3, 5)
look_at(fo, (0, 1, 1.2))


def lerp(a, b, u):
    return float(a) + (float(b) - float(a)) * u


# t70 content: the reference shot's energy centroid drifts through the shot,
# so each shot's camera carries a keyed start/mid/end offset on top of the
# authored look interpolant.  Offsets are zero at the shot's mid point, which
# keeps the merged grid-camera solve exact there.  Defaults are t70's tuned
# values; env-switchable like the still renderer.
def smoothstep(u):
    u = max(0.0, min(1.0, float(u)))
    return u * u * (3.0 - 2.0 * u)


def keyed(u, start, mid, end, anchors=(0.0, 0.5, 1.0)):
    """Piecewise smoothstep through (start, mid, end) at the given anchors.

    Anchors default to the shot boundaries/mid; a shot may declare its sample
    anchors ("u": [u_start, u_mid, u_end]) so a key is exact at the gate's
    sample time instead of being heavily diluted near the shot edge.
    """
    u0, um, u1 = (float(v) for v in triple(anchors, (0.0, 0.5, 1.0)))
    if u <= um:
        w = smoothstep((u - u0) / max(1e-6, um - u0))
        return float(start) + w * (float(mid) - float(start))
    w = smoothstep((u - um) / max(1e-6, u1 - um))
    return float(mid) + w * (float(end) - float(mid))


K_YAW_START = float(os.environ.get("T70_YAW_START", "7.0"))
K_YAW_END = float(os.environ.get("T70_YAW_END", "12.0"))
K_PITCH_START = float(os.environ.get("T70_PITCH_START", "0"))
K_PITCH_END = float(os.environ.get("T70_PITCH_END", "-6.0"))
K_RAD_START = float(os.environ.get("T70_RAD_START", "0"))
K_RAD_END = float(os.environ.get("T70_RAD_END", "0"))
K_LIFT_START = float(os.environ.get("T70_LIFT_START", "0"))
K_LIFT_END = float(os.environ.get("T70_LIFT_END", "0"))
# t70 actor keys, metres in set coordinates (x lateral, y depth, z up); the
# mid key is zero so the authored placement is exact at the shot's mid point.
CREEP_START = (0.0, 0.52, 0.05)
CREEP_END = (0.0, -0.78, -0.30)
# t82: per-shot tracks.  A scene's camera may carry
#   "keys": {"yaw": [s, m, e], "pitch": [...], "rad": [...], "lift": [...]}
# and an actor state may carry
#   "keys": {"move": [[sx, sy, sz], [mx, my, mz], [ex, ey, ez]]}
# (metres, set coordinates).  When present they replace the global t70
# profile above for that shot only, so one tuning profile is no longer forced
# on all 14 shots.  Missing keys fall back to the global values, which keeps
# an unkeyed job rendering exactly as before.
KEY_NAMES = ("yaw", "pitch", "rad", "lift")
GLOBAL_KEYS = {
    "yaw": (K_YAW_START, 0.0, K_YAW_END),
    "pitch": (K_PITCH_START, 0.0, K_PITCH_END),
    "rad": (K_RAD_START, 0.0, K_RAD_END),
    "lift": (K_LIFT_START, 0.0, K_LIFT_END),
}


def triple(value, default):
    try:
        if isinstance(value, (list, tuple)) and len(value) == 3:
            return tuple(float(v) for v in value)
    except (TypeError, ValueError):
        pass
    return tuple(float(v) for v in default)


def scene_keys(sc, name):
    keys = (sc.get("camera") or {}).get("keys") or {}
    return (triple(keys.get(name), GLOBAL_KEYS[name]),
            triple(keys.get("u"), (0.0, 0.5, 1.0)))


def actor_keys(state):
    keys = (state or {}).get("keys") or {}
    anchors = keys.get("u") or (0.0, 0.5, 1.0)
    move = keys.get("move")
    if isinstance(move, (list, tuple)) and len(move) == 3:
        try:
            return (tuple(tuple(float(v) for v in p) for p in move),
                    tuple(float(v) for v in anchors))
        except (TypeError, ValueError):
            pass
    return ((CREEP_START, (0.0, 0.0, 0.0), CREEP_END), (0.0, 0.5, 1.0))


def apply(sc):
    t0 = float(sc.get("t0") or 0)
    t1 = float(sc.get("t1") or t0 + 0.01)
    cam = sc.get("camera") or {}
    u = 0.0
    now = float(JOB["shots"][0]["time"])
    # caller passes the render time through the scene dict copy
    now = float(sc.get("_now", (t0 + t1) / 2.0))
    if t1 > t0:
        u = max(0.0, min(1.0, (now - t0) / (t1 - t0)))
    az = lerp(cam.get("az", 1.0), cam.get("az1", cam.get("az", 1.0)), u)
    rad = lerp(cam.get("rad", 4.0), cam.get("rad1", cam.get("rad", 4.0)), u)
    dy = lerp(cam.get("dy", 2.2), cam.get("dy1", cam.get("dy", 2.2)), u)
    fov = lerp(cam.get("fov", 39.0), cam.get("fov1", cam.get("fov", 39.0)), u)
    yaw_key, anchors = scene_keys(sc, "yaw")
    yaw_off = keyed(u, *yaw_key, anchors)
    pitch_off = keyed(u, *scene_keys(sc, "pitch")[0], anchors)
    rad_off = keyed(u, *scene_keys(sc, "rad")[0], anchors)
    lift_off = keyed(u, *scene_keys(sc, "lift")[0], anchors)
    az = az + math.radians(yaw_off)
    rad = rad * (1.0 + rad_off)
    dy = dy + lift_off
    target = cam.get("at") or [0, 0.8, 1.2]
    if not isinstance(target, (list, tuple)) or len(target) < 3:
        target = [0, 0.8, 1.2]
    cam_obj.location = (rad * math.sin(az), -rad * math.cos(az), dy)
    look_at(cam_obj, (target[0], target[1], target[2]))
    if abs(pitch_off) > 1e-9:
        cam_obj.rotation_euler.rotate_axis("X", math.radians(pitch_off))
    cam_obj.data.angle = math.radians(max(8.0, fov))
    # t85: per-shot set reshape.  A scene may move the right-hand wall outward
    # so a camera that the global wall would swallow sees the set instead.
    # Every other shot keeps the authored wall position.
    set_ov = sc.get("set") or {}
    try:
        wall_x = float(set_ov.get("right_wall_x", 6.0))
    except (TypeError, ValueError):
        wall_x = 6.0
    set_right_wall.location.x = wall_x
    _sid_now = str(sc.get("id") or "")
    scene_extras(sc)
    for _sid_ex, _objs in EXTRA_BY_SCENE.items():
        _show = _sid_ex == _sid_now
        for _o in _objs:
            _o.hide_render = not _show
    states = sc.get("actor_states") or {}
    for aid, a, root in actors:
        state = states.get(aid) or {}
        x, y, z, yaw, scale, visible = actor_pose(a, state, now)
        move, m_anchors = actor_keys(state)
        cx = keyed(u, move[0][0], move[1][0], move[2][0], m_anchors) * T70_ACTOR_M
        cy = keyed(u, move[0][1], move[1][1], move[2][1], m_anchors) * T70_ACTOR_M
        cz = keyed(u, move[0][2], move[1][2], move[2][2], m_anchors) * T70_ACTOR_M
        root.hide_render = not visible
        root.location = (x + cx * scale, y + cy * scale, z + cz * scale)
        root.scale = (scale, scale, scale)
        root.rotation_euler = (0.0, 0.0, yaw)


chunk = JOB.get("chunk") or {"index": 0, "count": 1, "total": len(JOB["shots"])}
rendered = 0
for shot in JOB["shots"]:
    sc = dict(shot["scene"])
    sc["_now"] = shot["time"]
    apply(sc)
    scene.render.resolution_x = int(shot["w"])
    scene.render.resolution_y = int(shot["h"])
    out = shot["out"]
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    part = out + ".part.png"
    scene.render.filepath = part
    bpy.ops.render.render(write_still=True)
    if not os.path.isfile(part) or os.path.getsize(part) == 0:
        print("BLENDER_MISSING %s" % out)
        sys.exit(3)
    os.replace(part, out)
    rendered += 1

print("BLENDER_DONE chunk=%d/%d rendered=%d total=%d"
      % (int(chunk["index"]) + 1, int(chunk["count"]), rendered,
         int(chunk["total"])))
