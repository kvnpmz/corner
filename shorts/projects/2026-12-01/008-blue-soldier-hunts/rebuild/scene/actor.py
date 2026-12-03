"""Deterministic actor rig for the bunker rebuild.

The visual source is the production GLB at ``shorts/kit3d/out/soldier.glb``
(sha256 715e2600...e810a, built by ``shorts/kit3d/soldier.py``).  That asset is
a single joined mesh baked in the aim pose, so it cannot by itself crouch,
lean, run or leap.  This module is the small new pivot-hierarchy rig:

  root -> torso -> {head, arm_l, arm_r}
        -> {leg_l, leg_r}

Each pose stores an Euler rotation (degrees) per pivot, a vertical fold about
the pelvis and an optional whole-body root pitch.  The same numbers drive
  * ``pose_points`` -- a pure-Python vertex hull used by silhouette.py, and
  * ``build_actor_bpy`` -- a bpy helper that imports the real GLB, recolours
    its armour for the red variant (roughness stays 0.26) and applies the
    identical rigid-segment transform to the mesh vertices.

Nothing writes to the GLB or to the generator.  Reference pixels are never
read here.
"""
from __future__ import annotations

import hashlib
import json
import math
import struct
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
GLB_PATH = Path("/workspace/shorts/kit3d/out/soldier.glb")
GLB_SHA256 = "715e2600b2f75e2dbdcd27c638f99afe890567ad31632b5781b3aa9b1b3e810a"

BLUE = "#2457D8"
RED = "#C0392B"
ARMOUR_ROUGHNESS = 0.26
ACTOR_HEIGHT_M = 1.418  # layout.json actor.scale

# Pivot locations in the GLB's own metre units, expressed in Blender axes
# after the GLB's Y-up -> Z-up conversion.  Actor faces -Y (as in soldier.py).
JOINTS = {
    "root": {"pivot": [0.0, 0.0, 0.90], "parent": None},
    "torso": {"pivot": [0.0, 0.0, 0.90], "parent": "root"},
    "head": {"pivot": [0.0, 0.0, 1.50], "parent": "torso"},
    "arm_l": {"pivot": [-0.23, 0.0, 1.40], "parent": "torso"},
    "arm_r": {"pivot": [0.23, 0.0, 1.40], "parent": "torso"},
    "leg_l": {"pivot": [-0.10, 0.0, 0.88], "parent": "root"},
    "leg_r": {"pivot": [0.10, 0.0, 0.88], "parent": "root"},
}

# Euler rotations are XYZ in degrees.  fold_z compresses the body about the
# pelvis (the crouch read); root_pitch tips the whole body for fall/leap.
POSES = {
    "stand_aim":   {"rot": {}, "fold_z": 1.00, "root_pitch": 0.0},
    "aim":         {"rot": {"torso": [8, 0, 0], "head": [-6, 0, 0],
                            "arm_l": [-6, 0, 0]}, "fold_z": 0.98, "root_pitch": 0.0},
    "aim_up":      {"rot": {"torso": [-16, 0, 0], "head": [12, 0, 0],
                            "arm_r": [-28, 0, 0]}, "fold_z": 1.00, "root_pitch": 0.0},
    "aim_crouch":  {"rot": {"torso": [20, 0, 0], "head": [-12, 0, 0],
                            "arm_r": [-10, 0, 0], "leg_l": [45, 0, 0],
                            "leg_r": [38, 0, 0]}, "fold_z": 0.78, "root_pitch": 0.0},
    "crouch_creep": {"rot": {"torso": [34, 0, 0], "head": [-18, 0, 0],
                             "arm_l": [-48, 0, 0], "arm_r": [-46, 0, 0],
                             "leg_l": [68, 0, 0], "leg_r": [62, 0, 0]},
                     "fold_z": 0.62, "root_pitch": 0.0},
    "cover_lean":  {"rot": {"torso": [44, 0, 0], "head": [-28, 0, 0],
                            "arm_r": [-22, 0, 0], "leg_l": [52, 0, 0],
                            "leg_r": [46, 0, 0]}, "fold_z": 0.70, "root_pitch": 0.0},
    "run":         {"rot": {"torso": [18, 0, 0], "head": [-10, 0, 0],
                            "arm_l": [42, 0, 0], "arm_r": [-38, 0, 0],
                            "leg_l": [40, 0, 0], "leg_r": [-36, 0, 0]},
                    "fold_z": 0.96, "root_pitch": 0.0},
    "leap":        {"rot": {"torso": [26, 0, 0], "head": [-14, 0, 0],
                            "arm_l": [-68, 0, 0], "arm_r": [-72, 0, 0],
                            "leg_l": [58, 0, 0], "leg_r": [-34, 0, 0]},
                    "fold_z": 1.00, "root_pitch": 10.0},
    "fall":        {"rot": {"arm_l": [-32, 0, 0], "arm_r": [-26, 0, 0],
                            "leg_l": [18, 0, 0], "leg_r": [-14, 0, 0]},
                    "fold_z": 0.92, "root_pitch": -72.0},
    "thrown_back": {"rot": {"arm_l": [48, 0, 0], "arm_r": [55, 0, 0],
                            "leg_l": [-24, 0, 0], "leg_r": [18, 0, 0]},
                    "fold_z": 0.96, "root_pitch": 68.0},
    "whip":        {"rot": {"torso": [26, 0, 0], "head": [-12, 0, 0],
                            "arm_l": [18, 0, 0], "arm_r": [-20, 0, 0],
                            "leg_l": [22, 0, 0], "leg_r": [-18, 0, 0]},
                    "fold_z": 0.86, "root_pitch": 0.0},
}

