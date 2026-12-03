"""Hard upper-right sun + low sky fill for the t4 bunker set.

All directions/energies are derived from layout.json anchors. The main sun is
motivated by the measured upper-right source; the only other light is a cool,
low-energy sky fill. Contact darkness is additional geometry built by
`bunker_set` (shadow patches under covers and at step/wall junctions), not a
flat ambient lift.
"""
from __future__ import annotations

import math

from layout_schema import anchor


def sun_direction(layout: dict) -> tuple[float, float, float]:
    """Unit vector from the set toward the sun (Blender Z-up)."""
    az = math.radians(anchor(layout, "sun.azimuth_deg"))
    el = math.radians(anchor(layout, "sun.elevation_deg"))
    return (math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))


def shadow_direction(layout: dict) -> tuple[float, float, float]:
    """Horizontal ground direction the sun casts shadows toward."""
    vx, vy, _ = sun_direction(layout)
    length = math.hypot(vx, vy)
    return (-vx / length, -vy / length, 0.0)


def light_specs(layout: dict) -> list[dict]:
    vx, vy, vz = sun_direction(layout)
    return [
        {
            "name": "LGT_Sun_HardUpperRight", "type": "SUN",
            "direction": [vx, vy, vz], "energy": 3.45,
            "angle_deg": 0.8, "color": (1.0, 0.945, 0.86), "use_shadow": True,
            "role": "measured upper-right hard sunlight",
        },
        {
            "name": "LGT_Fill_LowSky", "type": "AREA",
            "location": [-3.6, -4.8, 5.2], "target": [0.0, -1.0, 1.6],
            "size": 9.0, "energy": 72.0,
            "color": (0.46, 0.60, 0.92), "use_shadow": False,
            "role": "low cool sky fill; never the dominant source",
        },
        {
            "name": "LGT_Bounce_Doorway", "type": "AREA",
            "location": [0.6, -3.05, 3.0], "target": [3.1, -3.05, 1.25],
            "size": 4.0, "energy": 55.0,
            "color": (0.95, 0.82, 0.66), "use_shadow": False,
            "role": "dim warm courtyard bounce revealing the recessed doorway",
        },
    ]


def world_spec(layout: dict) -> dict:
    return {
        "name": "WLD_BunkerSky",
        "color": (0.045, 0.062, 0.092, 1.0),
        "strength": 0.20,
        "role": "dim cool sky; sun remains dominant",
    }


def validate_lighting(layout: dict) -> dict:
    sun, fill, bounce = light_specs(layout)
    world = world_spec(layout)
    assert sun["type"] == "SUN" and sun["use_shadow"]
    assert sun["energy"] >= 3.0 and 0.0 < fill["energy"] <= sun["energy"] * 25.0
    assert world["strength"] <= 0.25  # no flat ambient-only look
    direction = sun_direction(layout)
    assert abs(math.sqrt(sum(c * c for c in direction)) - 1.0) < 1e-9
    assert shadow_direction(layout)[2] == 0.0
    return {"sun": sun, "fill": fill, "bounce": bounce, "world": world,
            "shadow_xy": shadow_direction(layout)}


def create_lighting(layout: dict) -> dict:
    """Instantiate lights and world in the active Blender scene."""
    import bpy
    from mathutils import Vector

    spec = validate_lighting(layout)
    collection = bpy.data.collections.new("COL_Lights")
    bpy.context.scene.collection.children.link(collection)
    for entry in (spec["sun"], spec["fill"], spec["bounce"]):
        data = bpy.data.lights.new(entry["name"], entry["type"])
        data.energy = entry["energy"]
        data.color = entry["color"]
        data.use_shadow = entry["use_shadow"]
        if entry["type"] == "SUN":
            data.angle = math.radians(entry["angle_deg"])
        else:
            data.shape = "DISK"
            data.size = entry["size"]
        ob = bpy.data.objects.new(entry["name"], data)
        collection.objects.link(ob)
        if entry["type"] == "SUN":
            ob.rotation_euler = Vector(entry["direction"]).to_track_quat("-Z", "Y").to_euler()
        else:
            ob.location = entry["location"]
            ob.rotation_euler = (Vector(entry["target"]) - ob.location).to_track_quat("-Z", "Y").to_euler()
    world_data = bpy.data.worlds.new(spec["world"]["name"])
    world_data.use_nodes = True
    bg = world_data.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = spec["world"]["color"]
    bg.inputs["Strength"].default_value = spec["world"]["strength"]
    bpy.context.scene.world = world_data
    return spec
