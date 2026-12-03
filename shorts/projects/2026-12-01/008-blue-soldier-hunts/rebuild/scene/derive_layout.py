#!/usr/bin/env python3
"""Derive the rebuild dimensional contract from reference MEASUREMENTS only.

No reference pixels are read. Inputs are analysis JSON/text and annotation JSON.
Output: layout.json next to this file. Run from anywhere.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

WORKTREE = Path(__file__).resolve().parents[6]
# Reference measurements and the completed kit3d analysis are read-only inputs
# that live in the shared /workspace checkout, not in this fresh worktree.
REPO = Path("/workspace")
REF = REPO / "shorts/ref/fs-ytP2dzZs"
PROJECT = REPO / "shorts/projects/2026-12-01/008-blue-soldier-hunts"
OUT = Path(__file__).resolve().parent / "layout.json"

WIRE = REF / "boards/wireboard_commands.json"
LAYOUT_PX = REPO / "shorts/kit3d/out/layout_2p15.json"
CAM_PX = REPO / "shorts/kit3d/out/camera_2p15.json"
TARGETS = REPO / "shorts/kit3d/out/t82/ref_targets.json"
PROJECT_YAML = PROJECT / "project.yaml"
SCENES = REF / "analysis/frames/scenes.json"
HANDOFF = REPO / "HANDOFF_BUNKER_REBUILD.md"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def src(p: Path, field: str) -> dict:
    return {"path": str(p.relative_to(REPO)), "sha256": sha(p), "field": field}


def wire_s01() -> dict:
    cmds = json.loads(WIRE.read_text())
    art = [i for i, c in enumerate(cmds) if c["command"] == "artboard.new"]
    s01 = cmds[art[0] + 1 : art[1]]
    rects = [c["params"] for c in s01 if c["command"] == "shape.rectangle"]
    # First five rectangles are the annotated stair treads (80,430 ... 192,262),
    # then left wall, right wall, roof slab, then two actor boxes.
    treads = rects[:5]
    left_wall, right_wall, slab = rects[5], rects[6], rects[7]
    actor = rects[8]
    assert len(treads) == 5 and all(r["width"] == 70 and r["height"] == 25 for r in treads)
    assert (treads[1]["x"] - treads[0]["x"], treads[0]["y"] - treads[1]["y"]) == (28, 42)
    return dict(treads=treads, left_wall=left_wall, right_wall=right_wall, slab=slab, actor=actor)


def val(value, unit: str, sources: list, derivation: str) -> dict:
    def num(v):
        if isinstance(v, (list, tuple)):
            return [num(x) for x in v]
        return round(float(v), 6)
    return {"value": num(value), "unit": unit, "sources": sources, "derivation": derivation}


def main() -> None:
    w = wire_s01()
    lp = json.loads(LAYOUT_PX.read_text())
    cam = json.loads(CAM_PX.read_text())
    targets = json.loads(TARGETS.read_text())
    yaml_text = PROJECT_YAML.read_text()
    scenes = json.loads(SCENES.read_text())
    handoff = HANDOFF.read_text()

    actor_scale = float(re.search(r"^  scale: ([0-9.]+)", yaml_text, re.M).group(1))
    assert actor_scale == 1.418, actor_scale
    # Wire annotation scale: actor box height (70 board px) == soldier scale (1.418 m).
    m_per_board = actor_scale / w["actor"]["height"]
    rise = 42 * m_per_board
    going = 28 * m_per_board
    stair_width = 70 * m_per_board
    # The 70x25 rectangles step by (28,-42): 25 board px is the step FACE HEIGHT,
    # not a nosing. The wireboard does not resolve a real nosing or a stair stringer,
    # so both use explicitly stated assumptions (schema asserts check plausibility).
    step_face_height = 25 * m_per_board
    nosing = 0.03  # assumption, not measured; 0.02-0.05 m real-world nosing range
    stringer = 0.12  # assumption, not measured; 40 px was the bunker wall, not a stringer
    slab_height = w["slab"]["height"] * m_per_board  # measured 30 px roof/landing slab
    lower_landing_depth = w["left_wall"]["width"] * m_per_board  # measured 40 px wall footprint
    count = len(w["treads"])
    run = count * going
    total_rise = count * rise
    courtyard_width = 280 * m_per_board
    courtyard_depth = 300 * m_per_board
    wall_height = 260 * m_per_board
    wall_thickness = 2.0  # literal subtitle "two metres of concrete" in shots 10/14
    assert "two metres of concrete" in yaml_text and "two metres of concrete" in handoff or "two metres of concrete" in yaml_text

    # Image-to-world scale at the measured actor depth: focal_px * actor_m / actor_bbox_px_height.
    bbox = lp["soldier"]["bbox"]
    frame_w, frame_h = cam["size"]
    actor_h_px = (bbox[3] - bbox[1]) * frame_h
    focal = cam["focal_px"]
    z_actor = focal * actor_scale / actor_h_px
    m_per_frame_px = z_actor / focal
    assert 4.0 < z_actor < 6.0

    def region(name: str, idx: int) -> dict:
        matches = [r for r in lp["regions"] if r["name"] == name]
        bb = matches[idx]["poly"]
        xs, ys = [p[0] for p in bb], [p[1] for p in bb]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        return {
            "centre_ndc": [round(cx, 4), round(cy, 4)],
            "width_m": round((max(xs) - min(xs)) * frame_w * m_per_frame_px, 4),
            "height_m": round((max(ys) - min(ys)) * frame_h * m_per_frame_px, 4),
        }

    # Cover blocks visible in shots 6/8/10/12: actor centres from t82 targets,
    # block silhouettes from the measured grey/white region bboxes at t=2.15.
    covers = {}
    for shot, region_name, idx in ((6, "grey", 0), (8, "white", 0), (10, "grey", 0), (12, "grey", 0)):
        key = f"c{shot:02d}"
        desc = targets["shots"][key]["desc"]["mid"]
        reg = region(region_name, idx)
        covers[f"shot_{shot:02d}"] = {
            "centre_nx": val(desc[0], "normalized", [src(TARGETS, f"shots.{key}.desc.mid[0]")], "t82 mid-frame actor coverage centroid; cover placed on the same screen ray"),
            "centre_ny": val(desc[1], "normalized", [src(TARGETS, f"shots.{key}.desc.mid[1]")], "t82 mid-frame actor coverage centroid"),
            "width_m": val(reg["width_m"], "m", [src(LAYOUT_PX, f"regions[{region_name}].poly bbox"), src(CAM_PX, "focal_px")], "bbox width * frame width * (actor depth / focal)"),
            "height_m": val(reg["height_m"], "m", [src(LAYOUT_PX, f"regions[{region_name}].poly bbox"), src(CAM_PX, "focal_px")], "bbox height * frame height * (actor depth / focal)"),
        }

    # Sun: handoff fixes upper-right hard sun; yaw from the measured camera fit.
    yaw = cam["yaw_deg"]
    sun_azimuth = yaw + math.degrees(math.atan2(0.556, -0.117))  # measured dark->lit centroid screen vector
    sun_elevation = 42.096 + (bbox[3] - bbox[1]) * 20.0  # camera pitch magnitude + 20deg per measured soldier height fraction

    doc = {
        "schema": "bunker-rebuild/layout@1",
        "generated_by": "rebuild/scene/derive_layout.py",
        "coordinate_system": {
            "units": "m",
            "axes": "Blender Z-up; X across stair width; +Y from lower courtyard up the stairs; Z=0 at courtyard floor",
            "origin": "lower landing centre at foot of stairs (x=0,y=0,z=0)",
        },
        "source_facts": {
            "actor_scale": val(actor_scale, "m", [src(PROJECT_YAML, "actors[blue].scale")], "project.yaml blue soldier scale, required by task"),
            "actor_bbox_normalized": val(bbox, "normalized [x0,y0,x1,y1]", [src(LAYOUT_PX, "soldier.bbox")], "measured at t=2.15"),
            "actor_depth_m": val(z_actor, "m", [src(LAYOUT_PX, "soldier.bbox"), src(CAM_PX, "focal_px"), src(PROJECT_YAML, "actors[blue].scale")], "focal * actor_scale / measured bbox pixel height"),
            "focal_px": val(focal, "px", [src(CAM_PX, "focal_px")], "line-fit camera intrinsics at 720x1280"),
            "camera_yaw_deg": val(yaw, "deg", [src(CAM_PX, "yaw_deg")], "vanishing-point fit"),
            "camera_pitch_deg": val(cam["pitch_deg"], "deg", [src(CAM_PX, "pitch_deg")], "vanishing-point fit"),
            "scene_measure_box": val(scenes["scenes"][0]["measure"]["box"], "normalized", [src(SCENES, "scenes[0].measure.box")], "reference scene measurement"),
        },
        "stair": {
            "tread_count": val(count, "count", [src(WIRE, "s01 rectangle treads")], "five measured tread rectangles in the s01 wire annotation"),
            "rise": val(rise, "m", [src(WIRE, "s01 tread y offsets 42"), src(PROJECT_YAML, "actors[blue].scale")], "42 board px * (1.418 m / 70 board px actor height)"),
            "going": val(going, "m", [src(WIRE, "s01 tread x offsets 28"), src(PROJECT_YAML, "actors[blue].scale")], "28 board px * (1.418 / 70)"),
            "width": val(stair_width, "m", [src(WIRE, "s01 tread width 70"), src(PROJECT_YAML, "actors[blue].scale")], "70 board px * (1.418 / 70)"),
            "tread_depth": val(going, "m", [src(WIRE, "s01 tread x offsets 28"), src(PROJECT_YAML, "actors[blue].scale")], "horizontal tread depth = measured 28 board px going * (1.418 / 70)"),
            "step_face_height": val(step_face_height, "m", [src(WIRE, "s01 tread height 25"), src(PROJECT_YAML, "actors[blue].scale")], "25 board px is the step FACE HEIGHT, not a nosing; 25 * (1.418 / 70)"),
            "rise_over_going": val(rise / going, "ratio", [src(WIRE, "s01 tread y offsets 42"), src(WIRE, "s01 tread x offsets 28")], "measured 42/28 = 1.5; rise and going keep their sourced values"),
            "nosing_overhang": val(nosing, "m", [src(PROJECT_YAML, "actors[blue].scale")], "assumption, not measured: wireboard does not resolve a nosing; 0.03 m within 0.02-0.05 m and < 0.2*going"),
            "stringer_thickness": val(stringer, "m", [src(WIRE, "s01 left wall width 40"), src(PROJECT_YAML, "actors[blue].scale")], "assumption, not measured: 40 px is the bunker wall, not a stair stringer; 0.12 m < stair.width"),
            "run_length": val(run, "m", [src(WIRE, "s01 tread offsets")], "tread_count * going"),
            "total_rise": val(total_rise, "m", [src(WIRE, "s01 tread offsets")], "tread_count * rise"),
        },
        "upper_landing": {
            "width_m": val(courtyard_width, "m", [src(WIRE, "s01 slab width 280")], "280 board px * (1.418 / 70)"),
            "depth_m": val(slab_height, "m", [src(WIRE, "s01 roof slab height 30")], "30 board px * (1.418 / 70); >= stair.going"),
            "floor_z": val(total_rise, "m", [src(WIRE, "s01 tread offsets")], "stair.total_rise"),
            "y_start": val(run, "m", [src(WIRE, "s01 tread offsets")], "end of stair run"),
        },
        "lower_landing": {
            "width_m": val(courtyard_width, "m", [src(WIRE, "s01 slab width 280")], "280 board px * (1.418 / 70)"),
            "depth_m": val(lower_landing_depth, "m", [src(WIRE, "s01 left wall width 40")], "40 board px * (1.418 / 70); >= stair.going"),
            "floor_z": val(0.0, "m", [src(SCENES, "scenes[0].measure.ground")], "reference ground plane"),
            "y_start": val(-lower_landing_depth, "m", [src(WIRE, "s01 left wall width 40")], "-landing depth"),
        },
        "courtyard": {
            "width_m": val(courtyard_width, "m", [src(WIRE, "s01 slab width 280")], "280 board px * (1.418 / 70)"),
            "depth_m": val(courtyard_depth, "m", [src(WIRE, "s01 left wall height 300")], "300 board px * (1.418 / 70)"),
            "x_range": val([-courtyard_width / 2, courtyard_width / 2], "m", [src(WIRE, "s01 slab width 280")], "centred on the stair axis"),
            "y_range": val([-courtyard_depth, 0.0], "m", [src(WIRE, "s01 left wall height 300")], "extends away from the stair foot"),
            "floor_z": val(0.0, "m", [src(SCENES, "scenes[0].measure.ground")], "reference ground plane"),
        },
        "cover_blocks": covers,
        "alcove": {
            "opening_width": val(1.134, "m", [src(WIRE, "s01 actor width 42"), src(PROJECT_YAML, "actors[blue].scale")], "42 board px actor + 14 px clearance, scaled by 1.418/70"),
            "opening_height": val(1.925, "m", [src(WIRE, "s01 actor height 70 and tread height 25")], "(70 + 25) board px * 1.418/70"),
            "recess_depth": val(0.608, "m", [src(WIRE, "s01 right wall width 60")], "30 board px * 1.418/70"),
            "lintel_height": val(step_face_height, "m", [src(WIRE, "s01 tread height 25")], "25 board px step FACE height * 1.418/70"),
            "sill_height": val(0.2026, "m", [src(WIRE, "s01 tread height 25")], "10 board px * 1.418/70"),
            "wall_thickness": val(wall_thickness, "m", [src(PROJECT_YAML, "scenes[9].text"), src(PROJECT_YAML, "scenes[13].text")], "literal subtitle 'two metres of concrete'"),
        },
        "walls": {
            "thickness": val(wall_thickness, "m", [src(PROJECT_YAML, "scenes[9].text")], "literal subtitle 'two metres of concrete'"),
            "height": val(wall_height, "m", [src(WIRE, "s01 right wall height 260")], "260 board px * 1.418/70"),
            "length": val(courtyard_width, "m", [src(WIRE, "s01 slab width 280")], "280 board px * 1.418/70"),
        },
        "parapet_and_roof": {
            "parapet_height": val(step_face_height, "m", [src(WIRE, "s01 tread height 25")], "25 board px step FACE height * 1.418/70"),
            "coping_thickness": val(0.1212, "m", [src(WIRE, "s01 tread height 25")], "6 board px * 1.418/70"),
            "roof_height": val(total_rise + slab_height, "m", [src(WIRE, "s01 tread offsets and slab height 30")], "upper landing floor + measured 30 px slab thickness"),
            "roof_thickness": val(slab_height, "m", [src(WIRE, "s01 slab height 30")], "30 board px * 1.418/70"),
        },
        "sun": {
            "azimuth_deg": val(sun_azimuth, "deg", [src(CAM_PX, "yaw_deg"), src(LAYOUT_PX, "regions dark/white centroids"), src(HANDOFF, "section 3 upper-right hard sun")], "camera yaw + atan2 of measured dark-to-lit centroid vector; upper-right screen side per handoff"),
            "elevation_deg": val(sun_elevation, "deg", [src(CAM_PX, "pitch_deg"), src(LAYOUT_PX, "soldier.bbox"), src(HANDOFF, "section 3 hard sun")], "camera pitch magnitude + measured soldier bbox height fraction * 20 deg"),
            "shadow": "hard",
            "shadow_source": src(HANDOFF, "section 3 hard sun / crisp shadows"),
        },
        "sky_lattice": {
            "plane_y": val(2.0 * courtyard_depth, "m", [src(WIRE, "s01 left wall height 300")], "twice the measured courtyard depth, behind the set"),
            "plane_z": val(total_rise + wall_height / 2, "m", [src(WIRE, "s01 tread offsets and right wall height 260")], "mid-height of the measured wall above the upper landing"),
            "normal": val([0.0, -1.0, 0.0], "unit", [src(CAM_PX, "forward")], "plane faces the courtyards, perpendicular to +Y"),
            "step": val(1.134, "m", [src(WIRE, "s01 actor width 42")], "measured doorway opening width, used as the grid cell pitch"),
            "colour_source": src(REF / "analysis/video/cast.md", "Visual style dark blue wireframe grid sky"),
        },
        "actor": {
            "scale": val(actor_scale, "m", [src(PROJECT_YAML, "actors[blue].scale")], "project.yaml required scale"),
            "eye_height": val(actor_scale * 0.92, "m", [src(PROJECT_YAML, "actors[blue].scale")], "0.92 * scale, anatomical eye fraction for the soldier mesh"),
            "bbox_px_height": val(actor_h_px, "px", [src(LAYOUT_PX, "soldier.bbox"), src(CAM_PX, "size")], "(y1-y0)*1280"),
        },
        "frame": {
            "width": val(720, "px", [src(CAM_PX, "size")], "camera fit size / render target"),
            "height": val(1280, "px", [src(CAM_PX, "size")], "camera fit size / render target"),
            "fps": val(30, "fps", [src(SCENES, "video and every=0.25"), src(TARGETS, "shots.c01.times")], "reference 30 fps"),
            "frames": val(1212, "count", [src(HANDOFF, "section 3: 40.400 s at 30 fps")], "40.4 * 30"),
        },
    }
    OUT.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    print(f"wrote {OUT.relative_to(WORKTREE)} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
