#!/usr/bin/env python3
"""t49 pilot: shot_013 (0.4 s / 12 frames) - whip entry, leap, grenade flash.

This is the SEPARATE FX pilot for shot_013, not the shot_005 motion pilot.

Three animation variants, same set, same camera, same 12 frame times, so the
only thing that changes is how the leap is carried:

  a_glb_root    the accepted static GLB + root translation along the leap arc.
                This is the current actor model at its cheapest: one imported
                mesh, no pose, root path only (t47 sampler).
  b_rigid_pose  articulated primitives + ONE static leap pose + root arc.
                This is the most the current actor model can do without an
                armature (root translation + a baked pose).
  c_anim_pose   articulated primitives + three keys (take-off / tuck / land)
                interpolated per frame - the armature-equivalent motion built
                from the same primitives, i.e. what a rig would buy.

The flash is a warm point light keyed to the reference's measured light curve
(there is no visible fireball in these 12 frames; the fireball belongs to c14),
and smoke is placed after it the way the project's actor state says.

Run:
  /workspace/venv/bin/python tmp/t49/pilot_shot013.py
"""
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "shorts" / "scripts"))
import blender_render as br  # noqa: E402

PROJ = Path("/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts")
OUT = ROOT / "tmp" / "t49" / "out"
REF = "/workspace/shorts/ref/fs-ytP2dzZs/video.mp4"
GLB = "/workspace/assets/blender/soldier.glb"

# --- shot_013 timing --------------------------------------------------------
T0 = 36.6
T1 = 37.0
FPS = 30.0
N = 12
TIMES = [T0 + i / FPS for i in range(N)]

# --- the leap: root arc on the parapet --------------------------------------
# The production set's parapet_l is a 3.2 x 0.5 x 1.4 m wall (top z = 1.4) at
# y 1.35..1.85, x -3.8..-0.6.  The leap crosses that wall from the courtyard
# (y 1.0) into the bunker (y 2.2) on a parabola whose apex clears the top.
X_LEAP = -1.6
Y0, Y1 = 1.05, 1.95
FOOT_START, FOOT_APEX = 1.20, 1.70  # foot heights (wall top is 1.4)
FOOT_LOCAL = 0.62                 # every leap key keeps the feet at 0.62 local m
SCALE = 1.2


def foot_height(u: float) -> float:
    """Airborne the whole shot: no ground contact inside these 12 frames."""
    return (FOOT_START + (FOOT_APEX - FOOT_START) * math.sin(math.pi * u))


def leap_waypoints(offset: float, n: int = 9):
    pts = []
    for k in range(n):
        u = k / float(n - 1)
        pts.append([X_LEAP, Y0 + (Y1 - Y0) * u,
                    foot_height(u) - offset, math.pi])
    return pts


# the articulated figure's feet sit FOOT_LOCAL*SCALE above its root; the GLB's
# feet sit at its root (t48 rest baseline: min y == 0), so the two paths differ
# by exactly that offset - the root translation has to carry the difference.
PATH_ART = leap_waypoints(FOOT_LOCAL * SCALE)
PATH_GLB = leap_waypoints(0.0)
PATH = PATH_ART
SPEED = 1.0 / (T1 - T0)           # one pass over the path in the shot


# --- joint poses (local metres, 1.8 m figure, forward = -y) -----------------
def pose_static_leap() -> dict:
    """One baked leap pose: tucked legs, pitched torso, rifle forward."""
    j = {"pelvis": [0.0, 0.0, 0.86], "chest": [0.0, -0.03, 1.20],
         "head": [0.0, -0.07, 1.44],
         "rifle": [[0.02, -0.06, 1.12], [0.05, -0.92, 1.04]]}
    for tag, sx in (("l", -1), ("r", 1)):
        j["hip_" + tag] = [sx * 0.115, 0.0, 0.84]
        j["knee_" + tag] = [sx * 0.130, -0.24, 0.66]
        j["foot_" + tag] = [sx * 0.140, 0.12, FOOT_LOCAL]
        j["shoulder_" + tag] = [sx * 0.200, -0.02, 1.12]
        j["elbow_" + tag] = [sx * 0.190, -0.20, 1.02]
        j["hand_" + tag] = [sx * 0.100, -0.35, 0.98]
    return j


