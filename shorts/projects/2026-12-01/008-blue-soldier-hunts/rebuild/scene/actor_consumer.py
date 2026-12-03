"""Canonical actor consumer: scale, eye height and cover-crouch derive from anchors."""
from __future__ import annotations

from layout_schema import anchor


def actor_spec(layout: dict) -> dict:
    scale = anchor(layout, "actor.scale")
    return {
        "scale": scale,
        "eye_height": anchor(layout, "actor.eye_height"),
        "step_up": anchor(layout, "stair.rise"),
        "step_run": anchor(layout, "stair.going"),
        "footprint_width": anchor(layout, "stair.width") / (scale / anchor(layout, "actor.scale")),
        "crouch_height": min(anchor(layout, "actor.eye_height"),
                             max(anchor(layout, "cover_blocks.shot_08.height_m"),
                                 anchor(layout, "cover_blocks.shot_10.height_m"))),
    }


def pose_anchor(layout: dict, shot: int) -> dict:
    prefix = f"cover_blocks.shot_{shot:02d}"
    return {"screen_x": anchor(layout, f"{prefix}.centre_nx"),
            "screen_y": anchor(layout, f"{prefix}.centre_ny"),
            "cover_height": anchor(layout, f"{prefix}.height_m")}
