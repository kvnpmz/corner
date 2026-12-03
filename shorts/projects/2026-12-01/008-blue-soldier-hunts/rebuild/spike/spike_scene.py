"""Bounded renderer-spike scene. Code-generated geometry only; no reference pixels.

Run via Blender 5.0 headless with SPIKE_CONFIG=<json path>. The config supplies
engine, output dir, layout path and the view names to render (5 max per engine).
"""
from __future__ import annotations

import json
import math
import os
import resource
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

CFG = Path(os.environ["SPIKE_CONFIG"])
cfg = json.loads(CFG.read_text())
sys.path.insert(0, str(Path(cfg["layout_schema"])))
from layout_schema import anchor, load_layout  # noqa: E402
import actor_consumer  # noqa: E402
import camera_consumer  # noqa: E402
import set_consumer  # noqa: E402

layout = load_layout(Path(cfg["layout"]), check_sources=False)

# Views are fixed camera placements (metres) plus a look-at target, chosen to
# exercise the five reference environments named in the task.
VIEWS = {
    "stairs_closeup": ((0.0, -2.0, 1.6), (0.0, 1.4, 2.0)),
    "courtyard": ((3.6, -4.4, 2.8), (0.0, -1.0, 1.2)),
    "roof": ((4.2, 1.0, 7.0), (0.0, 2.4, 4.0)),
    "doorway": ((1.6, -3.0, 1.3), (0.0, -0.9, 1.0)),
    "actor": ((0.0, -3.2, 1.7), (0.0, 0.2, 1.1)),
}


def mat(name, rgb, roughness):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return m


MATS = {
    "tan": mat("rebuild_tan", (0.53, 0.43, 0.29), 0.83),
    "white": mat("rebuild_white", (0.78, 0.76, 0.69), 0.74),
    "grey": mat("rebuild_grey", (0.31, 0.31, 0.30), 0.9),
    "blue": mat("rebuild_blue", (0.09, 0.25, 0.72), 0.48),
    "red": mat("rebuild_red", (0.62, 0.13, 0.10), 0.5),
    "lattice": mat("rebuild_lattice", (0.02, 0.09, 0.28), 1.0),
}


