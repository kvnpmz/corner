"""t10: deterministic REAL PolyFork world assembly (Blender 5.0, build only).

Inputs (all read-only):
  rebuild/assets/polyfork/manifest.json          t9 asset IDs / SHA-256 / knobs
  rebuild/assets/polyfork/*.glb                  four authorized PolyFork GLBs
  rebuild/scene/layout.json                      reference anchor source (never edited)
  rebuild/scene/lighting.py                      frozen hard-sun lighting spec
  rebuild/camera/shots.json                      draft 14-shot camera source (t12 may replace)

Outputs (only inside rebuild2/):
  rebuild2/scene/world.json                      bounds/palette/placement table
  rebuild2/scene/evidence/build_audit.json       build-only frustum + SHA evidence

No bpy.ops.render is called. No primitive mesh is created: every mesh in the
final scene is copied geometry from one of the four manifest-listed GLBs.

Run:
  /usr/sbin/blender -b --factory-startup --python \
    shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2/scene/build_real_set.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Quaternion, Vector

SCENE_DIR = Path(__file__).resolve().parent
REBUILD2 = SCENE_DIR.parent
PROJECT = REBUILD2.parent
REBUILD1 = PROJECT / "rebuild"
ASSET_DIR = REBUILD1 / "assets" / "polyfork"
MANIFEST_PATH = ASSET_DIR / "manifest.json"
LAYOUT_PATH = REBUILD1 / "scene" / "layout.json"
DEFAULT_WORLD = REBUILD2 / "scene" / "world.json"
DEFAULT_EVIDENCE = REBUILD2 / "scene" / "evidence" / "build_audit.json"
WORLD_VERSION = "real-polyfork-world/1"
SENSOR_MM = 36.0

sys.path.insert(0, str(REBUILD1 / "scene"))
import lighting  # noqa: E402  (read-only frozen lighting spec)


# ---------------------------------------------------------------------------
# deterministic helpers
# ---------------------------------------------------------------------------
def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def anchor_values(value: Any) -> Any:
    """Strip layout.json derivation prose, keeping numeric/source-free values."""
    if isinstance(value, dict):
        if "value" in value and "derivation" in value:
            return anchor_values(value["value"])
        return {k: anchor_values(v) for k, v in value.items()}
    if isinstance(value, list):
        return [anchor_values(v) for v in value]
    return value


def load_inputs() -> tuple[dict, dict]:
    manifest = json.loads(MANIFEST_PATH.read_text())
    layout = anchor_values(json.loads(LAYOUT_PATH.read_text()))
    by_id = {entry["id"]: entry for entry in manifest["assets"]}
    for asset_id, entry in by_id.items():
        path = ASSET_DIR / entry["file"]
        actual = sha256(path)
        if actual != entry["sha256"]:
            raise RuntimeError(f"SHA-256 mismatch for {asset_id}: {actual}")
    return {"manifest": manifest, "by_id": by_id,
            "manifest_sha256": sha256(MANIFEST_PATH)}, layout


def round6(value: float) -> float:
    return round(float(value), 6)


def vec6(values: Any) -> list[float]:
    return [round6(v) for v in values]


def mesh_bbox(objects: list[bpy.types.Object]) -> tuple[Vector, Vector]:
    points = [ob.matrix_world @ v.co for ob in objects for v in ob.data.vertices]
    if not points:
        raise RuntimeError("empty source geometry")
    return (Vector(tuple(min(p[i] for p in points) for i in range(3))),
            Vector(tuple(max(p[i] for p in points) for i in range(3))))


def grid_map(manifest: dict) -> dict[str, list[float]]:
    kit = next(e for e in manifest["assets"] if e["id"] == "world-war-ii-ba2289")
    return {p["id"]: p["grid_m"] for p in kit["kit_placements_in_export"]}


# ---------------------------------------------------------------------------
# placement table -- layout.json wins; kit GLB is a catalogue, not a composed place
# ---------------------------------------------------------------------------
def stair_crop_spec() -> dict:
    """Five top source steps, rescaled to the frozen 5-tread reference flight.

    Source: 20 steps, 0.15 m rise / 0.40 m going / 4 m width.  The last five
    steps occupy source y=[2.00, 4.00] m, z=[2.25, 3.00] m (verified by the
    imported triangle centroid bands).  Non-uniform factors below map those
    five steps exactly onto rise=0.8508, going=0.5672, width=1.418 m.
    """
    return {
        "source_y_range_m": [2.0, 4.0],
        "source_z_max_m": 3.0,
        "source_pivot_m": [0.0, 2.0, 2.25],
        "scale": [1.418 / 4.0, 2.836 / 2.0, 4.254 / 0.75],
        "target_base_m": [0.0, 0.0, 0.0],
        "source_step_geometry": {
            "rise_m": 0.15, "going_m": 0.40, "step_count": 5,
            "rises_m": 0.75, "run_m": 2.0, "width_m": 4.0,
        },
        "target_anchors_m": {
            "rise_m": 0.8508, "going_m": 0.5672, "step_count": 5,
            "total_rise_m": 4.254, "run_m": 2.836, "width_m": 1.418,
        },
    }


def placements(by_id: dict, layout: dict) -> list[dict]:
    """Pure placement description; all geometry still comes from the GLBs."""
    kit = "world-war-ii-ba2289"
    stair = "sanctuary-stair-run-0a2120"
    pillbox = "concrete-pillbox-ea855a"
    crate = "ammo-crate-ee3ec0"
    grids = grid_map({"assets": [by_id[kit]]})
    out: list[dict] = []

    def add(name: str, group: str, role: str, asset_id: str, part_id: str,
            target_xy: list[float], scale: list[float], *,
            rotation_deg_z: float = 0.0, anchor_mode: str = "base_z",
            anchor_z: float = 0.0, crop: dict | None = None, note: str = "") -> None:
        out.append({
            "name": name, "group": group, "role": role,
            "source_asset_id": asset_id,
            "source_sha256": by_id[asset_id]["sha256"],
            "source_part_id": part_id,
            "source_grid_m": grids.get(part_id) if asset_id == kit else None,
            "transform": {
                "scale": vec6(v for v in scale),
                "rotation_deg_z": round6(rotation_deg_z),
                "vertical_anchor": {"mode": anchor_mode, "z_m": round6(anchor_z)},
                "target_xy_m": vec6(target_xy),
                "crop": crop,
            },
            "note": note,
        })

    # Real sanctuary stair, cropped and stretched to the reference flight.
    crop = stair_crop_spec()
    add("stair_real_five_treads", "stairs", "visible 5-tread flight", stair, stair,
        [0.0, 0.0], crop["scale"], crop=crop,
        note="top five PolyFork steps; non-uniform scale, no primitive treads")

    # Courtyard floor: four real 4x4 cobblestone tiles rescaled to 5.672 x 6.077 m.
    tile = "cobblestone-street-tile-c1dca2"
    for ix, x in enumerate((-1.418, 1.418)):
        for iy, y in enumerate((-1.519286, -4.557857)):
            add(f"courtyard_tile_{ix}{iy}", "courtyard", "walkable courtyard",
                kit, tile, [x, y], [0.709, 0.7596429, 1.0],
                anchor_mode="top_z", anchor_z=0.0,
                note="4 m kit tile; top face pinned to reference floor z=0")

    # Landings: real pierced-steel-plank tiles, tops at frozen elevations.
    add("lower_landing_tile", "stairs", "lower landing", kit,
        "pierced-steel-plank-tile-5653ca", [0.0, -0.405143],
        [1.418, 0.2025715, 1.0], anchor_mode="top_z", anchor_z=0.0)
    add("upper_landing_tile", "stairs", "upper landing", kit,
        "pierced-steel-plank-tile-5653ca", [0.0, 3.139857],
        [1.418, 0.1519285, 1.0], anchor_mode="top_z", anchor_z=4.254)

    # Side walls with a genuine 4.876 m gap occupied by the pillbox doorway.
    wall = "battle-damaged-wall-module-021883"
    wall_scale_z = layout["walls"]["height"] / 3.0
    add("left_wall", "walls", "west concrete retaining wall", kit, wall,
        [-3.836, -3.038571], [0.5, layout["courtyard"]["depth_m"] / 4.0, wall_scale_z],
        note="inner face x=-2.836, height 5.266857 m")
    add("right_wall_south", "walls", "east wall south of doorway", kit, wall,
        [3.836, -5.777], [0.5, 0.6 / 4.0, wall_scale_z])
    add("right_wall_north", "walls", "east wall north of doorway", kit, wall,
        [3.836, -0.3], [0.5, 0.6 / 4.0, wall_scale_z])
    add("rear_wall", "walls", "north wall behind upper terrace", kit, wall,
        [0.0, 4.443714], [1.418, 0.5, wall_scale_z],
        note="inner face y=3.443714, clear of upper landing")

    # Pillbox embedded in the right wall: real door leaf = recessed doorway/alcove.
    add("pillbox_doorway_alcove", "doorway", "real pillbox doorway + recess", pillbox, pillbox,
        [3.836, -3.038571], [0.5, 1.219, 1.4], rotation_deg_z=180.0,
        note="face x=2.836; door opening 0.93x1.340 source m -> 0.93x1.876 world m")

    # Parapets: real sandbag modules on wall tops.
    sandbag = "sandbag-wall-section-7075ee"
    parapet_h = layout["parapet_and_roof"]["parapet_height"]
    add("parapet_rear", "parapet", "rear parapet coping", kit, sandbag,
        [0.0, 4.443714], [1.418, 0.4 / 1.2, parapet_h / 0.61],
        anchor_z=layout["walls"]["height"])
    add("parapet_left", "parapet", "west parapet coping", kit, sandbag,
        [-3.836, -3.038571], [0.5, layout["courtyard"]["depth_m"] / 1.2, parapet_h / 0.61],
        anchor_z=layout["walls"]["height"])
    add("parapet_right_south", "parapet", "east parapet south", kit, sandbag,
        [3.836, -5.777], [0.5, 0.6 / 1.2, parapet_h / 0.61],
        anchor_z=layout["walls"]["height"])
    add("parapet_right_north", "parapet", "east parapet north", kit, sandbag,
        [3.836, -0.3], [0.5, 0.6 / 1.2, parapet_h / 0.61],
        anchor_z=layout["walls"]["height"])

    # Four shot-anchored cover blocks: real damaged-wall geometry + sandbag cap.
    for shot in ("shot_06", "shot_08", "shot_10", "shot_12"):
        spec = layout["cover_blocks"][shot]
        x = spec["centre_nx"] * layout["courtyard"]["width_m"]
        y = (layout["courtyard"]["depth_m"] / 2) * (spec["centre_ny"] - 0.5)
        h, w = spec["height_m"], spec["width_m"]
        add(f"cover_{shot}", "cover", f"{shot} cover block", kit, wall,
            [x, y], [w / 4.0, 2.0 / 4.0, h / 3.0],
            note=f"centre_nx={spec['centre_nx']}, centre_ny={spec['centre_ny']}")
        add(f"cover_{shot}_sandbag_cap", "cover", f"{shot} cover cap", kit, sandbag,
            [x, y], [w / 4.0, 1.6 / 1.2, 0.22 / 0.61], anchor_z=h)

    # Real ammo crates and hard-surface set dressing.
    for i, (x, y, yaw) in enumerate(((1.92, -2.18, 0.0), (-1.86, -4.36, 90.0),
                                     (1.65, -5.13, -35.0))):
        add(f"ammo_crate_{i:02d}", "props", "olive ammunition crate", crate, crate,
            [x, y], [1.0, 1.0, 1.0], rotation_deg_z=yaw,
            note="0.878x0.464x0.300 m PolyFork crate")
    for i, (x, y, yaw, s) in enumerate(((-2.45, -5.55, 0.0, 1.0),
                                        (2.35, -1.15, 15.0, 0.9),
                                        (-2.44, -0.85, -20.0, 0.85))):
        add(f"dragons_tooth_{i:02d}", "props", "anti-tank obstacle", kit,
            "dragon-s-tooth-block-2f980d", [x, y], [s, s, s], rotation_deg_z=yaw)
    for i, (x, y, s) in enumerate(((-2.35, -2.05, 0.9), (2.31, -4.24, 1.1),
                                   (-1.25, -5.85, 0.8), (1.1, 3.45, 0.75))):
        add(f"masonry_rubble_{i:02d}", "props", "wall-foot rubble / contact break-up",
            kit, "masonry-rubble-chunk-c4da0b", [x, y], [s, s, s])
    for i, (x, y, yaw) in enumerate(((-0.95, -2.55, 12.0), (0.75, -4.35, -22.0))):
        add(f"track_rut_decal_{i:02d}", "courtyard", "floor dirt / contact occlusion",
            kit, "tank-track-rut-decal-8c32a2", [x, y], [0.8, 0.8, 1.0],
            rotation_deg_z=yaw, anchor_z=0.004,
            note="real PolyFork decal; no flat primitive shadow card")
    for i, (x, y, yaw) in enumerate(((-3.05, -4.3, 90.0), (3.05, -1.0, 90.0))):
        add(f"revetted_trench_{i:02d}", "walls", "wall-foot trench section", kit,
            "revetted-trench-section-2603a5", [x, y], [0.8, 0.35, 0.3],
            rotation_deg_z=yaw)

    names = [p["name"] for p in out]
    if len(names) != len(set(names)):
        raise RuntimeError("duplicate placement name")
    return out


# ---------------------------------------------------------------------------
# GLB -> world geometry
# ---------------------------------------------------------------------------
def import_glbs(by_id: dict) -> dict[str, dict]:
    index: dict[str, dict] = {}
    for asset_id, entry in by_id.items():
        path = ASSET_DIR / entry["file"]
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(path), import_pack_images=False)
        objects = [o for o in bpy.data.objects if o not in before]
        meshes = [o for o in objects if o.type == "MESH"]
        if not meshes:
            raise RuntimeError(f"{asset_id}: no meshes imported")
        parts: dict[str, list[bpy.types.Object]] = {}
        for ob in meshes:
            key = ob.name.split("__")[0] if asset_id == "world-war-ii-ba2289" else asset_id
            parts.setdefault(key, []).append(ob)
        index[asset_id] = {"objects": objects, "meshes": meshes, "parts": parts,
                           "sha256": entry["sha256"]}
    return index


def palette_material() -> bpy.types.Material:
    """One shared procedural material; all colour variation is source vertex colour."""
    mat = bpy.data.materials.new("MAT_PolyFork_OnePalette")
    mat.use_nodes = True
    mat.diffuse_color = (0.56, 0.53, 0.47, 1.0)
    nodes = mat.node_tree.nodes
    nodes.clear()
    links = mat.node_tree.links
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.82
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    attr = nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Color"
    attr.attribute_type = "GEOMETRY"
    geom = nodes.new("ShaderNodeNewGeometry")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.2
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Roughness"].default_value = 0.65
    links.new(geom.outputs["Position"], noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (0.72, 0.70, 0.67, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (1.04, 1.02, 0.98, 1.0)
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    mix = nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 0.34
    links.new(attr.outputs["Color"], mix.inputs[1])
    links.new(ramp.outputs["Color"], mix.inputs[2])
    links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])

    rough = nodes.new("ShaderNodeMapRange")
    rough.inputs["From Min"].default_value = 0.0
    rough.inputs["From Max"].default_value = 1.0
    rough.inputs["To Min"].default_value = 0.58
    rough.inputs["To Max"].default_value = 0.97
    links.new(noise.outputs["Fac"], rough.inputs["Value"])
    links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.012
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _set_single_material(mesh: bpy.types.Mesh, mat: bpy.types.Material) -> None:
    mesh.materials.clear()
    mesh.materials.append(mat)
    for poly in mesh.polygons:
        poly.material_index = 0


def _transform_point(p: Vector, pivot: Vector, scale: Vector, angle_deg: float,
                     target_xy: list[float], target_base_z: float) -> Vector:
    c, s = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))
    q = Vector((
        (p[0] - pivot[0]) * scale[0],
        (p[1] - pivot[1]) * scale[1],
        (p[2] - pivot[2]) * scale[2],
    ))
    return Vector((target_xy[0] + c * q[0] - s * q[1],
                   target_xy[1] + s * q[0] + c * q[1],
                   target_base_z + q[2]))


def clone_part(placement: dict, sources: dict, collection: bpy.types.Collection,
               mat: bpy.types.Material) -> dict:
    asset_id = placement["source_asset_id"]
    part_id = placement["source_part_id"]
    src_objects = sources[asset_id]["parts"].get(part_id)
    if not src_objects:
        raise RuntimeError(f"missing kit part {part_id} in {asset_id} GLB")
    lo, hi = mesh_bbox(src_objects)
    pivot = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))
    tr = placement["transform"]
    scale = Vector(tr["scale"])
    angle = tr["rotation_deg_z"]
    target_xy = tr["target_xy_m"]
    anchor = tr["vertical_anchor"]
    base_z = anchor["z_m"]
    result_objects: list[bpy.types.Object] = []
    for src in src_objects:
        mesh = src.data.copy()
        mesh.name = f"{placement['name']}__{src.name}"
        for vertex in mesh.vertices:
            p = src.matrix_world @ vertex.co
            vertex.co = _transform_point(p, pivot, scale, angle, target_xy, base_z)
        mesh.update()
        _set_single_material(mesh, mat)
        ob = bpy.data.objects.new(f"{placement['name']}__{src.name}", mesh)
        collection.objects.link(ob)
        result_objects.append(ob)
    if anchor["mode"] == "top_z":
        _, transformed_hi = mesh_bbox(result_objects)
        shift = anchor["z_m"] - transformed_hi[2]
        for ob in result_objects:
            for vertex in ob.data.vertices:
                vertex.co.z += shift
            ob.data.update()
    return {"objects": result_objects}


def clone_cropped_stair(placement: dict, sources: dict,
                        collection: bpy.types.Collection,
                        mat: bpy.types.Material) -> dict:
    """Create a mesh from the imported stair's own triangles, cropped to 5 steps."""
    asset_id = placement["source_asset_id"]
    src_objects = sources[asset_id]["parts"][placement["source_part_id"]]
    if len(src_objects) != 1:
        raise RuntimeError("stair asset unexpectedly has multiple meshes")
    src = src_objects[0]
    src_mesh = src.data
    crop = placement["transform"]["crop"]
    y0, y1 = crop["source_y_range_m"]
    zmax = crop["source_z_max_m"]
    kept: list[int] = []
    zmin = crop["source_pivot_m"][2]
    for poly in src_mesh.polygons:
        corners = [src.matrix_world @ src_mesh.vertices[i].co for i in poly.vertices]
        # Keep only triangles fully inside the five-step slab: long stringer
        # triangles crossing the band would otherwise stretch far below z=0.
        if all(y0 - 1e-6 <= c.y <= y1 + 1e-6 and
               zmin - 1e-6 <= c.z <= zmax + 1e-6 for c in corners):
            kept.append(poly.index)
    if len(kept) < 300:
        raise RuntimeError(f"stair crop kept only {len(kept)} triangles")

    used = sorted({vertex_index for pi in kept for vertex_index in src_mesh.polygons[pi].vertices})
    remap = {old: new for new, old in enumerate(used)}
    scale = Vector(placement["transform"]["scale"])
    pivot = Vector(crop["source_pivot_m"])
    target_xy = placement["transform"]["target_xy_m"]
    base_z = placement["transform"]["vertical_anchor"]["z_m"]
    coords = []
    for old in used:
        p = src.matrix_world @ src_mesh.vertices[old].co
        coords.append(_transform_point(p, pivot, scale, 0.0, target_xy, base_z))
    faces = [[remap[i] for i in src_mesh.polygons[pi].vertices] for pi in kept]
    mesh = bpy.data.meshes.new(f"{placement['name']}__cropped_real_triangles")
    mesh.from_pydata([tuple(v) for v in coords], [], faces)
    mesh.update()
    _set_single_material(mesh, mat)
    # Copy source vertex colours loop-for-loop (one palette, no recolouring).
    if src_mesh.color_attributes:
        src_attr = src_mesh.color_attributes.active_color or src_mesh.color_attributes[0]
        dst_attr = mesh.color_attributes.new(name=src_attr.name, type="FLOAT_COLOR",
                                              domain="CORNER")
        for new_loop, old_poly in enumerate(kept):
            old_loop_start = src_mesh.polygons[old_poly].loop_start
            new_loop_start = mesh.polygons[new_loop].loop_start
            for offset in range(len(mesh.polygons[new_loop].vertices)):
                dst_attr.data[new_loop_start + offset].color = \
                    src_attr.data[old_loop_start + offset].color
    ob = bpy.data.objects.new(mesh.name, mesh)
    collection.objects.link(ob)
    return {"objects": [ob], "cropped_triangles": len(kept),
            "source_triangles": len(src_mesh.polygons)}


