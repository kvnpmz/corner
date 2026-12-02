#!/usr/bin/env python3
"""Blender picture path for frames.py.

`renderer: blender` projects get scene/blender.json from compile.py.  This
module renders that job through one headless Blender process.  It never reads
or writes scene/EDIT.tsx; raea remains the default renderer.

Stills are one PNG per scene at 720x1280 (the project `res`).  A full render
writes frames/f_%05d.png.  Assets are placeholders until the production soldier
GLB and bunker set land; both are looked up by path and the primitives remain
the fallback.
"""
import inspect
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BLENDER_BIN = os.environ.get("BLENDER_BIN") or shutil.which("blender") or "/usr/sbin/blender"
ROOT = Path(__file__).resolve().parents[1]
GLB_PATHS = (
    os.environ.get("BLENDER_SOLDIER_GLB") or "",
    str(ROOT.parent / "assets" / "blender" / "soldier.glb"),
    "/workspace/tools/thirdparty/soldier_test.glb",
)


def die(reason):
    print("STEP fail blender " + reason)
    sys.exit(1)


def job_path(proj: Path) -> Path:
    return proj / "scene" / "blender.json"


def load_job(proj: Path) -> dict:
    p = job_path(proj)
    if not p.exists():
        die("no scene/blender.json; run compile.py first (" + str(p) + ")")
    try:
        return json.loads(p.read_text())
    except Exception as exc:
        die("cannot read scene/blender.json: %s" % exc)


def soldier_glb() -> str:
    for cand in GLB_PATHS:
        if cand and Path(cand).is_file():
            return cand
    return ""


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


def _injected() -> str:
    return (inspect.getsource(eval_actor_path).rstrip() + "\n\n\n"
            + inspect.getsource(actor_pose).rstrip() + "\n")


def _shots_stills(job: dict, proj: Path) -> list:
    fmt = job.get("format") or {}
    w, h = int(fmt.get("width") or 720), int(fmt.get("height") or 1280)
    out = proj / "frames" / "stills"
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.png"):
        f.unlink()
    shots = []
    for i, sc in enumerate(job.get("scenes") or []):
        t = (float(sc.get("t0") or 0) + float(sc.get("t1") or 0)) / 2.0
        shots.append({
            "out": str(out / ("%02d_%s.png" % (i, sc.get("id") or "s"))),
            "time": round(t, 3), "scene": sc, "w": w, "h": h,
        })
    return shots


def _shots_frames(job: dict, proj: Path) -> list:
    fmt = job.get("format") or {}
    w, h = int(fmt.get("width") or 720), int(fmt.get("height") or 1280)
    fps = int(fmt.get("fps") or 30)
    dur = float(fmt.get("dur") or 0)
    total = int(round(dur * fps))
    scenes = sorted(job.get("scenes") or [], key=lambda s: float(s.get("t0") or 0))
    if not scenes or total <= 0:
        die("job has no scenes or duration")
    out = proj / "frames"
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("f_*.png"):
        f.unlink()
    shots = []
    si = 0
    for i in range(total):
        t = i / float(fps)
        while si + 1 < len(scenes) and t >= float(scenes[si + 1].get("t0") or 0):
            si += 1
        shots.append({
            "out": str(out / ("f_%05d.png" % i)),
            "time": round(t, 3), "scene": scenes[si], "w": w, "h": h,
        })
    return shots


