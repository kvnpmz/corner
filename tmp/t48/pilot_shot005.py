#!/usr/bin/env python3
"""t48 pilot: shot_005 (3.267 s stair descent) three ways.

(a) blocking      - one pose, root moves along the stair line (t47 path/speed)
(b) 3-pose        - three key poses per gait cycle, pose-to-pose (snapped)
(c) 3-pose + in-between - the same three keys, linear in-betweens

plus (c+) 3-pose + ONE extra in-between key (mid-swing), the cheap fix.

Renders four frames per variant at 720x1280 on the production set and the
production shot_005 camera, scores each against the reference with t40's
instrument (picture_gate.compare), and measures foot planting from the same
joint numbers the picture is built from.

Run:
  /workspace/venv/bin/python tmp/t48/pilot_shot005.py
"""
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "shorts" / "scripts"))
import blender_render as br  # noqa: E402

PROJ = Path("/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts")
OUT = ROOT / "tmp" / "t48" / "out"
REF = "/workspace/shorts/ref/fs-ytP2dzZs/video.mp4"
GLB = "/workspace/assets/blender/soldier.glb"

# --- stair geometry the descent is staged on (pilot flight) -----------------
STAIR_X = -0.325
TREAD = 0.55
RISE = 0.34
STEPS = 4
FLOOR_Z = 0.0


def tread_top(y: float) -> float:
    """Top surface of the pilot flight at depth y (0.0 = courtyard floor)."""
    k = math.floor((y + 0.05) / TREAD)
    if k < 0:
        return FLOOR_Z
    if k >= STEPS:
        return RISE * STEPS
    return RISE * (k + 1)


# --- root motion: t47 path/speed along the stair line -----------------------
Y0, Z0 = 1.95, 1.36                      # top of the flight, on tread 3
Y1, Z1 = -0.35, 0.0                      # bottom, on the floor
PATH = [[STAIR_X, Y0, Z0], [STAIR_X, Y1, Z1]]
ARC = math.dist(PATH[0], PATH[1])
V_GROUND = 0.55                          # m/s along the stair line
SPEED = V_GROUND / ARC                   # fraction of path per second
SHOT_T0, SHOT_T1 = 8.1, 11.367

# --- gait parameters --------------------------------------------------------
CYCLE = 1.10                             # metres of horizontal travel per cycle
F = CYCLE / 3.0                          # foot amplitude: world-stationary stance
HIPY, CHESTY, HEADY, SHOY = 0.86, 1.26, 1.49, 1.19


def leg(u: float):
    """(foot_y, foot_z, knee_y, knee_z) at cycle phase u for one leg.

    Stance is the first 2/3 of the cycle: the foot travels 2F backwards, so
    with CYCLE = 3F it is world-stationary while the root covers 3F.
    """
    u = u % 1.0
    if u < 2.0 / 3.0:
        fy = -F + 3.0 * F * u
        fz = 0.0
    else:
        s = (u - 2.0 / 3.0) * 3.0
        fy = F - 2.0 * F * s
        fz = 0.14 * math.sin(math.pi * s)
    ky = fy * 0.45
    kz = 0.45 + 0.55 * fz
    return fy, fz, ky, kz


def pose_at(u: float) -> dict:
    """Joint dict (local metres, 1.8 m figure, forward = -y) at phase u."""
    j = {"pelvis": [0.0, 0.0, HIPY], "chest": [0.0, 0.015, CHESTY],
         "head": [0.0, 0.03, HEADY],
         "rifle": [[0.0, 0.02, CHESTY - 0.08], [0.03, -0.98, CHESTY + 0.0]]}
    for tag, off, sx in (("l", 0.0, -1), ("r", 2.0 / 3.0, 1)):
        fy, fz, ky, kz = leg(u + off)
        j["hip_" + tag] = [sx * 0.115, 0.0, HIPY]
        j["knee_" + tag] = [sx * 0.13, ky, kz]
        j["foot_" + tag] = [sx * 0.13, fy, fz]
        j["shoulder_" + tag] = [sx * 0.20, 0.02, SHOY]
        j["elbow_" + tag] = [sx * 0.20, -0.16, CHESTY - 0.24]
        j["hand_" + tag] = [sx * 0.08, -0.33, CHESTY - 0.12]
    return j


def mix(a, b, t: float):
    if isinstance(a, (int, float)):
        return a + (b - a) * t
    if isinstance(a, dict):
        return {k: mix(a[k], b[k], t) for k in a}
    return [mix(x, y, t) for x, y in zip(a, b)]


def keys_pos(K: int):
    return [pose_at(k / float(K)) for k in range(K)]


