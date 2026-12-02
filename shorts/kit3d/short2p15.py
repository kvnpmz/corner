"""The 2.15 s bunker shot as a single real-block still (t36).

Camera: the merged cyan-grid vanishing-point solve in out/camera_2p15.json
(focal 921.72 px, pitch -42.10 deg, roll -0.04 deg, yaw 59.39 deg).  Only those
values are used; the reconstruction location is pulled back along the solved
forward axis so the blue/cyan lattice owns the top band.

Set: block primitives only (tan walls/floor, white stair run and parapet, dark
alcove, grey floor and shelving, blue lattice at y=22 plus the horizontal
lattice floor the camera was solved from).  No traced geometry, no reference
frame in the still.

The yaw family relabelling is anchored to the set: stair tread edges run along
world +X and must vanish at the shallow point (u = +1095 px), not the steep one.

  blender -b --factory-startup --python shorts/kit3d/short2p15.py -- \
      --still shorts/kit3d/out/t36/still_2p15.png
  blender -b --factory-startup --python shorts/kit3d/short2p15.py -- --estimate
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import common  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CAM_JSON = os.path.join(HERE, "out", "camera_2p15.json")

WIDTH, HEIGHT = 720, 1280
CAM_BASE = (0.0, 0.0, 3.6)
PULLBACK = float(os.environ.get("T36_PULLBACK", "3.0"))
SET_SCALE = float(os.environ.get("T36_SCALE", "0"))     # 0 = solve from pullback
SKY_NEAR_Y = float(os.environ.get("T36_SKY_Y", "6.5"))

# Reference screen box for the actor only (measured from layout_2p15.json).
SOLDIER_BOX = (0.36111, 0.47969, 0.55694, 0.70078)
SOLDIER_PX_H = (SOLDIER_BOX[3] - SOLDIER_BOX[1]) * HEIGHT
SOLDIER_CX = (SOLDIER_BOX[0] + SOLDIER_BOX[2]) / 2.0
SOLDIER_CY = (SOLDIER_BOX[1] + SOLDIER_BOX[3]) / 2.0

TAN = "#B79A62"
WHITE = "#D6D0C0"
GREY = "#7A766C"
DARK = "#3A3733"
BLUE = "#4D74BE"
CYAN = "#7FD8FF"

# t64: shot 1 is described as "camera slowly pulls back/orbits", so the
# start/mid/end samples need a real camera move.  The solved camera is the mid
# sample; the move is an orbit about a vertical axis through the set anchor plus
# a slow dolly and lift, expressed as rates per second.  All rates default to 0,
# which reproduces the solved still exactly.
T_MID = 2.15
ORBIT_DEG_S = float(os.environ.get("T64_ORBIT_DEG_S", "1.0"))
DOLLY_S = float(os.environ.get("T64_DOLLY_S", "-0.02"))
LIFT_M_S = float(os.environ.get("T64_LIFT_M_S", "0.02"))


def move_camera(t: float, basis: Matrix, loc: Vector, anchor: Vector):
    """Camera at time ``t`` (s) for the shot's slow pull-back/orbit.

    Rotation about the vertical axis through ``anchor`` keeps the shot's
    vanishing-point solve (yaw/pitch/roll) at t = T_MID and lets the set show
    parallax at the track's other two samples.  Translation only: no reference
    geometry, no per-pixel reference information.
    """
    dt = float(t) - T_MID
    if abs(dt) < 1e-9 or not (ORBIT_DEG_S or DOLLY_S or LIFT_M_S):
        return basis.copy(), loc.copy()
    th = math.radians(ORBIT_DEG_S * dt)
    k = math.exp(DOLLY_S * dt)
    ax = Vector((anchor.x, anchor.y, 0.0))
    h = Vector((loc.x - ax.x, loc.y - ax.y, 0.0)) * k
    c, s = math.cos(th), math.sin(th)
    hr = Vector((c * h.x - s * h.y, s * h.x + c * h.y, 0.0))
    new_loc = ax + hr + Vector((0.0, 0.0, loc.z + LIFT_M_S * dt))
    new_basis = (Matrix.Rotation(th, 3, "Z") @ basis)
    return new_basis, new_loc


def camera_model(cam: dict):
    f = float(cam["focal_px"])
    right = Vector(cam["right"])
    up = Vector(cam["up"])
    fwd = Vector(cam["forward"])
    basis = Matrix(((right.x, up.x, -fwd.x),
                    (right.y, up.y, -fwd.y),
                    (right.z, up.z, -fwd.z)))
    loc = Vector(CAM_BASE) - PULLBACK * fwd
    return f, right, up, fwd, basis, loc


def project(P, f, right, up, fwd, loc):
    v = Vector(P) - loc
    x, y, z = right.dot(v), up.dot(v), fwd.dot(v)
    if z <= 1e-6:
        return None
    return (WIDTH / 2.0 + f * x / z, HEIGHT / 2.0 - f * y / z)


def set_frame(fwd, loc):
    """Local set coordinates are the world at no pullback; scale about the
    ground point the camera axis meets so pulling back does not shrink the set."""
    g0 = Vector(CAM_BASE) + (CAM_BASE[2] / -fwd.z) * fwd
    g = loc + (loc.z / -fwd.z) * fwd
    d0 = math.hypot(g0.x - CAM_BASE[0], g0.y - CAM_BASE[1])
    d1 = math.hypot(g.x - loc.x, g.y - loc.y)
    scale = SET_SCALE or (d1 / d0)
    return g0, g, scale


def _ramp_emission(name: str, emission_rgb, x0: float, x1: float,
                   e0: float, e1: float):
    """Emissive material whose strength ramps along the object's local X.

    ``Generated`` coordinates are 0..1 across the object's bounding box, so the
    ramp is independent of the block's world scale.  Diagnostic-free: the ramp
    is procedural, no reference pixels involved.
    """
    mat = common.material(name, "#05070C", 0.9, emission=1.0)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Emission Color"].default_value = (*emission_rgb, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = x0
    mr.inputs["From Max"].default_value = x1
    mr.inputs["To Min"].default_value = e0
    mr.inputs["To Max"].default_value = e1
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Emission Strength"])
    return mat


def main() -> int:
    still = common.arg("--still") or os.path.join(HERE, "out", "t36", "still_2p15.png")
    glb = common.arg("--soldier") or os.path.join(HERE, "out", "soldier.glb")
    t_single = float(common.arg("--time", str(T_MID)))
    samples_arg = common.arg("--samples")      # "start=0.05,mid=2.15,end=4.25"
    outdir = common.arg("--outdir")
    with open(glb, "rb") as fh:
        glb_bytes = fh.read()
    glb_sha = hashlib.sha256(glb_bytes).hexdigest()
    print("GLB %s %d B sha256 %s" % (glb, len(glb_bytes), glb_sha))

    with open(CAM_JSON, encoding="utf-8") as fh:
        cam = json.load(fh)
    f, right, up, fwd, basis, loc = camera_model(cam)
    g0, g, scale = set_frame(fwd, loc)

    common.reset()
    mats = {name: common.material(name, colour, 0.7)
            for name, colour in (("tan", TAN), ("white", WHITE), ("grey", GREY),
                                 ("dark", DARK), ("red", "#C0392B"))}
    mats["cyan"] = common.material("cyan", CYAN, 0.4,
                                   emission=float(os.environ.get("T55_CYAN", "0.75")))
    mats["blue"] = common.material("blue", "#05070C", 0.9, emission=1.15)
    nb = next(n for n in mats["blue"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    nb.inputs["Emission Color"].default_value = (0.075, 0.17, 0.50, 1.0)
    # Sky-floor brightness ramp: the reference band runs dark at frame-left to
    # light at frame-right, so the lattice floor's emission ramps along +X.
    mats["sky"] = _ramp_emission(
        "sky", (0.075, 0.17, 0.50),
        x0=float(os.environ.get("T55_RAMP_X0", "-4.0")),
        x1=float(os.environ.get("T55_RAMP_X1", "40.0")),
        e0=float(os.environ.get("T55_RAMP_E0", "0.55")),
        e1=float(os.environ.get("T55_RAMP_E1", "2.60")))
    common.world("#8FB0E0", 0.5)
    common.sun((0.55, 0.30, -0.78), strength=1.9, angle=1.6)
    bpy.ops.object.light_add(type="AREA", location=(0.5, -1.5, 5.0))
    fill = bpy.context.object
    fill.data.energy = 150.0
    fill.data.size = 6.0
    fill.rotation_euler = (Vector((2.4, 1.6, 0.9)) - fill.location).to_track_quat("-Z", "Y").to_euler()

    def P(p):
        return tuple(g[i] + scale * (float(p[i]) - g0[i]) for i in range(3))

    def B(name, size, centre, mat, bevel=0.0):
        common.box(name, tuple(float(s) * scale for s in size), P(centre), mat, bevel=bevel)

    # --- tan architecture -------------------------------------------------
    # t58: the tan floor is shortened along +X so it no longer reaches the
    # top-right corner of frame (the reference has lattice sky there).
    fx = float(os.environ.get("T58_FLOOR_X", "34.0"))
    B("tan_floor", (fx, 30.0, 0.3), (3.43 - (40.0 - fx) / 2.0, -4.0, -0.15),
      mats["tan"])
    # Tall wall along +Y at constant x: its top edge is the reference skyline.
    # t58 layout correction: the near (frame-left) end is shortened so the
    # white mass can own the upper-left band instead of the wall's top face.
    tan_y0 = float(os.environ.get("T58_TAN_Y0", "1.6"))
    tan_h = float(os.environ.get("T58_TAN_H", "1.4"))
    B("tan_wall", (0.6, 7.0 - tan_y0, tan_h),
      (3.4, (7.0 + tan_y0) / 2.0, tan_h / 2.0), mats["tan"])
    B("tan_wall_near", (0.6, tan_y0 + 4.0, 1.0),
      (3.4, (tan_y0 - 4.0) / 2.0, 0.5), mats["tan"])
    B("tan_wall_base", (0.8, 11.0, 0.9), (3.5, 1.5, 0.45), mats["tan"], bevel=0.03)
    # White mass, upper-left: it is the shortened wall's near end, raised above
    # the tan section so the bright band lands at screen y 0.11-0.29.
    B("white_upper",
      (float(os.environ.get("T58_W_SIZE_X", "0.4")),
       float(os.environ.get("T58_W_SIZE_Y", "0.8")),
       float(os.environ.get("T58_W_SIZE_Z", "0.58"))),
      (float(os.environ.get("T58_W_X", "3.0")),
       float(os.environ.get("T58_W_Y", "3.0")),
       float(os.environ.get("T58_W_Z", "2.04"))), mats["white"], bevel=0.02)

    # --- white stair run (treads long along X, run along +Y) --------------
    for i in range(8):
        z = 0.18 + i * 0.09
        y = 0.15 + i * 0.23
        B("white_step_%d" % i, (2.2, 0.25, z), (2.9, y, z / 2.0), mats["white"], bevel=0.012)
        # Tread nosing: a crisp shadow line at each step edge.  The reference's
        # stair band is the densest edge band in the frame; without a physical
        # nosing the white treads shade almost flat.
        if os.environ.get("T55_NOSING", "1") != "0":
            B("dark_nose_%d" % i, (2.2, 0.028, 0.022),
              (2.9, y - 0.125, z - 0.005), mats["dark"], bevel=0.004)
    B("white_landing", (2.2, 0.8, 0.95), (2.9, 2.05, 0.475), mats["white"], bevel=0.02)
    # White parapet at the head of the stairs, upper-left in frame.
    B("white_parapet", (1.0, 0.8, 0.8), (4.0, 2.8, 1.3), mats["white"], bevel=0.02)


    # --- near floor: tan left, grey right --------------------------------
    B("grey_floor", (2.1, 2.0, 0.22), (2.4, -0.40, 0.11), mats["grey"])
    B("tan_apron", (6.0, 3.0, 0.2), (-0.6, -0.6, 0.1), mats["tan"])

    # --- blue lattice: the y=22 sky wall plus the horizontal lattice floor
    # the camera was solved from (both horizontal families hit the horizon).
    common.box("blue_wall", (90.0, 0.2, 46.0), (0.0, 22.0, 21.0), mats["blue"])
    for i in range(38):
        x = -22.2 + i * 1.2
        common.cylinder("cyan_wall_v%02d" % i, 0.028, 46.0, (x, 21.85, 21.0),
                        mats["cyan"], rotation=(math.pi / 2, 0.0, 0.0), vertices=6)
    for j in range(39):
        z = -2.0 + j * 1.2
        common.cylinder("cyan_wall_h%02d" % j, 0.028, 90.0, (0.0, 21.85, z),
                        mats["cyan"], rotation=(0.0, math.pi / 2, 0.0), vertices=6)
    near = SKY_NEAR_Y
    common.box("blue_floor", (70.0, 22.0 - near, 0.04),
               (6.0, (near + 22.0) / 2.0 + 2.0, 0.02), mats["sky"])
    yy = near
    while yy < 22.0:
        common.box("cyan_floor_h%04d" % int(yy * 10), (70.0, 0.024, 0.024),
                   (6.0, yy, 0.05), mats["cyan"])
        yy += 1.2
    xx = -20.0
    while xx < 34.0:
        common.box("cyan_floor_v%04d" % int((xx + 30) * 10), (0.024, 22.0 - near, 0.024),
                   (xx, (near + 22.0) / 2.0 + 2.0, 0.05), mats["cyan"])
        xx += 1.2

    # --- rifle on the landing --------------------------------------------
    B("dark_rifle", (0.09, 0.9, 0.1), (2.4, 2.45, 1.34), mats["dark"], bevel=0.01)
    B("dark_rifle_stock", (0.1, 0.28, 0.12), (2.4, 2.95, 1.32), mats["dark"], bevel=0.01)

    # --- camera -----------------------------------------------------------
    # The solved camera is the mid sample (t = 2.15 s).  The actor is placed
    # once against it; the start/end samples move the camera, not the actor.
    cam_obj = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    bpy.context.scene.collection.objects.link(cam_obj)
    cam_obj.matrix_world = Matrix.Translation(loc) @ basis.to_4x4()
    cam_obj.data.sensor_width = 36.0
    cam_obj.data.lens = f * 36.0 / max(WIDTH, HEIGHT)
    cam_obj.data.sensor_fit = "AUTO"
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 300.0
    bpy.context.scene.camera = cam_obj

    soldier_px, soldier_centre = place_soldier(glb, f, right, up, fwd, loc, P, scale)
    bpy.context.view_layer.update()
    sw = bpy.data.objects["soldier"].location.copy()
    if os.environ.get("T58_DEBUG"):
        print("DEBUG soldier_local",
              [round(v, 3) for v in ((sw - Vector(g)) / scale + Vector(g0))])
    # Dark alcove immediately image-left of the actor, behind him, with shelves.
    # t58 layout correction: raised to screen y 0.28-0.60 (it sat ~0.31 frame
    # heights too low) and narrowed to screen x 0.05-0.25.
    az0 = float(os.environ.get("T58_ALC_Z0", "3.40"))
    az1 = float(os.environ.get("T58_ALC_Z1", "3.90"))
    acz = (az0 + az1) / 2.0
    ah = az1 - az0
    acx = float(os.environ.get("T58_ALC_DX", "-0.35"))
    common.box("dark_alcove", (1.17, 0.5, ah), (sw.x + acx, sw.y + 0.60, acz),
               mats["dark"])
    common.box("dark_side", (0.35, 1.4, ah * 0.95),
               (sw.x + acx - 0.50, sw.y + 0.25, acz - 0.05), mats["dark"])
    for j, dz in enumerate((0.30, 0.60, 0.90)):
        common.box("grey_shelf_%d" % j, (0.85, 0.22, 0.06),
                   (sw.x + acx, sw.y + 0.42, az0 + dz * ah), mats["grey"])

    anchor = {
        "tread_edges_plus_X": [round(WIDTH / 2.0 + f * right.x / fwd.x, 2),
                               round(HEIGHT / 2.0 - f * up.x / fwd.x, 2)],
        "run_plus_Y": [round(WIDTH / 2.0 + f * right.y / fwd.y, 2),
                       round(HEIGHT / 2.0 - f * up.y / fwd.y, 2)],
        "fitted": {k: [round(v, 2) for v in cam["vanishing_points"][k]]
                   for k in ("shallow", "steep")},
    }
    report = {
        "t": 2.15, "size": [WIDTH, HEIGHT],
        "camera": {"source": "out/camera_2p15.json",
                   "location": [round(v, 3) for v in loc],
                   "pullback_m": PULLBACK, "set_scale": round(scale, 4),
                   "focal_px": round(f, 3), "lens_mm": round(cam_obj.data.lens, 4),
                   "pitch_deg": round(cam["pitch_deg"], 3),
                   "yaw_deg": round(cam["yaw_deg"], 3),
                   "roll_deg": round(cam["roll_deg"], 3),
                   "fit_px": {k: round(v, 3) for k, v in cam["fit_px"].items()}},
        "yaw_anchor": anchor,
        "soldier": {"bbox_px": [round(v, 1) for v in soldier_px],
                    "centre": [round(v, 4) for v in soldier_centre],
                    "scale": round(float(bpy.data.objects["soldier"].scale.x), 4),
                    "smooth": True, "subdiv": 1, "bevel_weights": True},
    }
    print("CONFIG " + json.dumps(report, indent=1))

    if "--probe" in sys.argv:
        if os.environ.get("T58_DEBUG"):
            deps = bpy.context.evaluated_depsgraph_get()
            for nu, nv in ((0.1, 0.2), (0.1, 0.3), (0.15, 0.45), (0.1, 0.6),
                           (0.1, 0.8), (0.3, 0.3), (0.6, 0.3), (0.1, 0.55)):
                u, v = nu * WIDTH, nv * HEIGHT
                d = (right * ((u - WIDTH / 2.0) / f)
                     + up * (-(v - HEIGHT / 2.0) / f) + fwd).normalized()
                hit, p, _n, _i, obj, _m = bpy.context.scene.ray_cast(deps, loc, d)
                print("DEBUG ray", nu, nv, obj.name if hit else None,
                      [round(c, 2) for c in p] if hit else None)
        print("PROBE " + json.dumps(probe(f, right, up, fwd, loc), indent=1))
        return 0

    if "--estimate" in sys.argv:
        print("ESTIMATE " + json.dumps(estimate(f, right, up, fwd, loc), indent=1))
        return 0

    samples: list[tuple[str, float]] = []
    if samples_arg:
        for item in samples_arg.split(","):
            tag, _, t = item.partition("=")
            samples.append((tag.strip(), float(t)))
    else:
        samples.append(("", t_single))

    for tag, t in samples:
        c_basis, c_loc = move_camera(t, basis, loc, Vector(g))
        cam_obj.matrix_world = Matrix.Translation(c_loc) @ c_basis.to_4x4()
        bpy.context.view_layer.update()
        rep = dict(report)
        rep["t"] = round(t, 3)
        rep["tag"] = tag or None
        rep["camera"] = dict(report["camera"])
        rep["camera"]["location"] = [round(v, 3) for v in c_loc]
        rep["camera"]["move"] = {
            "orbit_deg_s": ORBIT_DEG_S, "dolly_frac_s": DOLLY_S,
            "lift_m_s": LIFT_M_S,
            "orbit_deg": round(ORBIT_DEG_S * (t - T_MID), 3),
            "dolly": round(DOLLY_S * (t - T_MID), 4),
            "lift_m": round(LIFT_M_S * (t - T_MID), 3)}
        rep["soldier"] = dict(report["soldier"])
        rep["soldier"]["glb_sha256"] = glb_sha
        if tag and outdir:
            path = os.path.join(outdir, tag + ".png")
        elif tag:
            path = os.path.splitext(still)[0] + "_" + tag + ".png"
        else:
            path = still
        common.render(path, WIDTH, HEIGHT, samples=64)
        with open(os.path.splitext(path)[0] + ".json", "w", encoding="utf-8") as fh:
            json.dump(rep, fh, indent=1)
            fh.write("\n")
        print("STEP ok short2p15 still", path, "t=%.3f" % t, "glb=" + glb_sha)
    return 0


def _class_of(name: str) -> str:
    for cls in ("tan", "white", "grey", "dark", "cyan", "blue", "red"):
        if name.startswith(cls):
            return "blue" if cls == "cyan" else cls
    if name.startswith("soldier"):
        return "cobalt"
    return "other"


def probe(f, right, up, fwd, loc) -> dict:
    """Ray-cast a coarse grid and report which object wins each cell.

    Diagnostic only (no render): shows which build primitive owns a screen
    region so spurious edge energy can be traced to a specific block.
    """
    deps = bpy.context.evaluated_depsgraph_get()
    rows, cols = 32, 20
    out_w, out_h = 240, 400
    names: dict[str, int] = {}
    grid = []
    for j in range(rows):
        line = []
        for i in range(cols):
            tally: dict[str, int] = {}
            for jj in range(3):
                for ii in range(3):
                    x = i + (ii + 0.5) / 3.0
                    y = j + (jj + 0.5) / 3.0
                    u = x / cols * WIDTH
                    v = y / rows * HEIGHT
                    d = (right * ((u - WIDTH / 2.0) / f)
                         + up * (-(v - HEIGHT / 2.0) / f) + fwd).normalized()
                    hit, _p, _n, _idx, obj, _m = bpy.context.scene.ray_cast(
                        deps, loc, d)
                    nm = obj.name if hit and obj is not None else "void"
                    tally[nm] = tally.get(nm, 0) + 1
            best = max(tally, key=tally.get)
            names[best] = names.get(best, 0) + 1
            line.append(best)
        grid.append(line)
    return {"grid": grid, "counts": dict(sorted(names.items()))}
    """Ray-cast the scene (no render) and print class coverage + centroid."""
    deps = bpy.context.evaluated_depsgraph_get()
    w, h = 180, 320
    counts: dict[str, int] = {}
    cxs: dict[str, float] = {}
    cys: dict[str, float] = {}
    for j in range(h):
        for i in range(w):
            u = (i + 0.5) / w * WIDTH
            v = (j + 0.5) / h * HEIGHT
            d = (right * ((u - WIDTH / 2.0) / f)
                 + up * (-(v - HEIGHT / 2.0) / f) + fwd).normalized()
            hit, _loc, _n, _idx, obj, _mat = bpy.context.scene.ray_cast(deps, loc, d)
            cls = _class_of(obj.name) if hit and obj is not None else "blue"
            counts[cls] = counts.get(cls, 0) + 1
            cxs[cls] = cxs.get(cls, 0.0) + (i + 0.5) / w
            cys[cls] = cys.get(cls, 0.0) + (j + 0.5) / h
    total = float(w * h)
    # debug: what is hit at the actor's reference centre
    u, v = SOLDIER_CX * WIDTH, SOLDIER_CY * HEIGHT
    d = (right * ((u - WIDTH / 2.0) / f) + up * (-(v - HEIGHT / 2.0) / f) + fwd).normalized()
    hit, hloc, _n, _i, obj, _m = bpy.context.scene.ray_cast(deps, loc, d)
    print("DEBUG centre hit", hit, obj.name if obj else None,
          [round(x, 2) for x in hloc] if hit else None)
    print("DEBUG objects", [o.name for o in bpy.data.objects if o.type == "MESH"][:40])
    out = {}
    for cls, n in counts.items():
        out[cls] = {"cover": round(n / total, 5),
                    "centre": [round(cxs[cls] / n, 4), round(cys[cls] / n, 4)]}
    return out


def place_soldier(glb, f, right, up, fwd, loc, P, scale):
    import soldier

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    roots = [o for o in bpy.data.objects if o not in before and o.parent is None]
    root = next(o for o in roots if o.type == "MESH")
    me = root.data
    for p in me.polygons:
        p.use_smooth = True
    if "bevel_weight_edge" not in me.attributes:
        me.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")
    attr = me.attributes["bevel_weight_edge"]
    for i in range(len(me.edges)):
        attr.data[i].value = 1.0
    bev = root.modifiers.new("bevel", "BEVEL")
    bev.width = 0.012
    bev.segments = 2
    bev.limit_method = "WEIGHT"
    sub = root.modifiers.new("subdiv", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 1

    # Actor cobalt tone: the delivered GLB's armour reads darker than the
    # reference cobalt, so the imported blue materials get a small self-lit
    # cobalt lift.  Mesh untouched.
    lift = float(os.environ.get("T55_COBALT", "0.35"))
    for m in {s.material for o in roots for s in o.material_slots if s.material}:
        bsdf = next((n for n in m.node_tree.nodes
                     if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            continue
        r, g, b = (float(v) for v in bsdf.inputs["Base Color"].default_value[:3])
        if b > 0.06 and b > r * 1.5:
            bsdf.inputs["Emission Color"].default_value = (0.02, 0.10, 0.72, 1.0)
            bsdf.inputs["Emission Strength"].default_value = lift

    hx, hy = fwd.x, fwd.y
    n = math.hypot(hx, hy)
    yaw = math.atan2(hx / n, -hy / n)
    tilt = math.radians(58.0)
    for r in roots:
        r.rotation_mode = "XYZ"
        r.rotation_euler = (tilt, 0.0, yaw)
        r.scale = (1.0, 1.0, 1.0)

    def bbox_px(model_loc, s):
        deps = bpy.context.evaluated_depsgraph_get()
        lo = [1e9, 1e9]
        hi = [-1e9, -1e9]
        for r in roots:
            r.location = model_loc
            r.scale = (s, s, s)
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        for r in roots:
            ev = r.evaluated_get(deps)
            for c in ev.bound_box:
                p = project(ev.matrix_world @ Vector(c), f, right, up, fwd, loc)
                if p is None:
                    continue
                lo[0] = min(lo[0], p[0])
                lo[1] = min(lo[1], p[1])
                hi[0] = max(hi[0], p[0])
                hi[1] = max(hi[1], p[1])
        return lo, hi

    model_loc = Vector(P((3.0, 1.9, 0.9)))
    s = scale
    for _ in range(14):
        lo, hi = bbox_px(model_loc, s)
        height_px = max(1.0, hi[1] - lo[1])
        cx, cy = (lo[0] + hi[0]) / 2.0, (lo[1] + hi[1]) / 2.0
        z = fwd.dot(model_loc - loc)
        du = SOLDIER_CX * WIDTH - cx
        dv = SOLDIER_CY * HEIGHT - cy
        model_loc = model_loc + right * (du * z / f) + up * (-dv * z / f)
        s *= (SOLDIER_PX_H / height_px) ** 0.9
    lo, hi = bbox_px(model_loc, s)
    # Pull the actor in front of any tread that occludes his screen box, along
    # the view axis so the solved framing is unchanged.
    deps = bpy.context.evaluated_depsgraph_get()
    u, v = (lo[0] + hi[0]) / 2.0, (lo[1] + hi[1]) / 2.0
    d = (right * ((u - WIDTH / 2.0) / f) + up * (-(v - HEIGHT / 2.0) / f) + fwd).normalized()
    for _ in range(24):
        hit, _hl, _n, _i, obj, _m = bpy.context.scene.ray_cast(deps, loc, d)
        if hit and obj is not None and obj.name.startswith("soldier"):
            break
        model_loc = model_loc - fwd * 0.12
        for r in roots:
            r.location = model_loc
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
    lo, hi = bbox_px(model_loc, s)
    return [lo[0], lo[1], hi[0], hi[1]], ((lo[0] + hi[0]) / 2.0 / WIDTH,
                                          (lo[1] + hi[1]) / 2.0 / HEIGHT)


if __name__ == "__main__":
    sys.exit(main())