def box(name, center, size, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    ob = bpy.context.object
    ob.name = name
    ob.dimensions = size
    ob.data.materials.append(MATS[material])
    return ob


def build_set():
    for b in set_consumer.stair_boxes(layout):
        box(b["name"], b["center"], b["size"], "white")
    for b in set_consumer.landings(layout):
        box(b["name"], b["center"], b["size"], "tan")
    for b in set_consumer.cover_boxes(layout):
        box(b["name"], b["center"], b["size"], "grey")
    walls = anchor(layout, "walls.thickness")
    height = anchor(layout, "walls.height")
    length = anchor(layout, "walls.length")
    xr = anchor(layout, "courtyard.x_range")
    box("wall_left", [xr[0] - walls / 2, -length / 2, height / 2], [walls, length, height], "tan")
    box("wall_right", [xr[1] + walls / 2, -length / 2, height / 2], [walls, length, height], "tan")
    alc = set_consumer.alcove(layout)
    box("doorway_lintel", [xr[1], -length / 3, height / 2 + alc["opening"][1] / 2],
        [walls * 2, alc["opening"][0] + walls, alc["lintel"]], "grey")
    box("doorway_jamb_l", [xr[1] - alc["opening"][0] / 2, -length / 3, alc["opening"][1] / 2],
        [walls / 2, alc["recess_depth"], alc["opening"][1]], "grey")
    box("doorway_jamb_r", [xr[1] + alc["opening"][0] / 2, -length / 3, alc["opening"][1] / 2],
        [walls / 2, alc["recess_depth"], alc["opening"][1]], "grey")
    roof = anchor(layout, "parapet_and_roof.roof_height")
    parapet = anchor(layout, "parapet_and_roof.parapet_height")
    coping = anchor(layout, "parapet_and_roof.coping_thickness")
    box("roof_slab", [0, anchor(layout, "upper_landing.y_start"), roof],
        [anchor(layout, "upper_landing.width_m"), anchor(layout, "courtyard.depth_m") / 2,
         anchor(layout, "parapet_and_roof.roof_thickness")], "tan")
    for side, x in (("l", xr[0]), ("r", xr[1])):
        box(f"parapet_{side}", [x, anchor(layout, "upper_landing.y_start"), roof + parapet / 2],
            [walls / 2, length / 2, parapet], "white")
        box(f"coping_{side}", [x, anchor(layout, "upper_landing.y_start"), roof + parapet + coping / 2],
            [walls, length / 2 + coping, coping], "white")
    spec = actor_consumer.actor_spec(layout)
    box("actor_blue", [0, 0.1, spec["scale"] / 2],
        [spec["scale"] / 3, spec["scale"] / 4, spec["scale"]], "blue")
    box("actor_red", [xr[1] - walls * 2, -length / 3, spec["scale"] / 2],
        [spec["scale"] / 3, spec["scale"] / 4, spec["scale"]], "red")

    grid = set_consumer.sky_grid(layout)
    ztop = grid["plane_z"] + anchor(layout, "walls.height") / 2
    zbot = grid["plane_z"] - anchor(layout, "walls.height") / 2
    extent = grid["extent"][0]
    for i in range(-6, 7):
        x = i * grid["step"]
        curve = bpy.data.curves.new(f"grid_v_{i}", "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = grid["step"] / 200
        spline = curve.splines.new("POLY")
        spline.points.add(1)
        spline.points[0].co = (x, grid["plane_y"], zbot, 1)
        spline.points[1].co = (x, grid["plane_y"], ztop, 1)
        ob = bpy.data.objects.new(f"grid_v_{i}", curve)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(MATS["lattice"])
    for j in range(-4, 5):
        z = grid["plane_z"] + j * grid["step"]
        curve = bpy.data.curves.new(f"grid_h_{j}", "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = grid["step"] / 200
        spline = curve.splines.new("POLY")
        spline.points.add(1)
        spline.points[0].co = (-extent, grid["plane_y"], z, 1)
        spline.points[1].co = (extent, grid["plane_y"], z, 1)
        ob = bpy.data.objects.new(f"grid_h_{j}", curve)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(MATS["lattice"])

    sun = bpy.data.lights.new("sun_hard", "SUN")
    sun.energy = 3.0
    sun.angle = math.radians(0.8)
    v = set_consumer.sun_vector(layout)
    sun_obj = bpy.data.objects.new("sun_hard", sun)
    bpy.context.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = Vector(v).to_track_quat("-Z", "Y").to_euler()
    world = bpy.data.worlds.new("spike_world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.04, 0.08, 0.22, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
    bpy.context.scene.world = world


def camera_at(position, target):
    cam = bpy.data.cameras.new("spike_camera")
    cam.lens = anchor(layout, "source_facts.focal_px") * 36.0 / anchor(layout, "frame.width")
    cam.sensor_width = 36.0
    ob = bpy.data.objects.new("spike_camera", cam)
    bpy.context.collection.objects.link(ob)
    ob.location = position
    ob.rotation_euler = (Vector(target) - Vector(position)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = ob


def main():
    scene = bpy.context.scene
    scene.render.engine = cfg["engine"]
    scene.render.resolution_x = int(anchor(layout, "frame.width"))
    scene.render.resolution_y = int(anchor(layout, "frame.height"))
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    if cfg["engine"] == "CYCLES":
        scene.cycles.device = "CPU"
        scene.cycles.samples = int(cfg["samples"])
        scene.cycles.use_denoising = True
        scene.cycles.denoiser = "OPENIMAGEDENOISE"  # Blender 5.0 enum name for OIDN
        scene.render.threads_mode = "FIXED"
        scene.render.threads = int(cfg["threads"])
    else:
        scene.render.threads_mode = "FIXED"
        scene.render.threads = int(cfg["threads"])
        scene.eevee.taa_render_samples = int(cfg["samples"])
    build_set()
    records = []
    out = Path(cfg["out_dir"])
    out.mkdir(parents=True, exist_ok=True)
    for i, view in enumerate(cfg["views"], 1):
        position, target = VIEWS[view]
        camera_at(position, target)
        scene.render.filepath = str(out / f"f_{i:05d}.png")
        t0 = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        secs = time.perf_counter() - t0
        records.append({"view": view, "frame": i, "seconds": round(secs, 3),
                        "png": scene.render.filepath,
                        "exit_code": 0,
                        "peak_rss_kb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
        print(f"SPIKE_FRAME {view} {secs:.3f}s", flush=True)
    (out / "timings.json").write_text(json.dumps({"engine": cfg["engine"], "settings": cfg,
                                                   "frames": records}, indent=2) + "\n")


if __name__ == "__main__":
    main()