def pose_stand() -> dict:
    j = {"pelvis": [0.0, 0.0, 0.86], "chest": [0.0, 0.0, 1.22],
         "head": [0.0, -0.02, 1.46],
         "rifle": [[0.02, -0.02, 1.14], [0.05, -0.90, 1.08]]}
    for tag, sx in (("l", -1), ("r", 1)):
        j["hip_" + tag] = [sx * 0.115, 0.0, 0.86]
        j["knee_" + tag] = [sx * 0.125, 0.16, 0.50]
        j["foot_" + tag] = [sx * 0.130, 0.20, FOOT_LOCAL]
        j["shoulder_" + tag] = [sx * 0.200, 0.0, 1.14]
        j["elbow_" + tag] = [sx * 0.190, -0.14, 1.06]
        j["hand_" + tag] = [sx * 0.100, -0.28, 1.02]
    return j


def pose_land() -> dict:
    """Landing: legs reach down and forward, torso upright."""
    j = {"pelvis": [0.0, 0.0, 0.84], "chest": [0.0, 0.02, 1.18],
         "head": [0.0, 0.03, 1.42],
         "rifle": [[0.02, -0.02, 1.10], [0.05, -0.86, 1.02]]}
    for tag, sx in (("l", -1), ("r", 1)):
        j["hip_" + tag] = [sx * 0.115, 0.0, 0.84]
        j["knee_" + tag] = [sx * 0.130, -0.16, 0.52]
        j["foot_" + tag] = [sx * 0.140, -0.22, FOOT_LOCAL]
        j["shoulder_" + tag] = [sx * 0.200, 0.0, 1.10]
        j["elbow_" + tag] = [sx * 0.190, -0.16, 1.02]
        j["hand_" + tag] = [sx * 0.100, -0.30, 0.98]
    return j


def mix(a, b, t):
    if isinstance(a, (int, float)):
        return a + (b - a) * t
    if isinstance(a, dict):
        return {k: mix(a[k], b[k], t) for k in a}
    return [mix(x, y, t) for x, y in zip(a, b)]


KEYS = [(0.0, pose_stand()), (0.5, pose_static_leap()), (1.0, pose_land())]


def pose_at(u: float) -> dict:
    (u0, p0), (u1, p1) = KEYS[0], KEYS[1]
    if u > 0.5:
        (u0, p0), (u1, p1) = KEYS[1], KEYS[2]
    f = 0.0 if u1 == u0 else (u - u0) / (u1 - u0)
    return mix(p0, p1, max(0.0, min(1.0, f)))


# --- camera: the tuned c13 whip, with its broken target height corrected ----
# project.yaml c13 cam.at is [0.1, 1.4, -0.4]: z = -0.4 puts the look-at point
# 0.4 m *under* the set floor, so the tuned camera frames the floor and leaves
# a 1.5-2 m leaping figure out of the top of the frame.  az/rad/dy/fov are the
# tuned whip numbers; the target is lifted to the leap's mid-height and az1 is
# set so the background flow is the reference's 15.8 px/frame at 1080 wide.
CAM = {"at": [-1.55, 1.5, 1.20],
       "az": 1.48, "az1": 1.39,
       "rad": 4.064, "rad1": 3.95,
       "dy": 1.7, "dy1": 1.6,
       "fov": 39.1}

# --- flash: measured from the reference ------------------------------------
# Reference frames 1098-1109 (30 fps): warm pixel count (luma > 200, r > g > b)
# goes 61.5k at 36.60, 77.2k at 36.63, peak 79.0k at 36.67, 89.4k at 36.70,
# 58.5k at 36.73, 25.2k at 36.77, 9.8k at 36.80, ~5k from 36.83 on.  Mean luma
# 97 -> 122 at the peak -> 101 settled.  One warm light, no visible fireball.
FLASH = {"at": [-1.25, 2.55, 1.45], "t0": 36.60, "peak": 36.70,
         "end": 36.87, "gain": 1.55}
SMOKE = {"at": [-1.2, 2.6, 0.9], "t0": 36.80, "start": 0.10, "grow": 0.8}


