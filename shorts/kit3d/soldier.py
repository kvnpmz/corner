"""Production blue toy soldier: MakeHuman base OBJ -> armoured Blender model -> GLB.

The MakeHuman community base mesh (CC0) supplies the body/head. Armour,
helmet, backpack and rifle are modelled here as hard-surface primitives so the
result reads as the reference's glossy cobalt toy soldier, not a naked base
mesh. Armour roughness is 0.26; the suit is the project's blue #2457D8.

Run standalone:
  blender -b --factory-startup --python shorts/kit3d/soldier.py -- \
      --obj /path/base.obj --glb shorts/kit3d/out/soldier.glb
"""
from __future__ import annotations

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import common  # noqa: E402

BASE_OBJ = "/workspace/tools/thirdparty/makehuman/makehuman/data/3dobjs/base.obj"
ARMOUR_ROUGHNESS = 0.26
BLUE = "#2457D8"
SUIT = "#1B3FA8"
DARK = "#20242C"

# The base mannequin's arms hang outside the torso: everything past ARM_X is a
# limb, and only an arm/hand reaches past ARM_TIP_X at thigh height. The old
# build folded upper-arm vertices past ARM_X down to the torso at CLAMP_Z;
# they are deleted here instead.
ARM_X = 0.17
ARM_TIP_X = 0.30
CLAMP_Z = 1.05
CLAMP_X = 0.16


def _delete_base_arms(obj):
    """Delete the mannequin's arm/hand geometry outright.

    The armour supplies the limbs. The base arms otherwise stick out past the
    thighs (|x| up to 0.52 at z 0.3-0.77) as exposed skin. We delete every
    connected piece that lives beyond the torso half-width and reaches past
    ARM_TIP_X (the arm and hand shells), plus the upper-arm/shoulder vertices
    above CLAMP_Z, which the previous build folded flat inside the torso. The
    torso side strip beyond ARM_X below CLAMP_Z never reaches ARM_TIP_X and is
    kept untouched.
    """
    verts = obj.data.vertices
    adj = [[] for _ in range(len(verts))]
    for edge in obj.data.edges:
        a, b = edge.vertices
        adj[a].append(b)
        adj[b].append(a)

    outside = {i for i, v in enumerate(verts) if abs(v.co.x) > ARM_X}
    seen: set[int] = set()
    doomed: set[int] = {i for i, v in enumerate(verts)
                        if abs(v.co.x) > CLAMP_X and v.co.z > CLAMP_Z}
    for start in sorted(outside):
        if start in seen:
            continue
        comp = [start]
        seen.add(start)
        stack = [start]
        while stack:
            i = stack.pop()
            for j in adj[i]:
                if j in outside and j not in seen:
                    seen.add(j)
                    stack.append(j)
                    comp.append(j)
        if any(abs(verts[i].co.x) > ARM_TIP_X for i in comp):
            doomed.update(comp)
    if not doomed:
        raise RuntimeError("base mesh: no arm/hand geometry found")

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in sorted(doomed)], context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def _import_base(path: str, scale: float = 0.1055):
    bpy.ops.wm.obj_import(filepath=path)
    obj = bpy.context.object
    obj.name = "soldier_body"
    # MakeHuman OBJ: X lateral, Y up, Z forward. Blender wants Z up.
    obj.rotation_euler = (math.radians(-90.0), 0.0, 0.0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    obj.scale = (scale, scale, scale)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    # Rest the feet on Z=0 and keep the body centred on X/Y.
    low = min((obj.matrix_world @ v.co).z for v in obj.data.vertices)
    obj.location = (0.0, 0.0, -low)
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)

    # The base is a mannequin with its arms hanging outside the armour; the
    # armour supplies the limbs, so drop the base arms/hands instead of
    # folding or hiding them.
    _delete_base_arms(obj)
    return obj


def _armour_material(name: str):
    return common.material(name, BLUE, ARMOUR_ROUGHNESS, metallic=0.15)


