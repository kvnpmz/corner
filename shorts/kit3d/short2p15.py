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

# t70: shot 1 is described as "camera slowly pulls back/orbits"; the solved
# camera is the 2.15 s sample.  The reference shot's energy centroid drifts
# left and down into the stair band by mid-shot and settles higher/farther by
# the end, so the camera pose is expressed as three keyed offsets (yaw, pitch,
# radius and lift) interpolated through the start/mid/end samples.  All
# offsets default to 0, which reproduces the solved still exactly at mid.
T_MID = 2.15
T_START = 0.215
T_END = 4.085

# Actor: the soldier creeps down the stair run (local set coords: -Y and down
# Z).  Keys are the actor's foot position at the three sample times; the mid
# key IS the solved placement, so only the delta moves him.
ACTOR_START = (3.0, 2.42, 0.95)
ACTOR_MID = (3.0, 1.90, 0.90)
ACTOR_END = (3.0, 1.12, 0.60)
ACTOR_MOVE = float(os.environ.get("T70_ACTOR_M", "1.0"))


def _smoothstep(u: float) -> float:
    u = max(0.0, min(1.0, float(u)))
    return u * u * (3.0 - 2.0 * u)


def _keyed(t: float, start, mid, end, t0: float = T_START,
           t1: float = T_END):
    """Smooth three-key track through ``mid`` at T_MID (start/end at t0/t1)."""
    t = float(t)
    if t <= T_MID:
        u = _smoothstep((t - t0) / max(1e-6, T_MID - t0))
        w0 = 1.0 - u
        w1 = 0.0
    else:
        v = _smoothstep((t - T_MID) / max(1e-6, t1 - T_MID))
        w0 = 0.0
        w1 = v
    return tuple(float(mid[i]) + w0 * (float(start[i]) - float(mid[i]))
                 + w1 * (float(end[i]) - float(mid[i]))
                 for i in range(len(mid)))


def actor_offset(t: float):
    """Local offset from the solved mid placement, in metres (set coords)."""
    p = _keyed(t, ACTOR_START, ACTOR_MID, ACTOR_END)
    return tuple(ACTOR_MOVE * (p[i] - ACTOR_MID[i]) for i in range(3))


def cam_offsets(t: float) -> dict:
    """Keyed camera offsets: yaw deg, pitch deg, radius frac, lift m."""
    yaw = _keyed(t, (float(os.environ.get("T70_YAW_START", "7.0")),),
                 (0.0,), (float(os.environ.get("T70_YAW_END", "12.0")),))[0]
    pitch = _keyed(t, (float(os.environ.get("T70_PITCH_START", "0")),),
                   (0.0,), (float(os.environ.get("T70_PITCH_END", "-6.0")),))[0]
    rad = _keyed(t, (float(os.environ.get("T70_RAD_START", "0")),),
                 (0.0,), (float(os.environ.get("T70_RAD_END", "0")),))[0]
    lift = _keyed(t, (float(os.environ.get("T70_LIFT_START", "0")),),
                  (0.0,), (float(os.environ.get("T70_LIFT_END", "0")),))[0]
    return {"yaw_deg": yaw, "pitch_deg": pitch, "radius_frac": rad,
            "lift_m": lift}


def move_camera(t: float, basis: Matrix, loc: Vector, anchor: Vector):
    """Camera at time ``t`` (s) for the shot's keyed pull-back/orbit.

    Rotation about the vertical axis through ``anchor`` plus a pitch about the
    solved camera's right axis, a radial scale about the anchor and a lift.
    The mid sample has zero offsets, so the vanishing-point solve (yaw/pitch/
    roll) holds exactly there.  No reference geometry, no reference pixels.
    """
    off = cam_offsets(t)
    if not any(abs(v) > 1e-9 for v in off.values()):
        return basis.copy(), loc.copy()
    th = math.radians(off["yaw_deg"])
    ph = math.radians(off["pitch_deg"])
    right = Vector((basis[0][0], basis[1][0], basis[2][0]))
    rot = Matrix.Rotation(th, 3, "Z") @ Matrix.Rotation(ph, 3, right)
    ax = Vector((anchor.x, anchor.y, 0.0))
    h = Vector((loc.x - ax.x, loc.y - ax.y, loc.z)) * (1.0 + off["radius_frac"])
    new_loc = ax + h + Vector((0.0, 0.0, off["lift_m"]))
    return rot @ basis, new_loc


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


