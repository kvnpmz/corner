"""t8 INDEPENDENT, BUILD-ONLY audit probe. No bpy.ops.render, no images, no fixes.

Rebuilds exactly what t6's look_scene.build_scene() built for each still frame and
records: (A) projected built landmarks, (B) scene-assembly/visibility, (C) lights
and world, (D) material node trees. Writes only JSON evidence under audit_evidence/.

Run: /usr/sbin/blender -b --python camera/audit_probe.py
"""
from __future__ import annotations

import importlib.util
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

REBUILD = Path(__file__).resolve().parents[1]
SCENE = REBUILD / "scene"
CAMERA = REBUILD / "camera"
for p in (SCENE, CAMERA):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import bunker_set  # noqa: E402
import layout_schema  # noqa: E402
import solve  # noqa: E402

OUT = CAMERA / "audit_evidence"
OUT.mkdir(exist_ok=True)
LAYOUT = layout_schema.load_layout()
SETTINGS = json.loads((REBUILD / "render/renderer.json").read_text())["settings"]
SHOTS = json.loads((CAMERA / "shots.json").read_text())["shots"]
BLOCKING = json.loads((SCENE / "blocking.json").read_text())["shots"]
# Exact frames of the one t6 still pass (look/stills_v3/frames.json), in shot order.
STILL_FRAMES = json.loads((REBUILD / "look/stills_v3/frames.json").read_text())["done"]
FRAME_BY_SHOT = {int(f): i + 1 for i, f in enumerate(sorted(STILL_FRAMES))}

spec = importlib.util.spec_from_file_location("t6_look_scene", REBUILD / "look/look_scene.py")
look = importlib.util.module_from_spec(spec)
spec.loader.exec_module(look)

# Categories of genuinely built geometry whose vertices are the audit landmarks.
LANDMARK_NAMES = {
    "stair_tread_00": "stair_tread_low",
    "stair_tread_06": "stair_tread_mid",
    "stair_tread_11": "stair_tread_high",
    "stair_nosing_00": "stair_nosing_low",
    "lower_landing_nosing": "lower_landing_edge",
    "upper_landing_nosing": "upper_landing_edge",
    "door_frame_jamb_south": "doorway_jamb_south",
    "door_frame_jamb_north": "doorway_jamb_north",
    "door_frame_lintel": "doorway_lintel",
    "parapet_coping_front": "parapet_top_front",
    "parapet_coping_back": "parapet_top_back",
    "cover_06_cap": "cover_06_cap",
    "cover_08_cap": "cover_08_cap",
    "cover_10_cap": "cover_10_cap",
    "cover_12_cap": "cover_12_cap",
}


def node_colour(node):
    ramp = node.color_ramp
    return [[round(float(v), 4) for v in e.color] for e in ramp.elements]


def material_audit():
    out = {}
    for name, mat in bpy.data.materials.items():
        if not name.startswith("MAT_"):
            continue
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        linked = None
        if bsdf is not None:
            link = next((l for l in mat.node_tree.links
                         if l.to_node == bsdf and l.to_socket.name == "Base Color"), None)
            if link is not None:
                linked = {"from_node": link.from_node.name, "from_type": link.from_node.type}
                if link.from_node.type == "VALTORGB":
                    linked["ramp_colours"] = node_colour(link.from_node)
        out[name] = {
            "use_nodes": bool(mat.use_nodes),
            "node_types": dict(Counter(n.type for n in mat.node_tree.nodes)),
            "diffuse_colour": [round(float(v), 4) for v in mat.diffuse_color],
            "bsdf_base_default": ([round(float(v), 4) for v in bsdf.inputs["Base Color"].default_value]
                                  if bsdf else None),
            "bsdf_base_source": linked,
            "ramp_colours": {n.name: node_colour(n) for n in mat.node_tree.nodes
                             if n.type == "VALTORGB" and "Albedo" in n.name},
        }
    return out


def collection_audit():
    scene = bpy.context.scene
    vl = bpy.context.view_layer
    layer_names = set()
    def walk(lc):
        layer_names.add(lc.name)
        for child in lc.children:
            walk(child)
    walk(vl.layer_collection)
    rows = []
    for coll in bpy.data.collections:
        rows.append({"name": coll.name,
                     "in_scene_children": coll.name in [c.name for c in scene.collection.children],
                     "in_view_layer": coll.name in layer_names,
                     "hide_viewport": bool(coll.hide_viewport),
                     "hide_render": bool(coll.hide_render),
                     "objects": len(coll.objects)})
    return rows