# --- renderer script surgery -------------------------------------------------
def build_script() -> str:
    text = br.RENDER_SCRIPT.replace("@@ACTOR_POSE@@", br._injected())
    snip = (ROOT / "tmp" / "t48" / "pose_snippet.py").read_text()
    start = text.index("def make_soldier(")
    end = text.index("def make_imported(")
    text = text[:start] + snip + "\n\n" + text[end:]

    anchor = "        root.rotation_euler = (0.0, 0.0, yaw)"
    assert text.count(anchor) == 1
    text = text.replace(anchor, anchor + "\n        pose_apply(root, aid, "
                                        "sc.get('joints') or {})")

    old = '''actors = []
for a in JOB.get("actors") or []:
    aid = str(a.get("id") or a.get("kind") or "actor")
    if str(a.get("kind")) == "soldier" and JOB.get("soldier_glb"):
        root = make_imported(aid, JOB["soldier_glb"])
    else:
        root = None
    if root is None:
        root = make_soldier(aid, str(a.get("colour") or "#2E6FA8"),
                            a.get("actor_states") or {})
    actors.append((aid, a, root))'''
    assert text.count(old) == 1
    new = '''actors = []
for a in JOB.get("actors") or []:
    aid = str(a.get("id") or a.get("kind") or "actor")
    if str(a.get("kind")) == "soldier" and JOB.get("use_glb"):
        root = make_imported(aid, JOB["soldier_glb"])
    else:
        root = make_soldier(aid, str(a.get("colour") or "#2E6FA8"),
                            a.get("actor_states") or {})
    actors.append((aid, a, root))

flash_data = bpy.data.lights.new("flash", type="POINT")
flash_data.color = (1.0, 0.56, 0.16)
flash_data.shadow_soft_size = 0.5
flash_light = bpy.data.objects.new("flash", flash_data)
scene.collection.objects.link(flash_light)
flash_light.data.energy = 0.0
smoke_obj = sphere("smoke", (0.0, 0.0, -50.0), 0.5,
                   mat("smoke", "#B8B8B8", 0.9))
smoke_obj.scale = (0.01, 0.01, 0.01)


def fx_apply(sc):
    now = float(sc.get("_now") or 0.0)
    f = sc.get("fx") or {}
    fl = f.get("flash") or {}
    if fl:
        t0 = float(fl.get("t0") or 0.0)
        peak = float(fl.get("peak") or t0)
        end = float(fl.get("end") or peak)
        if now <= t0 or now >= end:
            e = 0.0
        elif now <= peak:
            e = (now - t0) / max(peak - t0, 1e-6)
        else:
            e = 0.5 + 0.5 * math.cos(math.pi * (now - peak)
                                     / max(end - peak, 1e-6))
        flash_light.data.energy = 900.0 * float(fl.get("gain") or 1.0) * e
        at = fl.get("at") or [0.0, 2.0, 1.4]
        flash_light.location = (at[0], at[1], at[2])
    sm = f.get("smoke") or {}
    if sm:
        d = max(0.0, now - float(sm.get("t0") or 0.0))
        s = float(sm.get("start") or 0.1) + float(sm.get("grow") or 0.0) * d
        at = sm.get("at") or [0.0, 3.0, 0.6]
        smoke_obj.location = (at[0], at[1], at[2] + 0.4 * d)
        smoke_obj.scale = (s, s, s)'''
    text = text.replace(old, new)

    loop_anchor = "    apply(sc)\n"
    assert text.count(loop_anchor) == 1
    text = text.replace(loop_anchor, "    apply(sc)\n    fx_apply(sc)\n")
    return text


