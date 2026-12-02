"""Shared Blender helpers for the generated bunker short.

Run inside Blender only (module imports bpy).
"""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector


def reset() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def hex_rgb(value: str):
    v = value.lstrip("#")
    return tuple(int(v[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def material(name: str, colour: str, roughness: float = 0.6,
             metallic: float = 0.0, emission: float = 0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    r, g, b = (srgb_to_linear(c) for c in hex_rgb(colour))
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission:
        bsdf.inputs["Emission Color"].default_value = (r, g, b, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def box(name: str, size, location, mat, rotation=(0.0, 0.0, 0.0), bevel: float = 0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    if bevel:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    return obj


def cylinder(name: str, radius: float, depth: float, location, mat,
             rotation=(0.0, 0.0, 0.0), vertices: int = 24):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth,
                                        location=location, rotation=rotation,
                                        vertices=vertices)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def sphere(name: str, radius: float, location, mat, segments: int = 24, rings: int = 16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=location,
                                         segments=segments, ring_count=rings)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def look_at(obj, target) -> None:
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def camera(location, target, lens: float = 50.0, sensor: float = 36.0):
    bpy.ops.object.camera_add(location=location)
    cam = bpy.context.object
    cam.data.lens = lens
    cam.data.sensor_width = sensor
    cam.data.clip_start = 0.05
    cam.data.clip_end = 200.0
    look_at(cam, target)
    bpy.context.scene.camera = cam
    return cam


def sun(direction=(-0.45, 0.35, -0.82), strength: float = 4.0, angle: float = 1.5):
    bpy.ops.object.light_add(type="SUN", location=(0.0, 0.0, 12.0))
    light = bpy.context.object
    light.data.energy = strength
    light.data.angle = math.radians(angle)
    v = Vector(direction).normalized()
    light.rotation_euler = (-v).to_track_quat("Z", "Y").to_euler()
    return light


def world(colour: str = "#B9D4E8", strength: float = 0.35) -> None:
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("World")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes["Background"]
    r, g, b = (srgb_to_linear(c) for c in hex_rgb(colour))
    bg.inputs["Color"].default_value = (r, g, b, 1.0)
    bg.inputs["Strength"].default_value = strength


def render(path: str, width: int = 720, height: int = 1280, samples: int = 32) -> None:
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = samples
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.render.filepath = path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.render.render(write_still=True)


def argv_after_dashdash() -> list[str]:
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name: str, default=None):
    args = argv_after_dashdash()
    if name in args:
        return args[args.index(name) + 1]
    return default