VALID_POSES = tuple(sorted(POSES))


def verify_glb(path: Path = GLB_PATH) -> dict:
    if not path.is_file():
        raise FileNotFoundError(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != GLB_SHA256:
        raise ValueError(f"unexpected production GLB sha256 {digest}")
    return {"path": str(path), "sha256": digest, "bytes": path.stat().st_size}


def _rotation_matrix(deg_xyz) -> np.ndarray:
    rx, ry, rz = [math.radians(float(v)) for v in deg_xyz]
    cx, sx, cy, sy, cz, sz = (math.cos(rx), math.sin(rx), math.cos(ry),
                              math.sin(ry), math.cos(rz), math.sin(rz))
    mx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], dtype=float)
    my = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=float)
    mz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], dtype=float)
    return mz @ my @ mx


def _chain(joint: str) -> list[str]:
    out = []
    while joint is not None:
        out.append(joint)
        joint = JOINTS[joint]["parent"]
    return out  # child first, root last


def load_glb_points(path: Path = GLB_PATH, stride: int = 1) -> np.ndarray:
    """Joined soldier vertices in Blender axes, height = layout actor.scale.

    GLB stores Y-up vertices.  Blender's glTF importer maps (x,y,z)_gltf to
    (x,-z,y)_blender; we apply the identical conversion so the projected hull
    and the rendered mesh agree.
    """
    verify_glb(path)
    blob = path.read_bytes()
    magic, version, total = struct.unpack_from("<III", blob, 0)
    if magic != 0x46546C67 or version != 2 or total != len(blob):
        raise ValueError("bad GLB header")
    offset, gltf, bin_blob = 12, None, None
    while offset < len(blob):
        length, kind = struct.unpack_from("<II", blob, offset)
        offset += 8
        chunk = blob[offset:offset + length]
        if kind == 0x4E4F534A:
            gltf = json.loads(chunk)
        elif kind == 0x004E4942:  # 'BIN\0'
            bin_blob = chunk
        offset += length
    if gltf is None or bin_blob is None:
        raise ValueError("GLB missing JSON/BIN chunk")

    dtype_map = {5126: "<f4"}
    pieces = []
    for prim in gltf["meshes"][0]["primitives"]:
        acc = gltf["accessors"][prim["attributes"]["POSITION"]]
        view = gltf["bufferViews"][acc["bufferView"]]
        start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        count, stride_bytes = acc["count"], view.get("byteStride", 12)
        flat = np.frombuffer(bin_blob, dtype=np.uint8, count=count * stride_bytes,
                             offset=start).reshape(count, stride_bytes)
        raw = np.stack([np.frombuffer(flat[:, 4 * c:4 * c + 4].tobytes(),
                                      dtype=dtype_map[acc["componentType"]])
                        for c in range(3)], axis=1)
        pieces.append(raw.astype(float))
    raw_all = np.concatenate(pieces, axis=0)
    points = np.stack([raw_all[:, 0], -raw_all[:, 2], raw_all[:, 1]], axis=1)
    points *= ACTOR_HEIGHT_M / float(np.max(points[:, 2]))
    points[:, 2] -= float(np.min(points[:, 2]))
    return points[::max(1, int(stride))]


def _segment(point: np.ndarray) -> str:
    x, y, z = point
    f = ACTOR_HEIGHT_M / 1.78775
    if z > 1.50 * f:
        return "head"
    if y < -0.25 * f and x > 0.02 * f and z > 0.60 * f:
        return "arm_r"  # rifle is part of the right-hand rigid group
    if abs(x) > 0.17 * f and z > 0.68 * f:
        return "arm_l" if x < 0 else "arm_r"
    if z < 0.90 * f:
        return "leg_l" if x < 0 else "leg_r"
    return "torso"