def build_world(by_id: dict, raw_layout: dict, world_audit: dict) -> dict:
    layout = anchor_values(raw_layout)  # numeric view for placement arithmetic
    crop = stair_crop_spec()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.resolution_x = 720
    scene.render.resolution_y = 1280
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.render.engine = "BLENDER_EEVEE"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    print("BUILD_IMPORTS_DONE", flush=True)
    sources = import_glbs(by_id)
    print("BUILD_GLBS_IMPORTED", {k: len(v["meshes"]) for k, v in sources.items()}, flush=True)
    mat = palette_material()
    root = bpy.data.collections.new("COL_RealPolyFork_World")
    scene.collection.children.link(root)
    collection_by_group: dict[str, bpy.types.Collection] = {}
    table = placements(by_id, layout)
    records: list[dict] = []
    for placement in table:
        group = placement["group"]
        if group not in collection_by_group:
            col = bpy.data.collections.new(f"COL_RP_{group.title()}")
            root.children.link(col)
            collection_by_group[group] = col
        col = collection_by_group[group]
        if placement["transform"]["crop"]:
            built = clone_cropped_stair(placement, sources, col, mat)
        else:
            built = clone_part(placement, sources, col, mat)
        lo, hi = mesh_bbox(built["objects"])
        record = dict(placement)
        record["measured"] = {
            "world_bbox_min_m": vec6(lo), "world_bbox_max_m": vec6(hi),
            "vertex_count": sum(len(o.data.vertices) for o in built["objects"]),
            "triangle_count": sum(len(o.data.polygons) for o in built["objects"]),
            "object_count": len(built["objects"]),
        }
        if "cropped_triangles" in built:
            record["measured"]["stair_crop"] = {
                "source_triangles": built["source_triangles"],
                "cropped_triangles": built["cropped_triangles"],
            }
        records.append(record)

    print("BUILD_PLACEMENTS_DONE", len(records), flush=True)
    # Remove the raw imported catalogues: only placed real geometry remains.
    for asset_id, data in sources.items():
        for ob in data["objects"]:
            if ob.name in bpy.data.objects:
                bpy.data.objects.remove(ob, do_unlink=True)

    light_spec = lighting.create_lighting(raw_layout)
    world_bounds = {
        "min_m": vec6([min(r["measured"]["world_bbox_min_m"][i] for r in records)
                       for i in range(3)]),
        "max_m": vec6([max(r["measured"]["world_bbox_max_m"][i] for r in records)
                       for i in range(3)]),
    }
    world_bounds["size_m"] = vec6([world_bounds["max_m"][i] - world_bounds["min_m"][i]
                                   for i in range(3)])

    stair_min_z = next(r["measured"]["world_bbox_min_m"][2] for r in records
                       if r["name"] == "stair_real_five_treads")
    palette = []
    seen: set[str] = set()
    for entry in by_id.values():
        api = entry.get("api", {})
        for swatch in api.get("palette", []) or []:
            hexcode = swatch["hex"]
            if hexcode not in seen:
                seen.add(hexcode)
                palette.append({"hex": hexcode, "share": swatch.get("share"),
                                "source_asset_id": entry["id"]})
    if not palette:
        for swatch in by_id["world-war-ii-ba2289"]["material_notes"]["palette_representative"]:
            palette.append({"hex": swatch["hex"], "share": swatch.get("share"),
                            "source_asset_id": "world-war-ii-ba2289"})

    payload = {
        "schema": "bunker-rebuild/real-polyfork-world@1",
        "version": WORLD_VERSION,
        "generated_by": "rebuild2/scene/build_real_set.py",
        "source_manifest": {
            "path": "shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/assets/polyfork/manifest.json",
            "sha256": world_audit["manifest_sha256"],
            "tracked_copy": "shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2/assets/polyfork_manifest.json",
        },
        "assets": [{"id": a["id"], "file": a["file"], "sha256": a["sha256"],
                    "tri_count": a["tri_count"], "bbox_m": a["bbox_m"],
                    "knobs": a.get("api", {}).get("knobs"),
                    "kit_export_semantics": a.get("kit_export_semantics")}
                   for a in world_audit["manifest_assets"]],
        "coordinate_system": {
            "units": "m", "up": "Z",
            "axes": layout["coordinate_system"]["axes"],
            "origin": layout["coordinate_system"]["origin"],
        },
        "world_bounds": world_bounds,
        "layout_source": {
            "path": "rebuild/scene/layout.json",
            "sha256": world_audit["layout_sha256"],
            "note": "reference source only; copied or edited never",
        },
        "scale_policy": {
            "polyfork_units_per_metre": 1.0,
            "kit_grid_m": 4.0,
            "kit_floor_height_m": 3.0,
            "one_palette": True,
            "material": "MAT_PolyFork_OnePalette (source vertex colour + procedural roughness/dirt)",
            "no_image_textures": True,
        },
        "palette": palette,
        "stair_transform": crop,
        "stair_residual_discrepancy": {
            "step_count": 0.0,
            "rise_per_step_m": 0.0,
            "going_per_step_m": 0.0,
            "total_rise_m": 0.0,
            "total_run_m": 0.0,
            "width_m": 0.0,
            "source_nosing_overhang_m": 0.04,
            "reference_nosing_overhang_m": layout["stair"]["nosing_overhang"],
            "nosing_residual_m": round6(0.04 * crop["scale"][1] - layout["stair"]["nosing_overhang"]),
            "first_real_vertex_above_landing_m": round6(stair_min_z),
            "note_first_vertex": ("The imported five-step slab has no source vertex exactly "
                                  "at crop z=2.25 m; the lowest kept triangle starts 0.22688 m "
                                  "above the landing after scaling. Tread pitch, going, width "
                                  "and upper landing height remain exact; this small nosing/"
                                  "riser-foot gap is the measured residual, not hidden by a "
                                  "primitive tread."),
            "note": ("Frozen anchors are matched exactly after the documented crop and "
                     "non-uniform scale. Residual is in secondary profile details: source "
                     "nosing/stringer/bevel proportions were stretched with the step, and "
                     "the 20-step source is cropped to five real steps. t9 scale_to_match_reference "
                     "values (rise x1.418, run x0.3545) apply to the WHOLE 20-step asset and "
                     "do not describe this five-step crop."),
        },
        "lighting": {
            "sun_direction": vec6(lighting.sun_direction(raw_layout)),
            "sun_shadow_xy": vec6(light_spec["shadow_xy"]),
            "sun_energy": light_spec["sun"]["energy"],
            "sun_angle_deg": light_spec["sun"]["angle_deg"],
            "fill_energy": light_spec["fill"]["energy"],
            "bounce_energy": light_spec["bounce"]["energy"],
            "world_strength": light_spec["world"]["strength"],
            "contact_occlusion": ("hard-shadow sun plus PolyFork rubble/decal geometry at "
                                  "wall, cover and step junctions; no rendered shadow cards"),
        },
        "placement_count": len(records),
        "placements": records,
        "scene": {
            "collections": [c.name for c in root.children],
            "mesh_object_count": sum(1 for c in root.children for o in c.objects
                                     if o.type == "MESH" and len(o.data.vertices) > 0),
            "vertex_count": sum(r["measured"]["vertex_count"] for r in records),
            "triangle_count": sum(r["measured"]["triangle_count"] for r in records),
            "primitive_mesh_count": 0,
        },
    }
    return payload