def sample(K: int, u: float, snap: bool):
    ks = keys_pos(K)
    if snap:
        u = (math.floor(u * K + 0.5) / float(K)) % 1.0
    u = u % 1.0
    x = u * K
    i = int(math.floor(x)) % K
    t = 0.0 if snap else x - math.floor(x)
    return mix(ks[i], ks[(i + 1) % K], t)


VARIANTS = {
    "a_blocking": {"K": 1, "snap": True},          # one pose, no cycle
    "b_3pose": {"K": 3, "snap": True},             # pose-to-pose, 3 keys
    "c_3pose_inbetween": {"K": 3, "snap": False},  # 3 keys + linear in-betweens
    "cplus_swing_key": {"K": 4, "snap": False},    # + one mid-swing key
}
RENDER_T = [8.30, 9.87, 10.80, 11.30]
TRACK_T = [8.30, 9.87, 11.30]


def root_at(t: float):
    """t47 sampler: (x, y, z, yaw) along the stair line."""
    a = {"path": PATH, "speed": SPEED, "t0": SHOT_T0}
    r = br.eval_actor_path(a, t)
    return (r[0], r[1], r[2], 0.0 if r[3] is None else r[3])


def phase_at(t: float) -> float:
    """Cycle phase from HORIZONTAL travel, so stance feet stay put."""
    r = root_at(t)
    return ((Y0 - r[1]) / CYCLE) % 1.0


def world(j, root, s: float):
    x, y, z, yaw = root
    c, sn = math.cos(yaw), math.sin(yaw)
    out = {}
    for k, v in j.items():
        if k == "rifle":
            out[k] = [world({"p": p}, root, s)["p"] for p in v]
            continue
        out[k] = [x + s * (v[0] * c - v[1] * sn),
                  y + s * (v[0] * sn + v[1] * c),
                  z + s * v[2]]
    return out


def measure(name: str, cfg: dict, scale: float):
    rows = []
    prev = {}
    n = int(round((SHOT_T1 - SHOT_T0) * 30))
    for i in range(n + 1):
        t = SHOT_T0 + i / 30.0
        r = root_at(t)
        u = 0.0 if cfg["K"] == 1 else phase_at(t)
        w = world(sample(cfg["K"], u, cfg["snap"]), r, scale)
        row = {"t": round(t, 3), "root": [round(v, 3) for v in r[:3]],
               "tread": round(tread_top(r[1]), 3),
               "root_err": round(r[2] - tread_top(r[1]), 3)}
        for tag in ("l", "r"):
            f = w["foot_" + tag]
            ph = (u + (0.0 if tag == "l" else 2.0 / 3.0)) % 1.0
            stance = ph < 2.0 / 3.0
            slip = None
            if tag in prev and stance and prev[tag]["stance"]:
                slip = math.hypot(f[0] - prev[tag]["y"], f[1] - prev[tag]["vec_y"])
            row[tag] = {"y": round(f[1], 4), "vec_y": round(f[1], 4),
                        "z": round(f[2], 4), "stance": bool(stance),
                        "tread_err": round(f[2] - tread_top(f[1]), 3),
                        "slip_mm": None if slip is None else round(slip * 1000, 1)}
            prev[tag] = {"stance": stance, "vec_y": f[1], "y": f[0]}
        rows.append(row)
    st = [r[tag]["slip_mm"] for r in rows for tag in ("l", "r")
          if r[tag]["slip_mm"] is not None]
    te = [r[tag]["tread_err"] for r in rows for tag in ("l", "r")]
    return {"variant": name, "frames": rows,
            "slip_mm": {"n": len(st), "mean": round(sum(st) / len(st), 1) if st else None,
                        "max": round(max(st), 1) if st else None},
            "tread_err_m": {"min": round(min(te), 3), "max": round(max(te), 3)}}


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
    return text


