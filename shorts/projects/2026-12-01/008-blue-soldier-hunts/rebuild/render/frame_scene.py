"""Fallback chunk scene module: geometry built from the shared layout contract.

Production set/actor/camera modules (t3/t4/t5) should provide the same
`build_scene(layout, frame, settings)` entry point and be passed via
--scene-module. There are no reference-image reads here.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scene"))
from layout_schema import anchor  # noqa: E402
import actor_consumer  # noqa: E402
import camera_consumer  # noqa: E402
import set_consumer  # noqa: E402


def material(name, rgb, roughness):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.0)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = roughness
    return m


MAT = {
    "tan": material("rebuild_tan", (0.53, 0.43, 0.29), 0.83),
    "white": material("rebuild_white", (0.78, 0.76, 0.69), 0.74),
    "grey": material("rebuild_grey", (0.31, 0.31, 0.30), 0.9),
    "blue": material("rebuild_blue", (0.09, 0.25, 0.72), 0.48),
}


def add_box(name, center, size, kind):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    ob = bpy.context.object
    ob.name = name
    ob.dimensions = size
    ob.data.materials.append(MAT[kind])


def build_scene(layout: dict, frame: int, settings: dict) -> None:
    for b in set_consumer.stair_boxes(layout) + set_consumer.landings(layout) + set_consumer.cover_boxes(layout):
        add_box(b["name"], b["center"], b["size"], "white" if "tread" in b["name"] or "riser" in b["name"] else "tan")
    xr = anchor(layout, "courtyard.x_range")
    walls, height, length = (anchor(layout, k) for k in ("walls.thickness", "walls.height", "walls.length"))
    add_box("wall_left", [xr[0] - walls / 2, -length / 2, height / 2], [walls, length, height], "tan")
    add_box("wall_right", [xr[1] + walls / 2, -length / 2, height / 2], [walls, length, height], "tan")
    spec = actor_consumer.actor_spec(layout)
    add_box("actor_blue", [0, 0, spec["scale"] / 2],
            [spec["scale"] / 3, spec["scale"] / 4, spec["scale"]], "blue")
    v = set_consumer.sun_vector(layout)
    light = bpy.data.lights.new("sun_hard", "SUN")
    light.energy, light.angle = 3.0, math.radians(0.8)
    ob = bpy.data.objects.new("sun_hard", light)
    bpy.context.collection.objects.link(ob)
    ob.rotation_euler = Vector(v).to_track_quat("-Z", "Y").to_euler()
    world = bpy.data.worlds.new("rebuild_world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.04, 0.08, 0.22, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
    bpy.context.scene.world = world
    intr = camera_consumer.intrinsics(layout)
    cam = bpy.data.cameras.new("frame_camera")
    cam.lens = intr["focal_px"] * 36.0 / intr["resolution"][0]
    cam.sensor_width = 36.0
    cam_ob = bpy.data.objects.new("frame_camera", cam)
    bpy.context.collection.objects.link(cam_ob)
    cam_ob.location = (3.6, -4.4, 2.8)
    cam_ob.rotation_euler = (Vector((0, -1, 1.2)) - cam_ob.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_ob