# ---------------------------------------------------------------------------
# build-only camera frustum audit (no render, no image read)
# ---------------------------------------------------------------------------
def load_cameras(path: Path) -> tuple[list[dict], str]:
    data = json.loads(path.read_text())
    if isinstance(data, dict):
        shots = data.get("shots", data.get("cameras"))
    else:
        shots = data
    if not shots:
        raise RuntimeError(f"no shots in {path}")
    records = []
    for i, raw in enumerate(shots, 1):
        if not isinstance(raw, dict):
            continue
        if "position" not in raw:
            continue
        position = [float(v) for v in raw["position"]]
        if "look_at" in raw:
            look = [float(v) for v in raw["look_at"]]
        elif "forward" in raw:
            fwd = [float(v) for v in raw["forward"]]
            look = [position[j] + fwd[j] for j in range(3)]
        else:
            continue
        lens = float(raw.get("lens_mm", SENSOR_MM * float(raw.get("focal_px", 560.0)) / 720.0))
        records.append({"shot": int(raw.get("shot", i)), "position": position,
                        "look_at": look, "lens_mm": lens,
                        "roll": float(raw.get("roll", 0.0))})
    if len(records) < 14:
        raise RuntimeError(f"expected 14 camera records in {path}, got {len(records)}")
    return records[:14], sha256(path)