def render_pilot(spec: dict, shots: list, use_glb: bool) -> None:
    payload = {"renderer": "blender",
               "palette": {"tan": "#C8A76A", "white": "#E8E2D2",
                           "grey": "#77808A", "blue": "#2E6FA8",
                           "cyan": "#7FD8FF"},
               "actors": spec["actors"],
               "soldier_glb": GLB if use_glb else "",
               "use_glb": bool(use_glb), "shots": shots}
    jf = Path(tempfile.mkstemp(prefix="t49_job_", suffix=".json")[1])
    sf = Path(tempfile.mkstemp(prefix="t49_render_", suffix=".py")[1])
    try:
        jf.write_text(json.dumps(payload))
        sf.write_text(build_script())
        r = subprocess.run([br.BLENDER_BIN, "-b", "--factory-startup",
                            "--python", str(sf), "--", str(jf)],
                           capture_output=True, text=True)
        missing = [s["out"] for s in shots if not Path(s["out"]).is_file()]
        if r.returncode != 0 or missing:
            tail = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()][-14:]
            print("BLENDER FAIL rc=%d missing=%d" % (r.returncode, len(missing)))
            print("\n".join(tail))
            raise SystemExit(1)
    finally:
        jf.unlink(missing_ok=True)
        sf.unlink(missing_ok=True)


# --- measurements ------------------------------------------------------------
def root_at(t: float, variant: str = "b_rigid_pose"):
    path = PATH_GLB if variant == "a_glb_root" else PATH_ART
    r = br.eval_actor_path({"path": path, "speed": SPEED, "t0": T0,
                            "loop": False}, t)
    return (r[0], r[1], r[2], 0.0 if r[3] is None else r[3])


def world_pose(j: dict, root, s: float) -> dict:
    x, y, z, yaw = root
    c, sn = math.cos(yaw), math.sin(yaw)
    out = {}
    for k, v in j.items():
        if k == "rifle":
            out[k] = [world_pose({"p": p}, root, s)["p"] for p in v]
            continue
        out[k] = [x + s * (v[0] * c - v[1] * sn),
                  y + s * (v[0] * sn + v[1] * c),
                  z + s * v[2]]
    return out


def arc_table(variant: str) -> list:
    rows = []
    for i, t in enumerate(TIMES):
        r = root_at(t, variant)
        u = (t - T0) / (T1 - T0)
        if variant == "a_glb_root":
            j = pose_stand()
        elif variant == "b_rigid_pose":
            j = pose_static_leap()
        else:
            j = pose_at(u)
        if variant == "a_glb_root":
            feet = [[r[0], r[1], r[2]], [r[0], r[1], r[2]]]
            head_z = r[2] + 1.74
            w = {"head": [r[0], r[1], head_z],
                 "pelvis": [r[0], r[1], r[2] + 0.86 * SCALE],
                 "foot_l": feet[0], "foot_r": feet[1]}
        else:
            w = world_pose(j, r, SCALE)
            feet = [w["foot_l"], w["foot_r"]]
            head_z = w["head"][2]
        screen = {k: project(w[k], t) for k in ("head", "pelvis",
                                                "foot_l", "foot_r")}
        rows.append({"frame": i, "t": round(t, 3), "u": round(u, 3),
                     "root": [round(v, 4) for v in r[:3]],
                     "feet_z": [round(f[2], 3) for f in feet],
                     "head_z": round(head_z, 3),
                     "screen": {k: [round(v[0], 1), round(v[1], 1)]
                                for k, v in screen.items()},
                     "clear_wall": round(min(f[2] for f in feet) - 1.4, 3)})
    return rows


def project(pt, t):
    """Project a world point through the pilot camera at time t."""
    t0, t1 = T0, T1
    u = max(0.0, min(1.0, (t - t0) / (t1 - t0)))
    az = CAM["az"] + (CAM["az1"] - CAM["az"]) * u
    rad = CAM["rad"] + (CAM["rad1"] - CAM["rad"]) * u
    dy = CAM["dy"] + (CAM["dy1"] - CAM["dy"]) * u
    pos = np.array([rad * math.sin(az), -rad * math.cos(az), dy])
    tgt = np.array(CAM["at"], dtype=float)
    f = tgt - pos
    f = f / np.linalg.norm(f)
    up = np.array([0.0, 0.0, 1.0])
    r = np.cross(f, up)
    r = r / np.linalg.norm(r)
    uu = np.cross(r, f)
    focal = (1280 / 2.0) / math.tan(math.radians(CAM["fov"]) / 2.0)
    d = np.array(pt, dtype=float) - pos
    z = d @ f
    return (360.0 + focal * (d @ r) / z, 640.0 - focal * (d @ uu) / z)