def render(proj: Path, job: dict, shots: list) -> int:
    if not Path(BLENDER_BIN).exists() and not shutil.which(BLENDER_BIN):
        die("blender binary not found at " + BLENDER_BIN)
    payload = {
        "renderer": "blender",
        "palette": {
            "tan": "#C8A76A", "white": "#E8E2D2", "grey": "#77808A",
            "blue": "#2E6FA8", "cyan": "#7FD8FF",
        },
        "actors": job.get("actors") or [],
        "soldier_glb": soldier_glb(),
        "shots": shots,
    }
    job_file = Path(tempfile.mkstemp(prefix="bunker_job_", suffix=".json")[1])
    script_file = Path(tempfile.mkstemp(prefix="bunker_render_", suffix=".py")[1])
    try:
        job_file.write_text(json.dumps(payload))
        script_file.write_text(
            RENDER_SCRIPT.replace("@@ACTOR_POSE@@", _injected()))
        cmd = [BLENDER_BIN, "-b", "--factory-startup", "--python", str(script_file),
               "--", str(job_file)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        text = (r.stdout + r.stderr).strip()
        if r.returncode != 0:
            tail = [l for l in text.splitlines() if l.strip()][-6:]
            die("blender exited %d | %s" % (r.returncode, " | ".join(tail)))
        missing = [s["out"] for s in shots if not Path(s["out"]).is_file()]
        if missing:
            tail = [l for l in text.splitlines() if l.strip()][-4:]
            die("blender wrote %d of %d | missing %s | %s"
                % (len(shots) - len(missing), len(shots), missing[0],
                   " | ".join(tail)))
        return 0
    finally:
        for f in (job_file, script_file):
            try:
                f.unlink()
            except OSError:
                pass


def main(proj: Path, look: dict, stills: bool = False) -> int:
    job = load_job(proj)
    shots = _shots_stills(job, proj) if stills else _shots_frames(job, proj)
    if not shots:
        die("no scenes to render")
    rc = render(proj, job, shots)
    if rc != 0:
        return rc
    if stills:
        out = proj / "frames" / "stills"
        pngs = sorted(out.glob("*.png"))
        n = len(pngs)
        fmt = job.get("format") or {}
        w, h = int(fmt.get("width") or 720), int(fmt.get("height") or 1280)
        prev = proj / "preview" / "stills"
        prev.mkdir(parents=True, exist_ok=True)
        for f in prev.glob("*.png"):
            f.unlink()
        for f in pngs:
            shutil.copy2(f, prev / f.name)
        (out / "stills.json").write_text(json.dumps(
            {"renderer": "blender", "lookHash": look.get("lookHash", ""),
             "count": n, "size": [w, h]}, indent=1))
        print("STEP ok stills %d %s %dx%d" % (n, out, w, h))
        return 0 if n == len(job.get("scenes") or []) else 1
    fmt = job.get("format") or {}
    w, h = int(fmt.get("width") or 720), int(fmt.get("height") or 1280)
    fps = int(fmt.get("fps") or 30)
    n = len(list((proj / "frames").glob("f_*.png")))
    (proj / "frames" / "frames.json").write_text(json.dumps(
        {"renderer": "blender", "lookHash": look.get("lookHash", ""),
         "count": n, "fps": fps, "size": [w, h]}, indent=1))
    print("STEP ok frames %d png blender %dx%d %dfps" % (n, w, h, fps))
    return 0


RENDER_SCRIPT = r'''
import bpy
import json
import math
import sys
from mathutils import Vector

JOB = json.load(open(sys.argv[-1]))


@@ACTOR_POSE@@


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
m_tan = mat("tan", P["tan"], 0.62)
m_white = mat("white", P["white"], 0.58)
m_grey = mat("grey", P["grey"], 0.5)
m_blue = mat("blue", P["blue"], 0.45)
m_cyan = mat("cyan", P["cyan"], 0.4, emit=2.0)
m_dark = mat("dark", "#20262E", 0.45, metal=0.35)
m_skin = mat("skin", "#B98A6B", 0.6)

# bunker set built from geometry, never from reference image planes
box("floor", (0, 0, -0.15), (30, 30, 0.3), m_tan)
box("back_wall", (0, 8.0, 2.6), (16, 0.4, 5.2), m_grey)
box("left_wall", (-6.0, 2.0, 2.2), (0.4, 12, 4.4), m_grey)
box("right_wall", (6.0, 2.0, 2.2), (0.4, 12, 4.4), m_grey)
box("parapet_l", (-2.2, 1.6, 0.7), (3.2, 0.5, 1.4), m_tan)
box("parapet_r", (2.4, 1.8, 0.6), (2.6, 0.5, 1.2), m_tan)
for i in range(4):
    box("step_%d" % i, (-1.3, 2.8 + i * 0.55, 0.18 + i * 0.34),
        (4.2, 0.55, 0.36 + i * 0.68), m_white)
box("cover_front", (1.9, -1.4, 0.45), (1.8, 0.6, 0.9), m_grey)
box("cover_side", (-2.3, -1.2, 0.32), (1.0, 0.7, 0.64), m_grey)
box("grid_bb", (0, 7.6, 2.6), (10, 0.12, 4.4), m_blue)
for i in range(9):
    x = -4.4 + i * 1.1
    box("grid_v_%d" % i, (x, 7.52, 2.6), (0.035, 0.04, 4.2), m_cyan)
for j in range(7):
    z = 0.55 + j * 0.65
    box("grid_h_%d" % j, (0, 7.52, z), (9.0, 0.04, 0.035), m_cyan)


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
    target = cam.get("at") or [0, 0.8, 1.2]
    if not isinstance(target, (list, tuple)) or len(target) < 3:
        target = [0, 0.8, 1.2]
    cam_obj.location = (rad * math.sin(az), -rad * math.cos(az), dy)
    look_at(cam_obj, (target[0], target[1], target[2]))
    cam_obj.data.angle = math.radians(max(8.0, fov))
    states = sc.get("actor_states") or {}
    for aid, a, root in actors:
        x, y, z, yaw, scale, visible = actor_pose(a, states.get(aid) or {}, now)
        root.hide_render = not visible
        root.location = (x, y, z)
        root.scale = (scale, scale, scale)
        root.rotation_euler = (0.0, 0.0, yaw)


for shot in JOB["shots"]:
    sc = dict(shot["scene"])
    sc["_now"] = shot["time"]
    apply(sc)
    scene.render.resolution_x = int(shot["w"])
    scene.render.resolution_y = int(shot["h"])
    scene.render.filepath = shot["out"]
    bpy.ops.render.render(write_still=True)

print("BLENDER_DONE %d" % len(JOB["shots"]))
'''