def pose_points(points: np.ndarray, pose: str) -> np.ndarray:
    """Rigid-segment pivot deformation; identical maths for hull and bpy mesh."""
    if pose not in POSES:
        raise ValueError(f"unknown pose {pose!r}; valid: {VALID_POSES}")
    spec = POSES[pose]
    factor = ACTOR_HEIGHT_M / 1.78775
    root_pivot = np.array(JOINTS["root"]["pivot"]) * factor
    out = np.array(points, dtype=float, copy=True)
    out[:, 2] = root_pivot[2] + (out[:, 2] - root_pivot[2]) * spec["fold_z"]
    mats = {name: _rotation_matrix(rot) for name, rot in spec["rot"].items()}
    if spec["root_pitch"]:
        mats["root"] = _rotation_matrix((spec["root_pitch"], 0, 0))
    for joint in JOINTS:
        chain = _chain(joint)
        mask = np.array([_segment(p) == joint for p in points])
        if not mask.any():
            continue
        moved = out[mask]
        for name in chain:
            if name not in mats:
                continue
            piv = np.array(JOINTS[name]["pivot"]) * factor
            moved = (moved - piv) @ mats[name].T + piv
        out[mask] = moved
    if "root" in mats:
        out = (out - root_pivot) @ mats["root"].T + root_pivot
    out[:, 2] -= float(np.min(out[:, 2]))
    return out


def hull_for_pose(pose: str, stride: int = 1) -> np.ndarray:
    return pose_points(load_glb_points(stride=stride), pose)


def world_points(points: np.ndarray, position, yaw_deg: float = 0.0) -> np.ndarray:
    yaw = math.radians(yaw_deg)
    c, s = math.cos(yaw), math.sin(yaw)
    rot = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], dtype=float)
    return np.asarray(position, dtype=float) + points @ rot.T


def pivot_hierarchy(pose: str) -> dict:
    """Plain-data pivot hierarchy; exported in blocking evidence."""
    factor = ACTOR_HEIGHT_M / 1.78775
    return {name: {"pivot_m": [round(float(v) * factor, 5) for v in j["pivot"]],
                   "parent": j["parent"],
                   "rotation_deg": POSES[pose]["rot"].get(name, [0, 0, 0])}
            for name, j in JOINTS.items()}


def build_actor_bpy(glb_path: Path = GLB_PATH, colour: str = "blue", pose: str = "aim",
                    location=(0.0, 0.0, 0.0), yaw_deg: float = 0.0):
    """bpy helper: import the production GLB, recolour and apply this rig.

    Returns root meshes plus pivot empties.  Caller must run inside Blender;
    this module stays importable without bpy for silhouette/tests.
    """
    import bpy  # local import keeps silhouette.py/test_blocking.py bpy-free

    if colour not in ("blue", "red"):
        raise ValueError("colour must be 'blue' or 'red'")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    roots = [o for o in bpy.data.objects if o not in before and o.parent is None]
    mesh_objs = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]

    wanted = hull_for_pose(pose, stride=1)
    for ob in mesh_objs:
        if len(ob.data.vertices) != len(wanted):
            raise RuntimeError(f"GLB vertex count {len(ob.data.vertices)} != rig hull {len(wanted)}")
        for v, p in zip(ob.data.vertices, wanted):
            v.co = tuple(float(x) for x in p)
        ob.data.update()
        if colour == "red":
            rgb = tuple(int(RED[i:i + 2], 16) / 255.0 for i in (1, 3, 5))
            lin = tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
                        for v in rgb)
            for slot in ob.material_slots:
                mat = slot.material
                if mat is None or not mat.use_nodes:
                    continue
                bsdf = next((n for n in mat.node_tree.nodes
                             if n.type == "BSDF_PRINCIPLED"), None)
                if bsdf is None:
                    continue
                base = bsdf.inputs["Base Color"].default_value
                if base[2] > 1.4 * base[0] and base[2] > 0.15:
                    bsdf.inputs["Base Color"].default_value = (*lin, 1.0)
                    if mat.name == "armour_blue":
                        bsdf.inputs["Roughness"].default_value = ARMOUR_ROUGHNESS

    factor = ACTOR_HEIGHT_M / 1.78775
    empties = {}
    for name, joint in JOINTS.items():
        ob = bpy.data.objects.new(f"pivot_{name}_{colour}", None)
        bpy.context.collection.objects.link(ob)
        ob.location = [float(v) * factor for v in joint["pivot"]]
        ob.rotation_mode = "XYZ"
        ob.rotation_euler = tuple(math.radians(float(v))
                                  for v in POSES[pose]["rot"].get(name, [0, 0, 0]))
        empties[name] = ob
    for name, joint in JOINTS.items():
        if joint["parent"]:
            empties[name].parent = empties[joint["parent"]]
    for ob in roots:
        ob.location = location
        ob.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    for ob in empties.values():
        ob.location = np.array(ob.location) + np.array(location)
    return {"roots": roots, "meshes": mesh_objs, "pivots": empties, "pose": pose,
            "colour": colour, "glb_sha256": GLB_SHA256}


if __name__ == "__main__":
    meta = verify_glb()
    pts = load_glb_points(stride=17)
    print(json.dumps({"glb": meta, "verts": len(pts), "poses": VALID_POSES,
                      "hull_height_m": round(float(np.ptp(pts[:, 2])), 4)}, indent=1))