def camera_flow(pt) -> dict:
    a = project(pt, T0)
    b = project(pt, T1)
    return {"point": list(pt), "t0_px": [round(a[0], 1), round(a[1], 1)],
            "t1_px": [round(b[0], 1), round(b[1], 1)],
            "total_720": [round(b[0] - a[0], 1), round(b[1] - a[1], 1)],
            "per_frame_720": [round((b[0] - a[0]) / (N - 1), 2),
                              round((b[1] - a[1]) / (N - 1), 2)],
            "per_frame_1080": [round((b[0] - a[0]) / (N - 1) * 1.5, 2),
                               round((b[1] - a[1]) / (N - 1) * 1.5, 2)]}


def silhouette(path, bg_path) -> dict:
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    bg = np.asarray(Image.open(bg_path).convert("RGB")).astype(np.float32)
    d = np.abs(im - bg).max(2)
    m = d > 14
    ys, xs = np.nonzero(m)
    if len(xs) < 60:
        return None
    return {"n": int(len(xs)), "bbox": [int(xs.min()), int(xs.max()),
                                       int(ys.min()), int(ys.max())],
            "c": [round(float(xs.mean()), 1), round(float(ys.mean()), 1)]}


def blue_mask(path) -> tuple:
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.int32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    m = ((b - r > 25) & (b - g > 15) & (b > 45))
    ys, xs = np.nonzero(m)
    if len(xs) < 30:
        return None
    return {"n": int(len(xs)), "bbox": [int(xs.min()), int(xs.max()),
                                       int(ys.min()), int(ys.max())],
            "c": [round(float(xs.mean()), 1), round(float(ys.mean()), 1)]}


def img_stats(path) -> dict:
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    lum = im.mean(2)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    return {"luma": round(float(lum.mean()), 2),
            "warm_pct": round(float(((r > g) & (g > b)
                                     & (lum > 200)).mean() * 100), 2)}


def ref_stats(i: int) -> dict:
    p = ROOT / "tmp" / "t49" / "ref" / ("r%04d.png" % (1098 - 1092 + i))
    im = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
    lum = im.mean(2)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    return {"luma": round(float(lum.mean()), 2),
            "warm_pct": round(float(((r > g) & (g > b)
                                     & (lum > 200)).mean() * 100), 2)}


def shift_px(a_path, b_path) -> tuple:
    import cv2
    a = cv2.imread(str(a_path), cv2.IMREAD_GRAYSCALE).astype(np.float32)
    b = cv2.imread(str(b_path), cv2.IMREAD_GRAYSCALE).astype(np.float32)
    a = cv2.GaussianBlur(a, (5, 5), 1.0)
    b = cv2.GaussianBlur(b, (5, 5), 1.0)
    (dx, dy), _ = cv2.phaseCorrelate(a, b)
    return dx, dy