def _build_soldier(mats, pose: str = "aim"):
    blue, suit, dark = mats
    parts = []

    def add(obj):
        parts.append(obj)
        return obj

    if pose == "crouch":
        # Folded low over the knees, arms tucked to the chest: no splayed
        # silhouette, the back and helmet carry the read from a high camera.
        add(common.box("abdomen", (0.30, 0.22, 0.20), (0.0, 0.02, 0.62), suit, bevel=0.04))
        add(common.box("belt", (0.32, 0.22, 0.06), (0.0, 0.03, 0.55), dark, bevel=0.02))
        add(common.box("chest", (0.40, 0.26, 0.36), (0.0, -0.12, 0.86), blue,
                       rotation=(0.95, 0.0, 0.0), bevel=0.05))
        add(common.box("backpack", (0.26, 0.18, 0.30), (0.0, 0.10, 0.90), dark,
                       rotation=(0.95, 0.0, 0.0), bevel=0.04))
        add(common.sphere("head", 0.105, (0.0, -0.36, 1.02), suit))
        add(common.sphere("helmet", 0.135, (0.0, -0.36, 1.05), blue))
        add(common.cylinder("helmet_brim", 0.15, 0.025, (0.0, -0.38, 1.00), blue,
                            rotation=(0.10, 0.0, 0.0), vertices=24))
        for side, sx in (("l", -0.10), ("r", 0.10)):
            add(common.box("thigh_" + side, (0.145, 0.42, 0.16), (sx, -0.16, 0.56),
                           suit, bevel=0.04))
            add(common.box("knee_" + side, (0.12, 0.13, 0.11), (sx, -0.36, 0.48),
                           blue, bevel=0.03))
            add(common.box("shin_" + side, (0.13, 0.14, 0.30), (sx, -0.38, 0.28),
                           suit, bevel=0.04))
            add(common.box("boot_" + side, (0.15, 0.24, 0.14), (sx, -0.40, 0.08),
                           blue, bevel=0.03))
            add(common.box("upperarm_" + side, (0.11, 0.13, 0.26), (sx * 2.3, -0.10, 0.80),
                           suit, rotation=(0.85, 0.0, 0.0), bevel=0.03))
            add(common.box("forearm_" + side, (0.10, 0.22, 0.10), (sx * 1.7, -0.26, 0.74),
                           suit, rotation=(0.30, 0.0, 0.0), bevel=0.03))
        add(common.box("rifle_body", (0.07, 0.50, 0.09), (0.10, -0.26, 0.86), dark, bevel=0.012))
        add(common.cylinder("rifle_barrel", 0.028, 0.38, (0.10, -0.66, 0.87), dark,
                            rotation=(math.pi / 2, 0.0, 0.0), vertices=12))
        return parts


    # Torso.
    add(common.box("chest", (0.40, 0.24, 0.34), (0.0, 0.0, 1.26), blue, bevel=0.05))
    add(common.box("abdomen", (0.30, 0.20, 0.18), (0.0, 0.0, 1.03), suit, bevel=0.04))
    add(common.box("belt", (0.32, 0.22, 0.06), (0.0, 0.0, 0.95), dark, bevel=0.02))
    add(common.box("backpack", (0.26, 0.16, 0.30), (0.0, 0.17, 1.30), dark, bevel=0.04))

    # Shoulders + head.
    add(common.sphere("shoulder_l", 0.12, (-0.23, 0.0, 1.42), blue))
    add(common.sphere("shoulder_r", 0.12, (0.23, 0.0, 1.42), blue))
    add(common.cylinder("neck", 0.055, 0.10, (0.0, 0.0, 1.49), dark))

    head = add(common.sphere("head", 0.105, (0.0, 0.0, 1.60), suit))
    head.scale = (1.0, 0.95, 1.05)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    # Helmet: a hemisphere shell + brim, milestone of the toy-soldier read.
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.135, location=(0.0, 0.0, 1.63),
                                         segments=24, ring_count=16)
    helm = bpy.context.object
    helm.name = "helmet"
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.bisect(plane_co=(0.0, 0.0, 1.60), plane_no=(0.0, 0.0, 1.0),
                        clear_inner=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    helm.data.materials.append(blue)
    add(helm)
    add(common.cylinder("helmet_brim", 0.15, 0.025, (0.0, -0.02, 1.60), blue,
                        rotation=(0.08, 0.0, 0.0), vertices=24))
    add(common.box("visor", (0.15, 0.03, 0.035), (0.0, -0.115, 1.585), dark, bevel=0.01))

    # Legs: thigh/shin plates and boots.
    for side, sx in (("l", -0.10), ("r", 0.10)):
        add(common.box("thigh_" + side, (0.145, 0.15, 0.34), (sx, 0.0, 0.76), suit, bevel=0.04))
        add(common.box("knee_" + side, (0.12, 0.13, 0.10), (sx, -0.02, 0.56), blue, bevel=0.03))
        add(common.box("shin_" + side, (0.13, 0.14, 0.32), (sx, 0.0, 0.36), suit, bevel=0.04))
        add(common.box("boot_" + side, (0.15, 0.24, 0.14), (sx, -0.04, 0.07), blue, bevel=0.03))

    # Arms. Aim pose points the rifle forward (-Y) from the right shoulder.
    if pose == "aim":
        add(common.box("upperarm_r", (0.11, 0.30, 0.12), (0.24, -0.10, 1.38), suit,
                       rotation=(0.35, 0.0, 0.0), bevel=0.03))
        add(common.box("forearm_r", (0.10, 0.28, 0.10), (0.22, -0.36, 1.34), suit,
                       rotation=(0.15, 0.0, 0.0), bevel=0.03))
        add(common.box("upperarm_l", (0.11, 0.26, 0.12), (-0.24, -0.12, 1.35), suit,
                       rotation=(0.55, 0.0, -0.15), bevel=0.03))
        add(common.box("forearm_l", (0.10, 0.26, 0.10), (-0.13, -0.34, 1.30), suit,
                       rotation=(0.25, 0.0, 0.35), bevel=0.03))
    else:
        for side, sx in (("l", -0.23), ("r", 0.23)):
            add(common.box("upperarm_" + side, (0.11, 0.13, 0.30), (sx, 0.0, 1.28), suit, bevel=0.03))
            add(common.box("forearm_" + side, (0.10, 0.12, 0.28), (sx, -0.02, 1.00), suit, bevel=0.03))

    # Rifle along -Y at the right hand.
    gun = add(common.box("rifle_body", (0.075, 0.52, 0.10), (0.20, -0.42, 1.38), dark, bevel=0.012))
    add(common.cylinder("rifle_barrel", 0.028, 0.42, (0.20, -0.86, 1.40), dark,
                        rotation=(math.pi / 2, 0.0, 0.0), vertices=12))
    add(common.box("rifle_mag", (0.06, 0.10, 0.18), (0.20, -0.35, 1.28), dark, bevel=0.01))
    add(common.box("rifle_stock", (0.07, 0.20, 0.12), (0.20, -0.06, 1.34), dark, bevel=0.02))
    add(common.box("rifle_scope", (0.04, 0.16, 0.05), (0.20, -0.48, 1.46), dark, bevel=0.008))
    return parts


def _join(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = "soldier"
    return obj


def build(obj_path: str = BASE_OBJ, colour: str = BLUE, pose: str = "aim"):
    common.reset()
    body = _import_base(obj_path)
    if pose == "crouch":
        body.scale = (1.0, 1.0, 0.60)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    blue = common.material("armour_blue", colour, ARMOUR_ROUGHNESS, metallic=0.15)
    suit = common.material("suit_blue", SUIT, 0.55)
    dark = common.material("suit_dark", DARK, 0.45)
    body.data.materials.append(suit)
    parts = _build_soldier((blue, suit, dark), pose=pose)
    soldier = _join([body] + parts)

    # Origin at the feet, facing -Y.
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    return soldier


def export(glb: str, obj_path: str = BASE_OBJ, colour: str = BLUE, pose: str = "aim"):
    build(obj_path, colour, pose)
    os.makedirs(os.path.dirname(os.path.abspath(glb)), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB",
                              export_apply=True, use_selection=False)
    print("STEP ok soldier glb", glb)
    return glb


def place(glb: str, location=(0, 0, 0), yaw: float = 0.0, scale: float = 1.0,
          pose: str = "aim", colour: str = BLUE):
    """Append the built soldier into the current scene (for stills and shots)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    for r in roots:
        r.location = location
        r.rotation_euler = (0.0, 0.0, yaw)
        r.scale = (scale, scale, scale)
    return roots


def main() -> int:
    glb = common.arg("--glb") or os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                              "out", "soldier.glb")
    obj_path = common.arg("--obj") or BASE_OBJ
    export(glb, obj_path, pose=common.arg("--pose") or "aim")
    return 0


if __name__ == "__main__":
    sys.exit(main())