def _rng(seed: int = 70):
    """Deterministic 0..1 stream (LCG) so procedural wear is reproducible."""
    state = [int(seed) & 0x7FFFFFFF]

    def nxt() -> float:
        state[0] = (1103515245 * state[0] + 12345) % (1 << 31)
        return state[0] / float(1 << 31)

    return nxt


def _weathered(name: str, colour: str, rough: float = 0.7,
               grain: float = 0.30, tex_scale: float = 16.0,
               bump: float = 0.22):
    """Procedural concrete/grime material: no image texture is read.

    Noise -> colour ramp around the base colour plus a bump, so flat block
    faces carry the fine surface variation the reference's photographic set
    has (grime, aggregate, worn paint).
    """
    mat = common.material(name, colour, rough)
    nt = mat.node_tree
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
    return mat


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
    grain = float(os.environ.get("T70_GRAIN", "0.15"))
    if grain > 0.0:
        mats = {name: _weathered(name, colour, 0.7,
                                 grain=grain,
                                 tex_scale=float(os.environ.get(
                                     "T70_GRAIN_SCALE", "16.0")),
                                 bump=float(os.environ.get(
                                     "T70_GRAIN_BUMP", "0.22")))
                for name, colour in (("tan", TAN), ("white", WHITE),
                                     ("grey", GREY), ("dark", DARK))}
        mats["red"] = common.material("red", "#C0392B", 0.7)
        # Ground planes stay matte: the reference's floor carries almost no
        # edge energy, so grain there would only add unmatched gradients.
        mats["tan_flat"] = common.material("tan_flat", TAN, 0.7)
        mats["grey_flat"] = common.material("grey_flat", GREY, 0.7)
    else:
        mats = {name: common.material(name, colour, 0.7)
                for name, colour in (("tan", TAN), ("white", WHITE),
                                     ("grey", GREY), ("dark", DARK),
                                     ("red", "#C0392B"))}
        mats["tan_flat"] = mats["tan"]
        mats["grey_flat"] = mats["grey"]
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
      mats["tan_flat"])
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

    # --- procedural tread/riser wear ------------------------------------
    # The reference's stair band (screen y 0.62-0.75) carries a third of its
    # edge energy: tread joints, grime and chip shadows.  Generated geometry
    # only — grooves and deterministic chip scatter, no image texture and no
    # reference pixel is read.
    wear = float(os.environ.get("T70_WEAR", "1.0"))
    if wear > 0.0:
        rnd = _rng(70)
        def chip(name, size, centre, mat):
            B(name, tuple(v * wear for v in size), centre, mat)

        def wear_tread(tag, y0, z_top, depth):
            ny = max(1, int(round(depth / 0.075)))
            for k in range(ny):
                gy = y0 - depth / 2.0 + (k + 0.5) * depth / ny
                chip("%s_joint_%d" % (tag, k), (2.10, 0.009, 0.006),
                     (2.9, gy, z_top + 0.003), mats["dark"])
            for k in range(7):
                cx = 1.85 + 2.1 * rnd()
                cy = y0 - depth / 2.0 + depth * (0.12 + 0.76 * rnd())
                chip("%s_chip_%d" % (tag, k),
                     (0.04 + 0.11 * rnd(), 0.012 + 0.02 * rnd(), 0.004),
                     (cx, cy, z_top + 0.004),
                     mats["grey"] if rnd() < 0.6 else mats["dark"])
            for k in range(3):
                sx = 1.9 + 2.0 * rnd()
                chip("%s_risk_%d" % (tag, k),
                     (0.007 + 0.006 * rnd(), 0.006, max(0.05, z_top * 0.8)),
                     (sx, y0 - depth / 2.0 - 0.004, z_top * 0.5), mats["grey"])

        wear_tread("landing_wear", 2.05, 0.95, 0.78)
        for i in range(8):
            z = 0.18 + i * 0.09
            y = 0.15 + i * 0.23
            wear_tread("step_wear_%d" % i, y, z, 0.24)


    # --- near floor: tan left, grey right --------------------------------
    B("grey_floor", (2.1, 2.0, 0.22), (2.4, -0.40, 0.11), mats["grey_flat"])
    B("tan_apron", (6.0, 3.0, 0.2), (-0.6, -0.6, 0.1), mats["tan_flat"])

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

    soldier_px, soldier_centre, actor_roots = place_soldier(
        glb, f, right, up, fwd, loc, P, scale)
    bpy.context.view_layer.update()
    sw = bpy.data.objects["soldier"].location.copy()
    actor_mid = sw.copy()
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
        # Real actor motion: creep down the stair run between the samples.
        act = actor_offset(t)
        for r in actor_roots:
            r.location = actor_mid + Vector(act) * scale
        bpy.context.view_layer.update()
        if any(abs(v) > 1e-9 for v in act):
            pull_in(actor_roots, f, right, up, fwd, c_loc)
        bpy.context.view_layer.update()
        sbox, scentre = soldier_box(actor_roots, f, right, up, fwd, c_loc)
        rep = dict(report)
        rep["t"] = round(t, 3)
        rep["tag"] = tag or None
        rep["camera"] = dict(report["camera"])
        rep["camera"]["location"] = [round(v, 3) for v in c_loc]
        rep["camera"]["move"] = {k: round(float(v), 4)
                                 for k, v in cam_offsets(t).items()}
        rep["soldier"] = dict(report["soldier"])
        rep["soldier"]["glb_sha256"] = glb_sha
        rep["soldier"]["bbox_px"] = [round(v, 1) for v in sbox]
        rep["soldier"]["centre"] = [round(v, 4) for v in scentre]
        rep["soldier"]["offset_m"] = [round(float(v), 4) for v in act]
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
    return ([lo[0], lo[1], hi[0], hi[1]],
            ((lo[0] + hi[0]) / 2.0 / WIDTH, (lo[1] + hi[1]) / 2.0 / HEIGHT),
            roots)


