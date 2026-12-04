#!/usr/bin/env python3
"""g3 T4 scene-side overlay: the ONLY scene change for the final 14-still pass.

Evidence that drives this overlay (do not re-litigate in the renderer):
  * t17 build-only audit: all four GLBs imported, visible, scaled, material-assigned;
    ~50/50 front/back on closed solids, no camera-inside or cross-object occluders,
    zero missing vertex-colour attributes.  Mesh visibility, normals, scale, materials
    and actor staging are therefore NOT changed here.
  * t19 two diagnostic stills: decoded pixels identical to g2; shot 7 median lum 13.0
    and modal world colour on 58.82% of pixels; shot 8 readable with the same
    materials.  SUN rays point upward in 14/14 shots; world strength 0.20 is too weak.

Fixes, and only these:
  1. Aim the SUN along -layout.sun_direction (Blender SUN shines along local -Z).
  2. Raise world strength 0.20 -> 1.00 and exposure 0.0 -> +1.5 EV.  This is needed
     because world-colour background pixels are the median in 12/14 shots; flipping
     the sun alone leaves their median at 13 even when the set geometry becomes lit.
  3. Keep AgX / AgX - Medium High Contrast / gamma 1.0, cameras, staging, mesh data,
     materials and resolution untouched.

This module is import-safe without bpy: CONFIG is read by the build-only gate; the
Blender-only functions import bpy lazily and never call bpy.ops.render.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
LAYOUT = PROJECT / "rebuild/scene/layout.json"

CONFIG = {
    "schema": "rebuild3/g3-scene-overlay@1",
    "sun_aim": {
        "strategy": "aim_at_negative_layout_sun_direction",
        "expected_ray_dot": -1.0,
        "tolerance": 0.999,
        "note": "layout sun_direction points from set TOWARD sun; Blender SUN emits along local -Z",
    },
    "world": {
        "name": "WLD_BunkerSky",
        "strength": 1.0,
        "colour_unchanged": [0.045, 0.062, 0.092],
        "baseline_strength": 0.2,
    },
    "view_settings": {
        "view_transform": "AgX",
        "look": "AgX - Medium High Contrast",
        "exposure": 1.5,
        "baseline_exposure": 0.0,
        "gamma": 1.0,
    },
    "unchanged": [
        "mesh_visibility", "object_scale", "normals", "materials", "actor_staging",
        "camera_solve", "resolution", "render_engine", "samples", "colour_transform",
    ],
}


def config_sha256() -> str:
    return hashlib.sha256(
        json.dumps(CONFIG, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def layout_sun_direction() -> list[float]:
    """Recompute the frozen layout's unit set->sun vector (same math as lighting.py).

    The g2 builder reports this as [-0.651718, 0.220874, 0.725588]; recomputing
    from the frozen azimuth/elevation anchors keeps this overlay read-only.
    """
    import math

    doc = json.loads(LAYOUT.read_text())

    def anchor(path: str) -> float:
        node = doc
        for key in path.split("."):
            node = node[key]
        if isinstance(node, dict) and "value" in node:
            node = node["value"]
        return float(node)

    az = math.radians(anchor("sun.azimuth_deg"))
    el = math.radians(anchor("sun.elevation_deg"))
    return [math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)]


def apply_to_scene(scene) -> dict:
    """Flip SUN aim and set overlay light levels. No render call, no camera changes."""
    import bpy  # lazy: the pure-Python gate imports this module without bpy
    from mathutils import Vector

    sun_dir = Vector(layout_sun_direction())
    desired_ray = -sun_dir
    def is_sun(ob) -> bool:
        return ob is not None and ob.type == "LIGHT" and getattr(ob.data, "type", None) == "SUN"

    sun = bpy.data.objects.get("LGT_Sun_HardUpperRight")
    if not is_sun(sun):
        sun = next((ob for ob in bpy.data.objects if is_sun(ob)), None)
    if sun is None:
        sunlight = next((light for light in bpy.data.lights if light.type == "SUN"), None)
        if sunlight is None:
            raise RuntimeError("g3 overlay: no SUN light data in built scene")
        sun = bpy.data.objects.new("LGT_Sun_G3", sunlight)
        scene.collection.objects.link(sun)
    if not is_sun(sun):
        raise RuntimeError("g3 overlay: resolved light is not a SUN")
    sun.rotation_mode = "XYZ"
    sun.rotation_euler = desired_ray.to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    actual_ray = (sun.matrix_world.to_quaternion() @ Vector((0.0, 0.0, -1.0))).normalized()
    ray_dot = float(actual_ray.dot(desired_ray))
    if ray_dot < CONFIG["sun_aim"]["tolerance"]:
        raise RuntimeError(f"g3 overlay: SUN aim dot {ray_dot:.6f}")

    world = bpy.data.worlds.get(CONFIG["world"]["name"]) or scene.world
    if world is None or not world.use_nodes:
        raise RuntimeError("g3 overlay: no node world to raise ambient")
    bg = world.node_tree.nodes.get("Background")
    if bg is None:
        raise RuntimeError("g3 overlay: world Background node missing")
    bg.inputs["Strength"].default_value = CONFIG["world"]["strength"]

    return {
        "sun_object": sun.name,
        "sun_ray": [round(v, 6) for v in actual_ray],
        "sun_ray_dot_desired": round(ray_dot, 9),
        "world_strength": bg.inputs["Strength"].default_value,
    }


def apply_render_state(scene) -> dict:
    """Apply exposure AFTER render_stills.py sets its own state, before each still."""
    vs = scene.view_settings
    vs.view_transform = CONFIG["view_settings"]["view_transform"]
    vs.look = CONFIG["view_settings"]["look"]
    vs.exposure = CONFIG["view_settings"]["exposure"]
    vs.gamma = CONFIG["view_settings"]["gamma"]
    return {"view_transform": vs.view_transform, "look": vs.look,
            "exposure": vs.exposure, "gamma": vs.gamma}
