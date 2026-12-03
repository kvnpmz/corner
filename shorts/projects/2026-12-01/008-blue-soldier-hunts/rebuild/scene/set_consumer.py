"""Canonical set consumer: every dimension comes from layout.json anchors."""
from __future__ import annotations

import math

from layout_schema import anchor


def stair_boxes(layout: dict) -> list[dict]:
    count = int(anchor(layout, "stair.tread_count"))
    rise = anchor(layout, "stair.rise")
    going = anchor(layout, "stair.going")
    width = anchor(layout, "stair.width")
    nosing = anchor(layout, "stair.nosing_overhang")
    stringer = anchor(layout, "stair.stringer_thickness")
    boxes = []
    for i in range(count):
        y = i * going
        z = (i + 1) * rise
        boxes.append({"name": f"tread_{i:02d}", "center": [0.0, y + going / 2, z],
                      "size": [width + nosing, going + nosing, nosing]})
        boxes.append({"name": f"riser_{i:02d}", "center": [0.0, y, z - rise / 2],
                      "size": [width, stringer / 2, rise]})
    for side, x in (("left", -width / 2 - stringer / 2), ("right", width / 2 + stringer / 2)):
        boxes.append({"name": f"stringer_{side}", "center": [x, count * going / 2, count * rise / 2],
                      "size": [stringer, count * going, count * rise]})
    return boxes


def landings(layout: dict) -> list[dict]:
    result = []
    for key, y in (("lower_landing", anchor(layout, "lower_landing.y_start")),
                   ("upper_landing", anchor(layout, "upper_landing.y_start") + anchor(layout, "upper_landing.depth_m") / 2)):
        result.append({"name": key,
                       "center": [0.0, y + anchor(layout, f"{key}.depth_m") / 2, anchor(layout, f"{key}.floor_z")],
                       "size": [anchor(layout, f"{key}.width_m"), anchor(layout, f"{key}.depth_m"),
                                anchor(layout, "parapet_and_roof.roof_thickness")]})
    return result


def cover_boxes(layout: dict) -> list[dict]:
    boxes = []
    for shot in ("shot_06", "shot_08", "shot_10", "shot_12"):
        prefix = f"cover_blocks.{shot}"
        nx = anchor(layout, f"{prefix}.centre_nx")
        ny = anchor(layout, f"{prefix}.centre_ny")
        w = anchor(layout, f"{prefix}.width_m")
        h = anchor(layout, f"{prefix}.height_m")
        boxes.append({"name": f"cover_{shot}", "shot": shot,
                      "center": [nx * anchor(layout, "courtyard.width_m"),
                                 (anchor(layout, "courtyard.depth_m") / 2) * (anchor(layout, f"{prefix}.centre_ny") - 0.5),
                                 h / 2],
                      "size": [w, anchor(layout, "walls.thickness"), h]})
    return boxes


def alcove(layout: dict) -> dict:
    return {
        "opening": [anchor(layout, "alcove.opening_width"), anchor(layout, "alcove.opening_height")],
        "recess_depth": anchor(layout, "alcove.recess_depth"),
        "lintel": anchor(layout, "alcove.lintel_height"),
        "sill": anchor(layout, "alcove.sill_height"),
        "wall_thickness": anchor(layout, "walls.thickness"),
    }


def sun_vector(layout: dict) -> list[float]:
    az = math.radians(anchor(layout, "sun.azimuth_deg"))
    el = math.radians(anchor(layout, "sun.elevation_deg"))
    return [math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)]


def sky_grid(layout: dict) -> dict:
    return {"plane_y": anchor(layout, "sky_lattice.plane_y"),
            "plane_z": anchor(layout, "sky_lattice.plane_z"),
            "normal": anchor(layout, "sky_lattice.normal"),
            "step": anchor(layout, "sky_lattice.step"),
            "extent": [anchor(layout, "courtyard.width_m"), anchor(layout, "walls.height")]}