def soldier_box(roots, f, right, up, fwd, loc):
    """Screen bbox + centre of the placed actor for the given camera."""
    deps = bpy.context.evaluated_depsgraph_get()
    lo = [1e9, 1e9]
    hi = [-1e9, -1e9]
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
    return ([lo[0], lo[1], hi[0], hi[1]],
            ((lo[0] + hi[0]) / 2.0 / WIDTH, (lo[1] + hi[1]) / 2.0 / HEIGHT))


def pull_in(roots, f, right, up, fwd, loc):
    """Move the actor toward the camera until nothing else hides his centre."""
    deps = bpy.context.evaluated_depsgraph_get()
    for _ in range(24):
        lo = soldier_box(roots, f, right, up, fwd, loc)[0]
        u, v = (lo[0] + lo[2]) / 2.0, (lo[1] + lo[3]) / 2.0
        d = (right * ((u - WIDTH / 2.0) / f)
             + up * (-(v - HEIGHT / 2.0) / f) + fwd).normalized()
        hit, _hl, _n, _i, obj, _m = bpy.context.scene.ray_cast(deps, loc, d)
        if hit and obj is not None and obj.name.startswith("soldier"):
            break
        for r in roots:
            r.location = r.location - fwd * 0.12
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()


if __name__ == "__main__":
    sys.exit(main())