def audit_shot(shot: int, frame: int):
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = 720, 1280
    scene.render.resolution_percentage = 100
    report = look.build_scene(LAYOUT, frame, SETTINGS)
    assert int(report["shot"]) == shot, (frame, shot, report["shot"])
    # Blender depsgraph must be flushed, or matrix_world is stale across rebuilds.
    bpy.context.view_layer.update()
    cam = scene.camera
    assert cam is not None and cam.name == f"CAM_Shot_{shot:02d}"
    solved_fwd = solve.quat_to_matrix(next(c for c in SHOTS if int(c["shot"]) == shot)["quaternion"])[:, 2]
    actual_fwd = -(cam.matrix_world.to_3x3() @ Vector((0.0, 0.0, 1.0)))
    orientation = {
        "solved_forward_from_shots_json_quaternion": [round(float(v), 5) for v in solved_fwd],
        "actual_blender_forward_local_minus_z": [round(float(v), 5) for v in actual_fwd],
        "dot_solved_vs_actual": round(float(Vector(solved_fwd).dot(actual_fwd)), 6),
    }

    # (B) Scene assembly: set built, linked and visible in this exact build.
    counts = Counter()
    hidden = Counter()
    visible = Counter()
    set_objects = 0
    for ob in bpy.data.objects:
        group = ob.get("set_group")
        if group:
            set_objects += 1
            counts[f"group:{group}"] += 1
        for prefix in ("stair_", "lower_landing_", "upper_landing_", "cover_", "door_",
                       "parapet_", "roof_", "wall_", "courtyard_", "MAT_"):
            if ob.name.startswith(prefix):
                counts[f"prefix:{prefix}"] += 1
        if ob.hide_render or ob.hide_viewport or ob.hide_get():
            hidden["render_or_viewport_hidden"] += 1
        if ob.visible_get(view_layer=bpy.context.view_layer):
            visible["visible_get"] += 1
        else:
            visible["NOT_visible_get"] += 1

    # (A) Project built landmark vertices through the ACTUAL bpy camera.
    landmarks = {}
    spec_objects = {o["name"]: o for o in bunker_set.scene_spec(LAYOUT)["objects"]}
    for obj_name, label in LANDMARK_NAMES.items():
        o = spec_objects.get(obj_name)
        if o is None:
            landmarks[label] = {"error": "name not in built spec"}
            continue
        pts = [Vector(v) for v in bunker_set.vertices(o)]
        rows = []
        for p in pts:
            uvz = world_to_camera_view(scene, cam, p)
            rows.append({"px": [round(uvz.x * 720, 1), round((1.0 - uvz.y) * 1280, 1)],
                         "depth_m": round(float(uvz.z), 3),
                         "in_frame": 0.0 <= uvz.x <= 1.0 and 0.0 <= uvz.y <= 1.0
                                     and cam.data.clip_start <= uvz.z <= cam.data.clip_end})
        inside = [r for r in rows if r["in_frame"]]
        xy_only = [r for r in rows if 0.0 <= r["px"][0] <= 720 and 0.0 <= r["px"][1] <= 1280]
        behind = [r for r in rows if r["depth_m"] < 0.0]
        landmarks[label] = {
            "object": obj_name,
            "vertices": len(rows),
            "in_frame": len(inside),
            "in_frame_ignoring_depth": len(xy_only),
            "behind_actual_camera": len(behind),
            "depth_range_m": ([min(r["depth_m"] for r in inside), max(r["depth_m"] for r in inside)]
                              if inside else None),
            "sample_px": inside[0]["px"] if inside else None,
            "sample_depth_m": inside[0]["depth_m"] if inside else None,
            "all_vertices_sample_px": rows[0]["px"],
            "all_vertices_sample_depth_m": rows[0]["depth_m"],
        }

    # Whole-set projection: solver convention vs actual Blender camera convention.
    solved_cam = next(c for c in SHOTS if int(c["shot"]) == shot)
    sfwd, sright, sup = solve.camera_basis(solved_cam)
    spos = __import__("numpy").asarray(solved_cam["position"], float)
    focal = float(solved_cam["focal_px"])
    intended_in = 0
    actual_in = 0
    actual_front = 0
    for o in spec_objects.values():
        for v in bunker_set.vertices(o):
            p = Vector(v)
            d = p - Vector(tuple(spos))
            z_i = float(Vector(d).dot(Vector(sfwd)))
            if z_i > 0:
                x_i = focal * float(Vector(d).dot(Vector(sright))) / z_i + 360.0
                y_i = 640.0 - focal * float(Vector(d).dot(Vector(sup))) / z_i
                if 0 <= x_i <= 720 and 0 <= y_i <= 1280:
                    intended_in += 1
            uvz = world_to_camera_view(scene, cam, p)
            if uvz.z > 0:
                actual_front += 1
                if 0 <= uvz.x <= 1 and 0 <= uvz.y <= 1:
                    actual_in += 1
    projection_summary = {
        "total_set_vertices": sum(len(bunker_set.vertices(o)) for o in spec_objects.values()),
        "solver_convention_in_frame": intended_in,
        "actual_blender_camera_in_front": actual_front,
        "actual_blender_camera_in_frame": actual_in,
    }

    # (C) Lights and world at render time.
    lights = []
    for ob in bpy.data.objects:
        if ob.type != "LIGHT":
            continue
        d = ob.data
        lights.append({
            "name": ob.name, "type": d.type,
            "energy": round(float(d.energy), 4),
            "angle_deg": round(math.degrees(float(d.angle)), 4) if d.type == "SUN" else None,
            "colour": [round(float(v), 4) for v in d.color],
            "use_shadow": bool(d.use_shadow),
            "hide_render": bool(ob.hide_render), "hide_viewport": bool(ob.hide_viewport),
            "visible_get": bool(ob.visible_get(view_layer=bpy.context.view_layer)),
            "in_view_layer": bpy.context.view_layer.objects.get(ob.name) is not None,
        })
    world = scene.world
    bg = world.node_tree.nodes.get("Background") if world and world.use_nodes else None
    world_row = {
        "name": world.name if world else None,
        "use_nodes": bool(world.use_nodes) if world else None,
        "background_colour": ([round(float(v), 4) for v in bg.inputs["Color"].default_value]
                              if bg else None),
        "background_strength": (round(float(bg.inputs["Strength"].default_value), 4)
                                if bg else None),
    }
    view = scene.view_settings
    view_row = {"view_transform": view.view_transform, "look": view.look,
                "exposure": round(float(view.exposure), 4), "gamma": round(float(view.gamma), 4),
                "film_transparent": bool(scene.render.film_transparent)}
    cam_row = {"name": cam.name, "position": [round(float(v), 4) for v in cam.location],
               "euler_xyz": [round(float(v), 5) for v in cam.rotation_euler],
               "lens_mm": round(float(cam.data.lens), 4),
               "clip_start": round(float(cam.data.clip_start), 4),
               "clip_end": round(float(cam.data.clip_end), 4),
               "sensor_fit": cam.data.sensor_fit, "sensor_width_mm": round(float(cam.data.sensor_width), 4)}

    return {
        "shot": shot, "frame": frame,
        "build_report": {k: v for k, v in report.items() if k in
                         ("object_count", "vertex_count", "material_nodes_per_material", "digest")},
        "assembly": {"object_total": len(bpy.data.objects), "set_objects_tagged": set_objects,
                     "counts": dict(sorted(counts.items())),
                     "hidden": dict(hidden), "visibility": dict(visible),
                     "collections": collection_audit(),
                     "scene_custom_props": {k: str(scene[k]) for k in scene.keys()
                                            if k.startswith("bunker_set") or k.startswith("look_")}},
        "landmarks": landmarks,
        "projection_summary": projection_summary,
        "orientation": orientation,
        "lighting": {"lights": lights, "world": world_row, "view": view_row},
        "camera": cam_row,
        "materials": material_audit(),
    }


def main():
    rows = []
    for frame, shot in sorted(FRAME_BY_SHOT.items()):
        rows.append(audit_shot(shot, frame))
        print(f"built shot {shot:02d} frame {frame}: set_objects={rows[-1]['assembly']['set_objects_tagged']}", flush=True)
    (OUT / "build_probe.json").write_text(json.dumps({
        "method": "build-only: look_scene.build_scene for each frozen still frame; no render, no image read",
        "blender_version": bpy.app.version_string,
        "engine_in_settings": SETTINGS.get("name"),
        "shots": rows,
    }, indent=2, sort_keys=True) + "\n")
    print("WROTE", OUT / "build_probe.json", flush=True)


if __name__ == "__main__":
    main()
