"""Canonical camera consumer: intrinsics and per-shot focus from layout anchors."""
from __future__ import annotations

import math

from layout_schema import anchor


def intrinsics(layout: dict) -> dict:
    w, h = anchor(layout, "frame.width"), anchor(layout, "frame.height")
    focal = anchor(layout, "source_facts.focal_px")
    return {"resolution": [w, h], "principal_point": [w / 2, h / 2], "focal_px": focal,
            "fov_x_deg": math.degrees(2 * math.atan(w / (2 * focal))),
            "fov_y_deg": math.degrees(2 * math.atan(h / (2 * focal)))}


def base_orientation(layout: dict) -> dict:
    return {"yaw_deg": anchor(layout, "source_facts.camera_yaw_deg"),
            "pitch_deg": anchor(layout, "source_facts.camera_pitch_deg"),
            "x_range": anchor(layout, "courtyard.x_range"),
            "y_range": anchor(layout, "courtyard.y_range")}


def shot_focus(layout: dict, shot: int) -> dict:
    prefix = f"cover_blocks.shot_{shot:02d}"
    w = anchor(layout, "frame.width")
    h = anchor(layout, "frame.height")
    return {"shot": shot,
            "pixel": [anchor(layout, f"{prefix}.centre_nx") * w, anchor(layout, f"{prefix}.centre_ny") * h],
            "depth_m": anchor(layout, "source_facts.actor_depth_m"),
            "roof_z": anchor(layout, "parapet_and_roof.roof_height")}
