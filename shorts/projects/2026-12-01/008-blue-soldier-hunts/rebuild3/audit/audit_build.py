#!/usr/bin/env python3
"""g3 T2 build-only audit: real PolyFork set vs the 14 solved g2 cameras.

NO RENDERS.  This script never calls bpy.ops.render and never opens an image.
It rebuilds the real set with rebuild2/scene/build_real_set.py, re-imports each
of the four source GLBs in a throwaway collection to verify import/visibility/
scale/materials, then replays rebuild2/camera/shots2.json through the exact
camera constructor used by rebuild2/look/render_stills.py.  For every mesh
triangle it clips the homogeneous frustum, measures projected area (screen
coverage), camera depth, and face-normal orientation.  It records scene lights,
world/colour management/render state and per-shot occlusion suspects.

Outputs (only under rebuild3/audit/):
  evidence/build_audit.json
  evidence/build_audit.md
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
REBUILD2 = PROJECT / "rebuild2"
REBUILD1 = PROJECT / "rebuild"
CAMERA = REBUILD2 / "camera"
SCENE = REBUILD2 / "scene"
LOOK = REBUILD2 / "look"
EVIDENCE = HERE / "evidence"
for extra in (SCENE, CAMERA, LOOK, REBUILD1 / "scene"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

SHOTS = CAMERA / "shots2.json"
STAGING = CAMERA / "staging2.json"
WORLD_JSON = SCENE / "world.json"
CONTRACT = REBUILD2 / "visual_contract.json"
VERDICT = LOOK / "VERDICT.md"
BUILDER = SCENE / "build_real_set.py"
LIGHTING_PY = REBUILD1 / "scene" / "lighting.py"
RENDER_STILLS = LOOK / "render_stills.py"
MEASURE_PY = REBUILD1 / "metrics" / "measure.py"
WORKTREE = PROJECT.parents[3]
CONTRACT_PY = WORKTREE / "shorts" / "scripts" / "visual_contract.py"
MANIFEST = REBUILD1 / "assets" / "polyfork" / "manifest.json"
LAYOUT = REBUILD1 / "scene" / "layout.json"

GRID_X, GRID_Y = 90, 160
EPS = 1e-9


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def r6(v: float) -> float:
    return round(float(v), 6)


def vec6(v) -> list[float]:
    return [r6(float(x)) for x in v]


def sha_inputs() -> dict[str, str]:
    paths = [HERE / "audit_build.py", SHOTS, STAGING, WORLD_JSON, CONTRACT,
             VERDICT, BUILDER, LIGHTING_PY, RENDER_STILLS, MEASURE_PY,
             CONTRACT_PY, MANIFEST, LAYOUT]
    assets = json.loads(MANIFEST.read_text())
    for entry in assets["assets"]:
        paths.append(REBUILD1 / "assets" / "polyfork" / entry["file"])
    out = {}
    for p in paths:
        p = p.resolve()
        out[str(p.relative_to(WORKTREE))] = sha256(p)
    raw = CONTRACT.read_bytes()
    out["rebuild2/visual_contract.json:canonical_sha256"] = hashlib.sha256(
        raw.strip()).hexdigest()
    return out


def parse_g2_median_lum() -> dict[int, dict]:
    """Read the g2 VERDICT table as evidence only; no image is opened."""
    result: dict[int, dict] = {}
    for line in VERDICT.read_text().splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if len(cells) < 11 or not cells[0].isdigit():
            continue
        try:
            shot = int(cells[0])
            median = float(cells[6])
        except (ValueError, IndexError):
            continue
        result[shot] = {"median_luminance": median, "g2_png": cells[2],
                        "g2_png_sha256": cells[3].strip("`")}
    return result


# ---------------------------------------------------------------------------
# homogeneous triangle clipping / coverage
# ---------------------------------------------------------------------------
PLANES = ((1.0, 0.0, 0.0, 1.0), (-1.0, 0.0, 0.0, 1.0),
          (0.0, 1.0, 0.0, 1.0), (0.0, -1.0, 0.0, 1.0),
          (0.0, 0.0, 1.0, 1.0), (0.0, 0.0, -1.0, 1.0))


def clip_homogeneous(clip_verts: list[tuple[float, float, float, float]]):
    """Clip a triangle by x/y/z = +-w; returns vertices in NDC (u,v,w)."""
    poly = list(clip_verts)
    for a, b, c, d in PLANES:
        if not poly:
            return []
        dist = [a * p[0] + b * p[1] + c * p[2] + d * p[3] for p in poly]
        out = []
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            di, dj = dist[i], dist[j]
            inside_i, inside_j = di >= 0.0, dj >= 0.0
            if inside_i:
                out.append(poly[i])
            if inside_i != inside_j:
                denom = di - dj
                t = di / denom if abs(denom) > 1e-18 else 0.0
                t = min(1.0, max(0.0, t))
                out.append(tuple(poly[i][k] + t * (poly[j][k] - poly[i][k])
                                 for k in range(4)))
        poly = out
    result = []
    for x, y, z, w in poly:
        if w <= 1e-12:
            return []
        result.append((x / w, y / w, w))
    return result


def ndc_area(poly) -> float:
    if len(poly) < 3:
        return 0.0
    twice = 0.0
    for i in range(len(poly)):
        u0, v0, _ = poly[i]
        u1, v1, _ = poly[(i + 1) % len(poly)]
        twice += u0 * v1 - u1 * v0
    return abs(twice) * 0.5


def raster_cells(poly, occupied: bytearray) -> int:
    """Approximate unique screen area with a coarse regular grid."""
    if len(poly) < 3:
        return 0
    us = [p[0] for p in poly]
    vs = [p[1] for p in poly]
    x0 = max(0, int((min(us) + 1.0) * 0.5 * GRID_X))
    x1 = min(GRID_X - 1, int((max(us) + 1.0) * 0.5 * GRID_X))
    y0 = max(0, int((min(vs) + 1.0) * 0.5 * GRID_Y))
    y1 = min(GRID_Y - 1, int((max(vs) + 1.0) * 0.5 * GRID_Y))
    if x1 < x0 or y1 < y0:
        return 0
    tris = []
    for k in range(1, len(poly) - 1):
        tris.append((poly[0], poly[k], poly[k + 1]))
    added = 0
    for gx in range(x0, x1 + 1):
        u = (gx + 0.5) / GRID_X * 2.0 - 1.0
        for gy in range(y0, y1 + 1):
            idx = gy * GRID_X + gx
            if occupied[idx]:
                continue
            v = (gy + 0.5) / GRID_Y * 2.0 - 1.0
            for p0, p1, p2 in tris:
                d1 = (p1[0] - p0[0]) * (v - p0[1]) - (p1[1] - p0[1]) * (u - p0[0])
                d2 = (p2[0] - p1[0]) * (v - p1[1]) - (p2[1] - p1[1]) * (u - p1[0])
                d3 = (p0[0] - p2[0]) * (v - p2[1]) - (p0[1] - p2[1]) * (u - p2[0])
                if (d1 >= 0 and d2 >= 0 and d3 >= 0) or (d1 <= 0 and d2 <= 0 and d3 <= 0):
                    occupied[idx] = 1
                    added += 1
                    break
    return added


# ---------------------------------------------------------------------------
# scene inspection
# ---------------------------------------------------------------------------
def glb_import_audit(by_id: dict, world: dict) -> dict:
    import bpy
    from mathutils import Vector
    result = {}
    manifest_by_id = {a["id"]: a for a in json.loads(MANIFEST.read_text())["assets"]}
    placed_by_asset = Counter(p["source_asset_id"] for p in world["placements"])
    for asset_id, entry in by_id.items():
        path = REBUILD1 / "assets" / "polyfork" / entry["file"]
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(path), import_pack_images=False)
        new = [o for o in bpy.data.objects if o not in before]
        meshes = [o for o in new if o.type == "MESH"]
        lo = Vector((math.inf, math.inf, math.inf))
        hi = Vector((-math.inf, -math.inf, -math.inf))
        tris = 0
        mat_names = set()
        colour_names = set()
        hidden = []
        for ob in new:
            if ob.hide_viewport or ob.hide_render or ob.hide_get():
                hidden.append(ob.name)
            if ob.type != "MESH":
                continue
            tris += len(ob.data.polygons)
            for v in ob.data.vertices:
                p = ob.matrix_world @ v.co
                for axis in range(3):
                    lo[axis] = min(lo[axis], p[axis])
                    hi[axis] = max(hi[axis], p[axis])
            for mat in ob.data.materials:
                if mat:
                    mat_names.add(mat.name)
            for attr in ob.data.color_attributes:
                colour_names.add(attr.name)
        size = [hi[i] - lo[i] for i in range(3)]
        expected = manifest_by_id[asset_id]
        expect_size = expected["bbox_m"]["size"]
        scale_ratios = [size[i] / expect_size[i] if expect_size[i] else None
                        for i in range(3)]
        result[asset_id] = {
            "file": entry["file"], "file_sha256": sha256(path),
            "import_ok": bool(meshes), "imported_objects": len(new),
            "imported_meshes": len(meshes), "imported_triangles": tris,
            "manifest_triangles": expected["tri_count"],
            "triangle_match": tris == expected["tri_count"],
            "bbox_min_m": vec6(lo), "bbox_max_m": vec6(hi), "bbox_size_m": vec6(size),
            "manifest_bbox_size_m": vec6(expect_size),
            "bbox_scale_ratio": [r6(v) for v in scale_ratios],
            "scale_ok": all(v is not None and abs(v - 1.0) <= 0.01 for v in scale_ratios),
            "material_slots": sorted(mat_names), "has_materials": bool(mat_names),
            "vertex_colour_attributes": sorted(colour_names),
            "hidden_objects": hidden,
            "visible_import": bool(meshes) and not hidden,
            "placed_clone_count": placed_by_asset.get(asset_id, 0),
            "note": ("build_real_set removes the raw imported catalogues after cloning "
                     "their triangles; placed clones are the visible geometry."),
        }
        for ob in new:
            bpy.data.objects.remove(ob, do_unlink=True)
        for coll in list(bpy.data.collections):
            if coll.name.startswith("AUDIT_IMPORT_"):
                bpy.data.collections.remove(coll)
    return result


def scene_state() -> dict:
    import bpy
    from mathutils import Vector
    scene = bpy.context.scene
    lights = []
    for ob in scene.objects:
        if ob.type != "LIGHT":
            continue
        data = ob.data
        direction = (ob.matrix_world.to_quaternion() @ Vector((0.0, 0.0, -1.0))).normalized()
        lights.append({
            "name": ob.name, "type": data.type, "energy": r6(data.energy),
            "colour": vec6(data.color[:3]),
            "direction": vec6(direction),
            "rays_upward": bool(data.type == "SUN" and direction.z > 0.0),
            "location_m": vec6(ob.matrix_world.translation),
            "use_shadow": bool(data.use_shadow),
            "angle_deg": r6(math.degrees(data.angle)) if data.type == "SUN" else None,
            "size_m": r6(data.size) if hasattr(data, "size") else None,
            "hide_viewport": bool(ob.hide_viewport), "hide_render": bool(ob.hide_render),
        })
    bg = None
    if scene.world and scene.world.use_nodes:
        node = scene.world.node_tree.nodes.get("Background")
        if node:
            bg = {"colour": vec6(node.inputs["Color"].default_value[:3]),
                  "alpha": r6(node.inputs["Color"].default_value[3]),
                  "strength": r6(node.inputs["Strength"].default_value)}
    vs = scene.view_settings
    samples = None
    for attr in ("taa_render_samples", "samples"):
        if hasattr(scene.eevee, attr):
            samples = int(getattr(scene.eevee, attr))
            break
    coll_states = [{"name": c.name, "hide_viewport": bool(c.hide_viewport),
                    "hide_render": bool(c.hide_render)}
                   for c in bpy.data.collections]
    return {
        "render_engine": scene.render.engine,
        "resolution": [int(scene.render.resolution_x), int(scene.render.resolution_y)],
        "resolution_percentage": int(scene.render.resolution_percentage),
        "eevee_samples": samples,
        "film_transparent": bool(scene.render.film_transparent),
        "image_colour_mode": scene.render.image_settings.color_mode,
        "view_transform": vs.view_transform, "look": vs.look,
        "exposure": r6(vs.exposure), "gamma": r6(vs.gamma),
        "world": {"name": scene.world.name if scene.world else None,
                  "background": bg},
        "lights": sorted(lights, key=lambda d: d["name"]),
        "light_direction_sanity": {
            "sun_ray_convention": "Blender SUN shines along its local -Z; layout sun_direction is a vector from the set TOWARD the sun, so the light object must aim at -sun_direction.",
            "sun_rays_upward": [l["name"] for l in lights if l.get("rays_upward")],
            "expected_sun_ray_z_sign": "negative (downward illumination)",
            "sun_inverted": any(l.get("rays_upward") for l in lights),
        },
        "collection_visibility": coll_states,
        "expected_harness_state": {
            "source": "rebuild2/look/render_stills.py lines 168-181",
            "render_engine": "BLENDER_EEVEE", "resolution": [720, 1280],
            "view_transform": "AgX", "look": "AgX - Medium High Contrast",
            "exposure": 0.0, "gamma": 1.0, "eevee_samples": 16,
            "clip_start": 0.1, "clip_end": 1000.0, "film_transparent": False,
        },
    }


def placement_name(obj_name: str, names: list[str]) -> str | None:
    matches = [n for n in names if obj_name == n or obj_name.startswith(n + "__")]
    return max(matches, key=len) if matches else None


def mesh_objects() -> list:
    import bpy
    root = bpy.data.collections.get("COL_RealPolyFork_World")
    if root is None:
        raise RuntimeError("COL_RealPolyFork_World missing")
    out = []
    for col in root.children:
        out.extend(o for o in col.objects if o.type == "MESH" and len(o.data.vertices))
    return sorted(out, key=lambda o: o.name)


def material_audit(objects: list) -> dict:
    import bpy
    palette = bpy.data.materials.get("MAT_PolyFork_OnePalette")
    attr_name = None
    if palette and palette.use_nodes:
        for node in palette.node_tree.nodes:
            if node.bl_idname == "ShaderNodeAttribute":
                attr_name = getattr(node, "attribute_name", None)
                if not attr_name and len(node.inputs) > 1:
                    attr_name = node.inputs[1].default_value
    missing = []
    zero_colour = []
    present = []
    for ob in objects:
        mesh = ob.data
        slots = [m.name if m else None for m in mesh.materials]
        if attr_name and attr_name not in mesh.color_attributes:
            missing.append({"object": ob.name, "attribute": attr_name,
                            "available": [a.name for a in mesh.color_attributes],
                            "slots": slots})
        elif attr_name:
            attr = mesh.color_attributes[attr_name]
            vals = []
            for item in attr.data:
                c = item.color
                vals.append((float(c[0]), float(c[1]), float(c[2])))
                if len(vals) >= 512:
                    break
            if vals:
                means = tuple(sum(v[i] for v in vals) / len(vals) for i in range(3))
                if max(means) < 0.02:
                    zero_colour.append({"object": ob.name, "mean_colour": vec6(means)})
                else:
                    present.append({"object": ob.name, "mean_colour": vec6(means)})
    return {
        "palette_material": palette.name if palette else None,
        "palette_shader_attribute_name": attr_name,
        "palette_node_types": [n.bl_idname for n in palette.node_tree.nodes] if palette else [],
        "material_backface_culling": [{"name": m.name,
                                       "use_backface_culling": bool(m.use_backface_culling)}
                                      for m in bpy.data.materials],
        "objects_total": len(objects),
        "objects_missing_shader_attribute": len(missing),
        "missing_examples": missing[:8],
        "objects_with_near_zero_attribute": len(zero_colour),
        "zero_examples": zero_colour[:8],
        "objects_with_nonzero_attribute": len(present),
        "nonzero_examples": present[:5],
        "objects_without_material": [o.name for o in objects if not o.data.materials],
    }


def inside_closed_mesh(bvh, origin, max_bounces: int = 64) -> tuple[bool, int]:
    from mathutils import Vector
    direction = Vector((1.0, 0.0, 0.0))
    p = Vector(origin)
    count = 0
    for _ in range(max_bounces):
        hit = bvh.ray_cast(p, direction, 1000.0)
        if hit[0] is None:
            break
        count += 1
        p = hit[0] + direction * 1e-4
    return count % 2 == 1, count


def per_shot_audit(shot: dict, stage: dict, objects: list, placement_names: list[str],
                   state: dict, g2_lum: dict) -> dict:
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import render_stills

    scene = bpy.context.scene
    cam, dot = render_stills.make_camera(shot, scene)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    projection = cam.calc_matrix_camera(depsgraph, x=720, y=1280,
                                        scale_x=1.0, scale_y=1.0)
    view_projection = projection @ cam.matrix_world.inverted()
    cam_pos = cam.matrix_world.translation.copy()
    actor_stage = stage.get("actors", [])

    occupied = bytearray(GRID_X * GRID_Y)
    coverage_by_group = defaultdict(lambda: bytearray(GRID_X * GRID_Y))
    triangle_count = 0
    front_count = back_count = edge_count = 0
    front_area = back_area = edge_area = 0.0
    total_projected_area = 0.0
    depth_min = math.inf
    depth_max = -math.inf
    depth_sum = 0.0
    contributing_objects: set[str] = set()
    contributing_placements: set[str] = set()
    contributing_materials: set[str] = set()
    contributing_groups: Counter = Counter()
    top_triangles: list[dict] = []
    degenerate = 0

    bvh_cache: dict[str, object] = {}
    aabb_inside: list[dict] = []
    mesh_inside: list[dict] = []

    for ob in objects:
        mesh = ob.data
        placement = placement_name(ob.name, placement_names)
        group = ob.users_collection[0].name.replace("COL_RP_", "") if ob.users_collection else "?"
        world_co = [ob.matrix_world @ v.co for v in mesh.vertices]
        if not world_co:
            continue
        lo = Vector((min(v[i] for v in world_co) for i in range(3)))
        hi = Vector((max(v[i] for v in world_co) for i in range(3)))
        if all(lo[i] - 1e-3 <= cam_pos[i] <= hi[i] + 1e-3 for i in range(3)):
            aabb_inside.append({"object": ob.name, "placement": placement,
                                "bbox_min_m": vec6(lo), "bbox_max_m": vec6(hi)})
            if ob.name not in bvh_cache:
                bvh_cache[ob.name] = BVHTree.FromObject(ob, depsgraph)
            odd, crossings = inside_closed_mesh(bvh_cache[ob.name], cam_pos)
            mesh_inside.append({"object": ob.name, "placement": placement,
                                "ray_crossings": crossings,
                                "inside_closed_mesh": odd,
                                "caveat": "open meshes give even parity"})
        mesh.calc_loop_triangles()
        mw_normal = ob.matrix_world.to_3x3().inverted().transposed()
        for tri in mesh.loop_triangles:
            ia, ib, ic = tri.vertices
            p0, p1, p2 = world_co[ia], world_co[ib], world_co[ic]
            e1, e2 = p1 - p0, p2 - p0
            normal = e1.cross(e2)
            if normal.length < 1e-12:
                degenerate += 1
                continue
            normal.normalize()
            normal = (mw_normal @ normal).normalized()
            centroid = (p0 + p1 + p2) / 3.0
            view = centroid - cam_pos
            if view.length < 1e-9:
                continue
            dot_face = normal.dot(view.normalized())
            clip_verts = []
            for p in (p0, p1, p2):
                c = view_projection @ p.to_4d()
                clip_verts.append((float(c.x), float(c.y), float(c.z), float(c.w)))
            poly = clip_homogeneous(clip_verts)
            area = ndc_area(poly) / 4.0  # full NDC frame area is 4
            if area <= 1e-9:
                continue
            triangle_count += 1
            depths = [v[2] for v in poly]
            near, far = min(depths), max(depths)
            depth_min = min(depth_min, near)
            depth_max = max(depth_max, far)
            depth_sum += sum(depths) / len(depths)
            total_projected_area += area
            if dot_face < -1e-6:
                front_count += 1
                front_area += area
            elif dot_face > 1e-6:
                back_count += 1
                back_area += area
            else:
                edge_count += 1
                edge_area += area
            contributing_objects.add(ob.name)
            if placement:
                contributing_placements.add(placement)
            contributing_groups[group] += 1
            for mat in mesh.materials:
                if mat:
                    contributing_materials.add(mat.name)
            raster_cells(poly, occupied)
            raster_cells(poly, coverage_by_group[group])
            if area > 0.002:
                top_triangles.append({
                    "object": ob.name, "placement": placement, "group": group,
                    "materials": [m.name for m in mesh.materials if m],
                    "projected_area_fraction": r6(area),
                    "depth_near_m": r6(near), "depth_far_m": r6(far),
                    "face_dot_view": r6(dot_face),
                    "facing": "front" if dot_face < 0 else "back",
                })

    top_triangles.sort(key=lambda d: -d["projected_area_fraction"])
    # nearest depth band by count (the first 10% of in-frustum triangles)
    nearest_cut = max(1, triangle_count // 10)
    # ray-based occlusion probes
    ray_probes = []
    probe_targets = []
    for actor in actor_stage:
        for key in ("head_mid", "position_mid"):
            if key in actor:
                probe_targets.append((f"actor:{actor.get('id')}:{key}", actor[key]))
    probe_targets.append(("camera_look_at", shot["look_at"]))
    world_placements = json.loads(WORLD_JSON.read_text())["placements"]
    for p in world_placements:
        b = p["measured"]
        probe_targets.append((f"placement:{p['name']}",
                              [(b["world_bbox_min_m"][i] + b["world_bbox_max_m"][i]) / 2
                               for i in range(3)]))
    for label, target in probe_targets:
        target = Vector(target)
        direction = target - cam_pos
        distance = direction.length
        if distance < 1e-6:
            continue
        direction.normalize()
        hit = scene.ray_cast(depsgraph, cam_pos + direction * 1e-3, direction,
                             distance=distance * 1.05)
        if hit[0]:
            ob = hit[4]
            hit_dist = float((hit[1] - cam_pos).length)
            ray_probes.append({
                "target": label, "target_distance_m": r6(distance),
                "first_hit_object": ob.name if ob else None,
                "first_hit_placement": placement_name(ob.name, placement_names) if ob else None,
                "hit_distance_m": r6(hit_dist),
                "occludes_target": hit_dist + 0.05 < distance,
            })

    coverage_union = sum(occupied) / (GRID_X * GRID_Y)
    coverage_by_group_union = {
        g: round(sum(buf) / (GRID_X * GRID_Y), 6)
        for g, buf in sorted(coverage_by_group.items())
    }
    # project actor bbox evidence (build-only, matching staged actor extents)
    actor_projection = []
    for actor in actor_stage:
        height = float(actor.get("height_m", 1.3))
        base = Vector(actor["position_mid"])
        pixels = []
        for dz in (0.0, height):
            uv = world_to_camera_view(scene, cam, base + Vector((0.0, 0.0, dz)))
            pixels.append([r6(uv.x * 720), r6((1.0 - uv.y) * 1280)])
        actor_projection.append({"id": actor.get("id"), "pose": actor.get("pose"),
                                 "base_m": vec6(base), "height_m": r6(height),
                                 "pixel_foot_head": pixels,
                                 "in_frame": all(0 <= p[0] <= 720 and 0 <= p[1] <= 1280
                                                 for p in pixels)})

    solved = (Vector(shot["look_at"]) - Vector(shot["position"])).normalized()
    actual_forward = (cam.matrix_world.to_quaternion() @ Vector((0.0, 0.0, -1.0))).normalized()
    solved_dot = float(actual_forward.dot(solved))
    # Only an occluded actor matters here: placement-to-placement hits are normal
    # scene depth (near cover in front of far cover), not a visibility defect.
    cross_occlusions = [
        r for r in ray_probes if r["occludes_target"] and r["target"].startswith("actor:")
    ]
    suspects = []
    if aabb_inside or mesh_inside:
        suspects.append("camera inside set bbox/closed mesh")
    if cross_occlusions:
        suspects.append("cross-object occluder between camera and probe target")
    if triangle_count and back_count / triangle_count > 0.75:
        suspects.append(">75% in-frustum triangles back-facing")
    if coverage_union < 0.03:
        suspects.append("very low unique screen coverage")
    if top_triangles and top_triangles[0]["projected_area_fraction"] > 0.25 \
            and top_triangles[0]["facing"] == "back":
        suspects.append("largest nearest occluder back-facing")
    if state["light_direction_sanity"]["sun_inverted"]:
        suspects.append("SUN rays point upward (illumination away from set)")
    result = {
        "shot": int(shot["shot"]),
        "camera": {
            "position_m": vec6(shot["position"]),
            "look_at_m": vec6(shot["look_at"]),
            "forward_solved": vec6(solved),
            "forward_actual_blender": vec6(actual_forward),
            "dot_solved_actual": r6(solved_dot),
            "lens_mm": r6(shot["lens_mm"]),
            "roll_deg": r6(shot.get("roll", 0.0)),
            "clip_start_m": r6(cam.data.clip_start),
            "clip_end_m": r6(cam.data.clip_end),
            "sensor_width_mm": r6(cam.data.sensor_width),
        },
        "triangle_frustum": {
            "mesh_triangles_scene_total": sum(len(o.data.polygons) for o in objects),
            "triangles_in_frustum": triangle_count,
            "degenerate_triangles_skipped": degenerate,
            "contributing_objects": len(contributing_objects),
            "contributing_placements": len(contributing_placements),
            "contributing_groups": dict(contributing_groups),
            "placement_names": sorted(contributing_placements),
            "object_names": sorted(contributing_objects),
        },
        "screen_coverage": {
            "method": "homogeneous frustum clip + NDC area/4 (sum) and 90x160 grid (union)",
            "projected_area_fraction_sum": r6(total_projected_area),
            "unique_coverage_fraction": r6(coverage_union),
            "unique_coverage_by_group": coverage_by_group_union,
            "largest_triangles": top_triangles[:6],
        },
        "depth": {
            "near_m": r6(depth_min) if triangle_count else None,
            "far_m": r6(depth_max) if triangle_count else None,
            "mean_triangle_depth_m": r6(depth_sum / triangle_count) if triangle_count else None,
        },
        "normal_facing": {
            "front_facing_triangles": front_count,
            "back_facing_triangles": back_count,
            "edge_on_triangles": edge_count,
            "front_fraction": r6(front_count / triangle_count) if triangle_count else None,
            "back_fraction": r6(back_count / triangle_count) if triangle_count else None,
            "front_area_fraction": r6(front_area / total_projected_area) if total_projected_area else None,
            "back_area_fraction": r6(back_area / total_projected_area) if total_projected_area else None,
            "definition": "face normal dot (triangle centroid - camera); negative = front",
        },
        "material_slots": sorted(contributing_materials),
        "lights": state["lights"],
        "world": state["world"],
        "exposure": {"view_transform": state["view_transform"], "look": state["look"],
                     "exposure": state["exposure"], "gamma": state["gamma"],
                     "render_engine": state["render_engine"],
                     "samples": state["eevee_samples"],
                     "clip_start_m": r6(cam.data.clip_start),
                     "clip_end_m": r6(cam.data.clip_end)},
        "occlusion_suspects": {
            "flags": suspects,
            "camera_inside_bbox": aabb_inside,
            "camera_inside_closed_mesh": mesh_inside,
            "ray_probes": ray_probes,
            "ray_probe_count": len(ray_probes),
            "occluding_ray_count": sum(1 for r in ray_probes if r["occludes_target"]),
            "cross_object_occluding_ray_count": len(cross_occlusions),
            "cross_object_examples": cross_occlusions[:6],
            "sun_inverted": state["light_direction_sanity"]["sun_inverted"],
        },
        "actor_stage_projection": actor_projection,
        "g2_observed_evidence_only": g2_lum.get(int(shot["shot"]), {}),
    }
    cam_data = cam.data
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)
    return result


def hypotheses(shots: list[dict], mat: dict, state: dict) -> list[dict]:
    back_shots = [s["shot"] for s in shots if (s["normal_facing"]["back_fraction"] or 0) > 0.75]
    inside_shots = [s["shot"] for s in shots if s["occlusion_suspects"]["camera_inside_bbox"]
                    or s["occlusion_suspects"]["camera_inside_closed_mesh"]]
    cross_shots = [s["shot"] for s in shots
                   if s["occlusion_suspects"]["cross_object_occluding_ray_count"]]
    low_cov = [s["shot"] for s in shots if s["screen_coverage"]["unique_coverage_fraction"] < 0.03]
    no_colour = mat["objects_missing_shader_attribute"]
    nonzero = mat["objects_with_nonzero_attribute"]
    used_materials = {m for s in shots for m in s["material_slots"]}
    culling = [m for m in mat["material_backface_culling"]
               if m["use_backface_culling"] and m["name"] in used_materials]
    harness = state["expected_harness_state"]
    mismatches = []
    for key in ("render_engine", "view_transform", "look", "exposure", "gamma", "eevee_samples"):
        if state.get(key) != harness[key]:
            mismatches.append({"field": key, "actual": state.get(key), "expected": harness[key]})
    sun = state["light_direction_sanity"]
    world_strength = state["world"]["background"]["strength"]
    return [
        {"hypothesis": "SUN illumination inverted (light rays point away from set)",
         "evidence": {"sun_rays_upward": sun["sun_rays_upward"],
                      "sun_inverted": sun["sun_inverted"],
                      "sun_ray_convention": sun["sun_ray_convention"],
                      "affects_shots": [s["shot"] for s in shots]},
         "supported": sun["sun_inverted"]},
        {"hypothesis": "ambient/world contribution too dim to rescue inverted sun",
         "evidence": {"world_colour": state["world"]["background"]["colour"],
                      "world_strength": world_strength,
                      "lights": [{"name": l["name"], "energy": l["energy"],
                                  "direction": l["direction"]} for l in state["lights"]]},
         "supported": world_strength < 0.3 and sun["sun_inverted"]},
        {"hypothesis": "backface culling / inverted normals",
         "evidence": {"shots_back_fraction_gt_75pct": back_shots,
                      "scene_triangle_back_fractions": [s["normal_facing"]["back_fraction"]
                                                         for s in shots],
                      "scene_back_area_fractions": [s["normal_facing"]["back_area_fraction"]
                                                     for s in shots],
                      "materials_with_backface_culling": culling,
                      "note": ("~50/50 front/back is expected for closed solids seen from "
                               "outside; it is not evidence of inverted normals.")},
         "supported": bool(back_shots or culling)},
        {"hypothesis": "occluding wall interiors (camera inside or behind geometry)",
         "evidence": {"camera_inside_bbox_or_mesh_shots": inside_shots,
                      "cross_object_occluder_shots": cross_shots,
                      "all_nearer_hit_shots": [s["shot"] for s in shots
                                               if s["occlusion_suspects"]["occluding_ray_count"]],
                      "note": ("Most nearer hits are the same placement's own front surface "
                               "before its bbox centre, not a true occluder."),
                      "low_unique_coverage_shots": low_cov},
         "supported": bool(inside_shots or cross_shots)},
        {"hypothesis": "shader / vertex-colour darkness",
         "evidence": {"palette_attribute": mat["palette_shader_attribute_name"],
                      "objects_missing_attribute": no_colour,
                      "objects_with_nonzero_attribute": nonzero,
                      "objects_with_near_zero_attribute": mat["objects_with_near_zero_attribute"]},
         "supported": no_colour > 0 or nonzero == 0},
        {"hypothesis": "render-state mismatch vs g2 still harness",
         "evidence": {"builder_default_mismatches": mismatches,
                      "harness_overrides_these_before_render": True,
                      "harness": harness,
                      "note": ("render_stills.py sets look/samples/clip explicitly before "
                               "each still, so builder defaults do not reach the g2 stills.")},
         "supported": False},
    ]


def main() -> int:
    import bpy
    started = time.monotonic()
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    inputs = sha_inputs()
    if inputs["rebuild2/visual_contract.json:canonical_sha256"] != \
            "7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd":
        raise RuntimeError("frozen g2 contract changed; refusing to audit")
    g2_lum = parse_g2_median_lum()
    print("AUDIT_START", json.dumps({"inputs": len(inputs), "g2_rows": len(g2_lum)}), flush=True)

    import build_real_set
    bundle, raw_layout = build_real_set.load_inputs()
    world = build_real_set.build_world(bundle["by_id"], json.loads(LAYOUT.read_text()), {
        "layout_sha256": inputs[str(LAYOUT.relative_to(WORKTREE))],
        "manifest_sha256": bundle["manifest_sha256"],
        "manifest_assets": bundle["manifest"]["assets"],
    })
    print("AUDIT_SET_BUILT", json.dumps(world["scene"]), flush=True)
    glbs = glb_import_audit(bundle["by_id"], world)
    print("AUDIT_GLBS", json.dumps({k: v["import_ok"] for k, v in glbs.items()}), flush=True)
    state = scene_state()
    objects = mesh_objects()
    placement_names = [p["name"] for p in world["placements"]]
    mats = material_audit(objects)
    shots_doc = json.loads(SHOTS.read_text())
    staging_doc = json.loads(STAGING.read_text())
    by_shot = {int(s["shot"]): s for s in shots_doc["shots"]}
    staged = {int(s["shot"]): s for s in staging_doc["shots"]}
    rows = []
    for shot_id in sorted(by_shot):
        row = per_shot_audit(by_shot[shot_id], staged.get(shot_id, {}), objects,
                             placement_names, state, g2_lum)
        rows.append(row)
        print("AUDIT_SHOT", json.dumps({"shot": shot_id,
              "triangles": row["triangle_frustum"]["triangles_in_frustum"],
              "coverage": row["screen_coverage"]["unique_coverage_fraction"],
              "back": row["normal_facing"]["back_fraction"],
              "suspects": row["occlusion_suspects"]["flags"]}), flush=True)

    hyps = hypotheses(rows, mats, state)
    def evidence_shot_count(h: dict) -> int:
        e = h["evidence"]
        for key in ("affects_shots", "cross_object_occluder_shots",
                    "camera_inside_bbox_or_mesh_shots", "shots_back_fraction_gt_75pct"):
            if key in e:
                return len(e[key])
        if h["hypothesis"].startswith("ambient"):
            return len(rows) if h["supported"] else 0
        return 0

    ranked = sorted(
        [{"cause": h["hypothesis"], "supported_shots": evidence_shot_count(h),
          "supported": h["supported"]} for h in hyps],
        key=lambda d: -d["supported_shots"])

    evidence = {
        "schema": "bunker-rebuild/g3-build-only-audit@1",
        "task": "t17",
        "generated_by": str(HERE / "audit_build.py"),
        "method": ("build_real_set.build_world + direct GLB re-import inspection + "
                   "render_stills.make_camera + homogeneous triangle frustum clip; "
                   "no bpy.ops.render call, no image file opened"),
        "no_render_calls": True,
        "no_reference_frames_as_render_input": True,
        "blender_version": bpy.app.version_string,
        "elapsed_s": r6(time.monotonic() - started),
        "inputs_sha256": inputs,
        "g2_still_median_luminance_evidence_only": g2_lum,
        "g2_still_evidence_note": ("Median luminance values are transcribed from "
                                  "rebuild2/look/VERDICT.md, not read from pixels and "
                                  "never used as render inputs."),
        "frozen_contract_check": {
            "raw_sha256": inputs[str(CONTRACT.relative_to(WORKTREE))],
            "canonical_sha256": inputs["rebuild2/visual_contract.json:canonical_sha256"],
            "canonical_matches_frozen": True,
        },
        "world": {"placement_count": world["placement_count"],
                  "scene": world["scene"], "world_bounds": world["world_bounds"],
                  "world_json_sha256": inputs[str(WORLD_JSON.relative_to(WORKTREE))]},
        "glb_imports": glbs,
        "material_audit": mats,
        "scene_state": state,
        "shots": rows,
        "t8_hypotheses": hyps,
        "ranked_root_causes": ranked,
        "assessment": {
            "all_14_shots_present": len(rows) == 14,
            "min_camera_dot": min(s["camera"]["dot_solved_actual"] for s in rows),
            "sun_inverted": state["light_direction_sanity"]["sun_inverted"],
            "cross_object_occluder_shots": [s["shot"] for s in rows
                                           if s["occlusion_suspects"]["cross_object_occluding_ray_count"]],
            "worst_coverage_shots": [s["shot"] for s in sorted(
                rows, key=lambda s: s["screen_coverage"]["unique_coverage_fraction"])[:5]],
            "most_backfacing_shots": [s["shot"] for s in sorted(
                rows, key=lambda s: -(s["normal_facing"]["back_fraction"] or 0))[:5]],
            "stop_rule": "build-only; no still or render was produced by this task",
        },
    }
    json_path = EVIDENCE / "build_audit.json"
    json_path.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")

    lines = [
        "# g3 T2 — build-only audit (no renders)",
        "",
        "Replayed all 14 `rebuild2/camera/shots2.json` cameras against the real PolyFork set "
        "built by `rebuild2/scene/build_real_set.py`. No `bpy.ops.render` call and no image "
        "file was opened. g2 median luminance is quoted from `rebuild2/look/VERDICT.md` "
        "as evidence only.",
        "",
        f"- Blender: `{bpy.app.version_string}`; elapsed `{evidence['elapsed_s']} s`",
        f"- Contract canonical SHA-256: `{evidence['frozen_contract_check']['canonical_sha256']}` (unchanged)",
        f"- Scene triangles: `{world['scene']['triangle_count']}`; placements `{world['placement_count']}`; mesh objects `{len(objects)}`",
        "",
        "## Per-shot rows",
        "",
        "| shot | camera pos | lens/roll | dot(solved,actual) | tris in frustum | coverage(union/sum) | depth near–far m | front/back % | placements/objects | mats | occlusion flags | g2 median lum (evidence only) |",
        "|---:|---|---|---:|---:|---:|---|---|---:|---|---|---:|",
    ]
    for s in rows:
        f = s["normal_facing"]
        cov = s["screen_coverage"]
        dep = s["depth"]
        lines.append(
            f"| {s['shot']} | `{s['camera']['position_m']}` | {s['camera']['lens_mm']} / {s['camera']['roll_deg']} | "
            f"{s['camera']['dot_solved_actual']:.6f} | {s['triangle_frustum']['triangles_in_frustum']} | "
            f"{cov['unique_coverage_fraction']:.3f} / {cov['projected_area_fraction_sum']:.3f} | "
            f"{dep['near_m']}–{dep['far_m']} | "
            f"{(f['front_fraction'] or 0)*100:.1f}/{(f['back_fraction'] or 0)*100:.1f} | "
            f"{s['triangle_frustum']['contributing_placements']}/{s['triangle_frustum']['contributing_objects']} | "
            f"{len(s['material_slots'])} | {', '.join(s['occlusion_suspects']['flags']) or 'none'} | "
            f"{s['g2_observed_evidence_only'].get('median_luminance', 'n/a')} |")
    lines += ["", "## GLB import / visibility / scale / material", "",
              "| source GLB | imported meshes | tris (manifest) | bbox scale ratios | materials | vertex colours | hidden | placed clones |",
              "|---|---:|---:|---|---|---|---:|---:|"]
    for aid, g in glbs.items():
        lines.append(f"| `{g['file']}` | {g['imported_meshes']} | {g['imported_triangles']} "
                     f"({g['manifest_triangles']}) | `{g['bbox_scale_ratio']}` scale_ok={g['scale_ok']} | "
                     f"{', '.join(g['material_slots']) or 'none'} | {', '.join(g['vertex_colour_attributes']) or 'none'} | "
                     f"{len(g['hidden_objects'])} | {g['placed_clone_count']} |")
    lines += ["", "## Scene state", "",
              f"- Engine `{state['render_engine']}`, `{state['resolution']}`, samples `{state['eevee_samples']}`, "
              f"view `{state['view_transform']}` / `{state['look']}`, exposure `{state['exposure']}`, gamma `{state['gamma']}`.",
              f"- World `{state['world']['name']}`: colour `{state['world']['background']['colour']}`, "
              f"strength `{state['world']['background']['strength']}`.",
              "- Lights: " + "; ".join(
                  f"{l['name']} {l['type']} energy={l['energy']} shadow={l['use_shadow']} dir={l['direction']}"
                  for l in state["lights"]),
              f"- SUN direction sanity: inverted={state['light_direction_sanity']['sun_inverted']}, "
              f"rays_upward={state['light_direction_sanity']['sun_rays_upward']} "
              f"({state['light_direction_sanity']['sun_ray_convention']})",
              "",
              "## t8 hypothesis tests", ""]
    for h in hyps:
        lines.append(f"- **{'SUPPORTED' if h['supported'] else 'NOT SUPPORTED'}** — {h['hypothesis']}: "
                     f"`{json.dumps(h['evidence'], sort_keys=True)}`")
    lines += ["", "## Ranked root causes", ""]
    for i, r in enumerate(ranked, 1):
        lines.append(f"{i}. {r['cause']} — evidence shots {r['supported_shots']}/14 (supported={r['supported']})")
    lines += ["", "## Input SHA-256", ""]
    for name, digest in sorted(inputs.items()):
        lines.append(f"- `{name}` — `{digest}`")
    lines += ["", f"- `rebuild3/audit/evidence/build_audit.json` — `{sha256(json_path)}`",
              "",
              "Full machine-readable per-shot ray probes, normals, lights and state hashes are in "
              "`evidence/build_audit.json`; `evidence/sha256_manifest.json` lists every input/output hash.",
              ""]
    md_path = EVIDENCE / "build_audit.md"
    md_path.write_text("\n".join(lines))
    print("AUDIT_DONE", json.dumps({"json": str(json_path), "md": str(md_path),
          "json_sha256": sha256(json_path), "elapsed_s": evidence["elapsed_s"]}), flush=True)
    return 0 if len(rows) == 14 else 2


if __name__ == "__main__":
    raise SystemExit(main())