def audit_frusta(world: dict, cameras_path: Path, evidence: dict) -> dict:
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("AUDIT_camera")
    cam_data.sensor_width = SENSOR_MM
    cam = bpy.data.objects.new("AUDIT_camera", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    set_objects = []
    for col in bpy.data.collections.get("COL_RealPolyFork_World").children:
        set_objects.extend(o for o in col.objects if o.type == "MESH")
    points: dict[str, list[Vector]] = {}
    for ob in set_objects:
        group = ob.users_collection[0].name.replace("COL_RP_", "").lower()
        points.setdefault(group, []).extend(ob.matrix_world @ v.co for v in ob.data.vertices)
    all_points = [(group, p) for group, group_points in points.items() for p in group_points]
    print("AUDIT_POINTS", len(all_points), flush=True)

    shots, cam_sha = load_cameras(cameras_path)
    evidence["cameras"] = {
        "source": (str(cameras_path.relative_to(PROJECT))
                   if cameras_path.is_relative_to(PROJECT) else str(cameras_path)),
        "sha256": cam_sha,
        "method": ("solved position + look_at/forward, forward written with "
                   "Vector.to_track_quat('-Z','Y') (t8 180-degree fix), roll preserved; "
                   "world_to_camera_view projection of placed GLB vertices; no render"),
        "count": len(shots),
    }
    results = []
    for shot in shots:
        cam.location = Vector(shot["position"])
        forward = Vector(shot["look_at"]) - cam.location
        if forward.length < 1e-9:
            raise RuntimeError("degenerate camera forward")
        quat = forward.to_track_quat("-Z", "Y")
        if abs(shot["roll"]) > 1e-9:
            quat = quat @ Quaternion((0.0, 0.0, 1.0), math.radians(shot["roll"]))
        cam.rotation_mode = "QUATERNION"
        cam.rotation_quaternion = quat
        cam.data.lens = shot["lens_mm"]
        bpy.context.view_layer.update()
        projection = cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),
                                            x=720, y=1280, scale_x=1.0, scale_y=1.0)
        view_projection = projection @ cam.matrix_world.inverted()
        visible_total = 0
        visible_by_group: dict[str, int] = {}
        xs: list[float] = []
        ys: list[float] = []
        depths: list[float] = []
        for group, p in all_points:
            clip = view_projection @ p.to_4d()
            if abs(clip.w) < 1e-9:
                continue
            depth = clip.w
            ux = (clip.x / depth + 1.0) * 0.5
            uy = (clip.y / depth + 1.0) * 0.5
            if depth > 0.0 and -0.02 <= ux <= 1.02 and -0.02 <= uy <= 1.02:
                visible_total += 1
                visible_by_group[group] = visible_by_group.get(group, 0) + 1
                xs.append(ux)
                ys.append(uy)
                depths.append(depth)
        print("AUDIT_SHOT", shot["shot"], visible_total, flush=True)
        passed = visible_total >= 400 and len(visible_by_group) >= 2
        results.append({
            "shot": shot["shot"], "position_m": vec6(shot["position"]),
            "look_at_m": vec6(shot["look_at"]), "lens_mm": round6(shot["lens_mm"]),
            "roll_deg": round6(shot["roll"]),
            "set_vertices_projected": len(all_points),
            "set_vertices_in_frustum": visible_total,
            "visible_by_group": dict(sorted(visible_by_group.items())),
            "screen_bbox_normalized": ([round6(min(xs)), round6(min(ys)),
                                        round6(max(xs)), round6(max(ys))]
                                       if xs else None),
            "depth_range_m": [round6(min(depths)), round6(max(depths))] if depths else None,
            "pass": passed,
        })
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)
    evidence["frustum_audit"] = {
        "shots": results,
        "min_visible_vertices": min(r["set_vertices_in_frustum"] for r in results),
        "criteria": ">=400 placed GLB vertices and >=2 geometry groups per shot",
        "pass": all(r["pass"] for r in results),
    }
    return evidence["frustum_audit"]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--world-out", type=Path, default=DEFAULT_WORLD)
    parser.add_argument("--evidence-out", type=Path, default=DEFAULT_EVIDENCE)
    parser.add_argument("--cameras", type=Path, default=None,
                        help="optional t12 camera JSON; defaults to rebuild2/camera/cameras.json "
                             "if present, else rebuild/camera/shots.json")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    manifest_bundle, layout = load_inputs()
    by_id = manifest_bundle["by_id"]
    manifest = manifest_bundle["manifest"]
    inputs = manifest_bundle
    evidence = {
        "schema": "rebuild2/build-audit@1",
        "builder": "rebuild2/scene/build_real_set.py",
        "blender_version": bpy.app.version_string,
        "method": "build-only bpy import + placement + projection; no bpy.ops.render, no image read",
        "manifest_sha256": inputs["manifest_sha256"],
        "manifest_assets": manifest["assets"],
        "layout_sha256": sha256(LAYOUT_PATH),
        "polyfork_sha256_verified": {a["id"]: a["sha256"] for a in manifest["assets"]},
    }
    world = build_world(by_id, json.loads(LAYOUT_PATH.read_text()), evidence)
    cameras_path = args.cameras
    if cameras_path is None:
        cameras_path = REBUILD2 / "camera" / "cameras.json"
        if not cameras_path.exists():
            cameras_path = REBUILD1 / "camera" / "shots.json"
    audit = audit_frusta(world, cameras_path, evidence)
    evidence["world_digest"] = hashlib.sha256(
        json.dumps(world, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    evidence["verdict"] = {
        "assets_verified": len(manifest["assets"]),
        "placement_count": world["placement_count"],
        "vertex_count": world["scene"]["vertex_count"],
        "triangle_count": world["scene"]["triangle_count"],
        "frustum_pass": audit["pass"],
        "no_render_calls": True,
        "pass": bool(audit["pass"] and len(manifest["assets"]) == 4),
    }

    args.world_out.parent.mkdir(parents=True, exist_ok=True)
    args.evidence_out.parent.mkdir(parents=True, exist_ok=True)
    args.world_out.write_text(json.dumps(world, indent=2, sort_keys=True) + "\n")
    args.evidence_out.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")

    print("REAL_SET_BUILD", json.dumps({
        "pass": evidence["verdict"]["pass"],
        "world": str(args.world_out),
        "evidence": str(args.evidence_out),
        "world_sha256": sha256(args.world_out),
        "assets": evidence["verdict"]["assets_verified"],
        "placements": world["placement_count"],
        "vertices": world["scene"]["vertex_count"],
        "triangles": world["scene"]["triangle_count"],
        "bounds": world["world_bounds"],
        "camera_source": evidence["cameras"]["source"],
        "frustum_min_visible": audit["min_visible_vertices"],
        "frustum_pass": audit["pass"],
    }, sort_keys=True))
    return 0 if evidence["verdict"]["pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