def sheet(paths_by_row: list, names: list, out_path) -> None:
    w, h = 180, 320
    rows = len(paths_by_row)
    cols = len(names)
    canvas = Image.new("RGB", (w * cols, h * rows), (0, 0, 0))
    for r, row in enumerate(paths_by_row):
        for c, p in enumerate(row):
            im = Image.open(p).convert("RGB").resize((w, h))
            canvas.paste(im, (c * w, r * h))
    canvas.save(out_path)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    spec = json.loads((PROJ / "scene" / "spec.json").read_text())
    scene = dict(spec["scenes"][12])           # c13 = shot_013
    assert scene["id"] == "c13", scene["id"]

    # only the soldier actor is rendered; flash is a light, smoke is an FX prop
    base = [dict(a) for a in spec["actors"] if a.get("id") == "blue"][0]

    # background-only frame at every shot time: the actor mask is the difference
    bg = {}
    for i, t in enumerate(TIMES):
        out = OUT / ("bg_f%02d.png" % i)
        sc = dict(scene, camera=CAM, fx={"flash": {"t0": 1e9}})
        render_pilot({"actors": [dict(base, t0=1e9)]},
                     [{"out": str(out), "time": t, "scene": sc,
                       "w": 720, "h": 1280}], use_glb=False)
        bg[i] = out

    variants = ["a_glb_root", "b_rigid_pose", "c_anim_pose"]
    index = {}
    for name in variants:
        path = PATH_GLB if name == "a_glb_root" else PATH_ART
        blue = dict(base, path=path, speed=SPEED, t0=T0, loop=False,
                    yaw=math.pi, scale=SCALE, pose="leap")
        shots = []
        for i, t in enumerate(TIMES):
            u = (t - T0) / (T1 - T0)
            joints = (pose_stand() if name == "a_glb_root"
                      else pose_static_leap() if name == "b_rigid_pose"
                      else pose_at(u))
            out = OUT / ("%s_f%02d.png" % (name, i))
            sc = dict(scene, camera=CAM, fx={"flash": FLASH, "smoke": SMOKE},
                      joints={} if name == "a_glb_root" else joints)
            shots.append({"out": str(out), "time": t, "scene": sc,
                          "w": 720, "h": 1280})
            index[(name, i)] = out
        print("rendering %s: %d frames" % (name, len(shots)))
        render_pilot({"actors": [blue]}, shots, use_glb=(name == "a_glb_root"))

    flow = {"probes": [camera_flow([-3.8, 1.85, 1.40]),
                       camera_flow([-1.6, 1.50, 1.60]),
                       camera_flow([1.1, 1.35, 1.40])],
            "reference_per_frame_1080": 15.8}

    # measurements
    result = {"shot": "shot_013", "t0": T0, "t1": T1, "frames": N,
              "camera": CAM, "flash": FLASH, "smoke": SMOKE,
              "leap": {"path_art": PATH_ART, "path_glb": PATH_GLB,
                       "apex_foot_z": FOOT_APEX, "start_foot_z": FOOT_START,
                       "speed": round(SPEED, 4)},
              "flow": flow, "variants": {}}
    for name in variants:
        rows = arc_table(name)
        stills = []
        for i in range(N):
            p = index[(name, i)]
            stills.append({"frame": i, "t": round(TIMES[i], 3),
                           "stats": img_stats(p),
                           "silhouette": silhouette(p, bg[i])})
        result["variants"][name] = {"arc": rows, "stills": stills}
    result["reference"] = [ref_stats(i) for i in range(N)]

    # t40 instrument, all 12 frames x 3 variants
    sys.path.insert(0, str(ROOT / "shorts" / "scripts"))
    import picture_gate as pg
    scores = []
    for name in variants:
        for i in range(N):
            c = pg.compare(str(index[(name, i)]), REF, TIMES[i])
            scores.append({"variant": name, "frame": i, "t": round(TIMES[i], 3),
                           "ssim": round(c.get("ssim", -1), 4),
                           "edge": round(c.get("edge", -1), 4)})
    result["picture_gate"] = scores

    # side-by-side sheet: reference, each variant, same frame index
    refs = [ROOT / "tmp" / "t49" / "ref" / ("r%04d.png" % (6 + i))
            for i in range(N)]
    rows = []
    for i in range(N):
        rows.append([refs[i]] + [index[(n, i)] for n in variants])
    sheet(rows, ["ref", "a_glb_root", "b_rigid_pose", "c_anim_pose"],
          OUT / "compare_sheet.png")

    (OUT / "measure.json").write_text(json.dumps(result, indent=1))
    for pr in flow["probes"]:
        print("flow @", pr["point"], "per frame 720", pr["per_frame_720"],
              "1080", pr["per_frame_1080"])
    for i in range(N):
        r = result["reference"][i]
        cells = []
        for name in variants:
            st = result["variants"][name]["stills"][i]
            sil = st["silhouette"]
            cells.append("%s %.0f/%.1f%s" % (name[0], st["stats"]["luma"],
                                             st["stats"]["warm_pct"],
                                             "" if not sil else " c=%s" % (sil["c"],)))
        arc = result["variants"]["b_rigid_pose"]["arc"][i]["screen"]
        print("f%02d t=%.2f ref %.1f/%.2f | %s | head=%s feet=%s"
              % (i, TIMES[i], r["luma"], r["warm_pct"], " | ".join(cells),
                 arc["head"], arc["foot_l"]))
    print("wrote", OUT / "measure.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