def render_pilot(spec: dict, shots: list, glb: str) -> None:
    job = {"actors": spec["actors"]}
    payload = {"renderer": "blender",
               "palette": {"tan": "#C8A76A", "white": "#E8E2D2",
                           "grey": "#77808A", "blue": "#2E6FA8",
                           "cyan": "#7FD8FF"},
               "actors": job["actors"], "soldier_glb": glb, "shots": shots}
    jf = Path(tempfile.mkstemp(prefix="t48_job_", suffix=".json")[1])
    sf = Path(tempfile.mkstemp(prefix="t48_render_", suffix=".py")[1])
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


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    spec = json.loads((PROJ / "scene" / "spec.json").read_text())
    scene = dict(spec["scenes"][4])            # c05 = shot_005
    assert scene["id"] == "c05", scene["id"]
    states = dict(scene.get("actor_states") or {})
    blue = dict(states.get("blue") or {})
    blue.pop("at", None)                       # Juniper/t47: at = blocking
    blue.update({"pose": "creep", "yaw": 0.0, "scale": 1.15, "t0": SHOT_T0})
    states["blue"] = blue
    states["red"] = {"t0": 999}                # keep the pilot to one actor
    scene["actor_states"] = states
    # pilot camera: the tuned c05 camera crops a 2.06 m figure on a raised
    # flight (see REPORT), so the descent is framed here, static and identical
    # for all variants so only the animation differs.
    scene["camera"] = {"at": [-0.3, 0.7, 1.4], "az": 1.0, "rad": 6.0,
                       "dy": 3.6, "fov": 52.0}
    scale = float(blue["scale"])

    # blue's own path is the stair line; per-shot at would override it
    actors = []
    for a in spec["actors"]:
        a = dict(a)
        if a.get("id") == "blue":
            a.update({"path": PATH, "speed": SPEED, "t0": SHOT_T0,
                      "loop": False, "yaw": 0.0})
        actors.append(a)
    spec = dict(spec, actors=actors)

    shots, index = [], {}
    for name, cfg in VARIANTS.items():
        for t in RENDER_T:
            out = OUT / ("%s_t%.2f.png" % (name, t))
            j = world(sample(cfg["K"], 0.0 if cfg["K"] == 1 else phase_at(t),
                             cfg["snap"]), root_at(t), scale)
            shots.append({"out": str(out), "time": t,
                          "scene": dict(scene, joints=j),
                          "w": 720, "h": 1280})
            index[(name, t)] = out
    # production truth: the accepted static GLB, blocking pose, tuned position
    prod = dict(scene)
    prod["actor_states"] = dict(states, blue={"at": [-0.325, -0.438, 0.3],
                                             "pose": "creep", "yaw": -1.1,
                                             "scale": 1.25})
    out = OUT / "prod_glb_t9.87.png"
    prod_shot = {"out": str(out), "time": 9.87, "scene": prod,
                 "w": 720, "h": 1280}
    index[("prod_glb", 9.87)] = out

    print("rendering %d pilot frames (articulated primitives)" % len(shots))
    render_pilot(spec, shots, "")          # "" -> primitive path, posed
    print("rendering 1 production frame (accepted static GLB)")
    render_pilot(spec, [prod_shot], GLB)

    # rest-pose baseline for the armature acceptance criterion: the accepted
    # GLB at the origin, scale 1, from a fixed camera.  A rigged GLB must
    # reproduce this mask and bbox exactly, and keep the origin at the feet.
    rest_cam = {"at": [0.0, 0.0, 0.9], "az": 0.0, "rad": 3.2, "dy": 0.95,
                "fov": 40.0}
    rest = dict(scene, camera=rest_cam,
                actor_states={"blue": {"at": [0.0, 0.0, 0.0], "pose": "stand",
                                       "yaw": 0.0, "scale": 1.0, "t0": 0}})
    rest_out = OUT / "rest_glb.png"
    render_pilot(dict(spec, actors=[a for a in spec["actors"]
                                    if a.get("id") == "blue"]),
                 [{"out": str(rest_out), "time": 0.0, "scene": rest,
                   "w": 720, "h": 1280}], GLB)

    # --- measurements -------------------------------------------------------
    meas = {name: measure(name, cfg, scale) for name, cfg in VARIANTS.items()}
    (OUT / "measure.json").write_text(json.dumps(meas, indent=1))

    sys.path.insert(0, str(ROOT / "shorts" / "scripts"))
    import picture_gate as pg
    scores = []
    for (name, t), p in index.items():
        c = pg.compare(str(p), REF, t)
        scores.append({"variant": name, "t": t, "still": str(p), **c})
        print("  %-20s t=%.2f ssim=%.3f edge=%.3f"
              % (name, t, c.get("ssim", -1), c.get("edge", -1)))
    two = []
    for name in list(VARIANTS) + ["prod_glb"]:
        ts = TRACK_T if name != "prod_glb" else [9.87]
        if len(ts) != 3:
            continue
        gen = [OUT / ("%s_t%.2f.png" % (name, t)) for t in ts]
        if not all(p.is_file() for p in gen):
            continue
        refs = [pg.ref_frame(REF, t) for t in ts]
        gens = [pg.load_bgr(str(p)) for p in gen]
        two.append({"variant": name, **pg.two_time_consistency(gens, refs)})
    (OUT / "scores.json").write_text(json.dumps({"scores": scores, "two_time": two},
                                                indent=1))
    for r in two:
        print("  two_time %-20s %.2f" % (r["variant"], r["score"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
