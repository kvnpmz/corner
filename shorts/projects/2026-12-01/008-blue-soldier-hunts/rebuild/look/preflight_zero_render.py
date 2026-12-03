#!/usr/bin/env python3
"""Zero-render geometric preflight for the single 14-frame still pass.

Pure projection + staging math; reads only generated scene data.  Reports 14
cameras, actor staging volumes, in-frame status and plausible screen heights.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

REBUILD = Path(__file__).resolve().parents[1]
for p in (REBUILD / "scene", REBUILD / "camera"):
    sys.path.insert(0, str(p))
import actor  # noqa: E402
import layout_schema  # noqa: E402
import set_consumer  # noqa: E402
import solve  # noqa: E402

CAMS = json.loads((REBUILD / "camera/shots.json").read_text())
BLOCK = json.loads((REBUILD / "scene/blocking.json").read_text())
LAYOUT = layout_schema.load_layout()
W, H = 720.0, 1280.0
RENDER_FRAMES = [6, 130, 174, 230, 293, 362, 521, 708, 762, 803, 882, 1013, 1104, 1161]


def solids() -> list[tuple[str, np.ndarray, np.ndarray]]:
    out = []
    for b in set_consumer.cover_boxes(LAYOUT):
        out.append((b["name"], np.array(b["center"]) - np.array(b["size"]) / 2,
                    np.array(b["center"]) + np.array(b["size"]) / 2))
    thick = layout_schema.anchor(LAYOUT, "walls.thickness")
    half = layout_schema.anchor(LAYOUT, "courtyard.width_m") / 2
    length = layout_schema.anchor(LAYOUT, "walls.length")
    h = layout_schema.anchor(LAYOUT, "walls.height")
    for side, cx in (("left", -half - thick / 2), ("right", half + thick / 2)):
        out.append((f"wall_{side}", np.array([cx - thick / 2, -length, 0]),
                    np.array([cx + thick / 2, 0, h])))
    return out


def project(point: np.ndarray, cam: dict) -> tuple[float, float, float]:
    fwd, right, up = solve.camera_basis(cam)
    v = point - np.asarray(cam["position"], float)
    z = float(v @ fwd)
    return (W / 2 + float(cam["focal_px"]) * float(v @ right) / z,
            H / 2 - float(cam["focal_px"]) * float(v @ up) / z, z)


def main() -> int:
    assert len(CAMS["shots"]) == 14
    bounds = BLOCK["set_bounds_m"]
    rows = []
    for shot in range(1, 15):
        cam = next(c for c in CAMS["shots"] if int(c["shot"]) == shot)
        block = next(s for s in BLOCK["shots"] if int(s["shot"]) == shot)
        entries = []
        for a in block["actors"]:
            pos = np.asarray(a["position_mid"], float)
            pose = a.get("pose_mid", a["pose"])
            pts = actor.world_points(actor.hull_for_pose(pose, stride=7), pos,
                                     float(a.get("yaw_deg", 0)))
            screen = np.array([project(p, cam)[:2] for p in pts])
            x0, y0 = screen.min(axis=0)
            x1, y1 = screen.max(axis=0)
            depth = float(np.median([project(p, cam)[2] for p in pts]))
            height_px = float(y1 - y0)
            in_bounds = all(bounds[k][0] <= pos[i] <= bounds[k][1]
                            for i, k in enumerate(("x", "y", "z")))
            penetrations = []
            radius = 0.28
            top = float(np.ptp(pts[:, 2]))
            alo, ahi = pos - [radius, radius, 0], pos + [radius, radius, top]
            for name, blo, bhi in solids():
                ov = [max(0.0, min(ahi[i], bhi[i]) - max(alo[i], blo[i])) for i in range(3)]
                if min(ov) > 0.02:
                    penetrations.append({"solid": name, "penetration_m": round(min(ov), 3)})
            entries.append({"actor": a["id"], "pose": pose,
                            "position_mid": [round(float(v), 3) for v in pos],
                            "inside_set_bounds": bool(in_bounds),
                            "solid_penetrations": penetrations,
                            "bbox_screen_px": [round(float(x0), 1), round(float(y0), 1),
                                               round(float(x1), 1), round(float(y1), 1)],
                            "screen_height_px": round(height_px, 1),
                            "screen_height_fraction": round(height_px / H, 3),
                            "median_depth_m": round(depth, 2),
                            "in_frame": bool(x1 > 0 and x0 < W and y1 > 0 and y0 < H),
                            "plausible_height": bool(24 <= height_px <= 900 and depth > 0.2)})
        rows.append({"shot": shot, "render_frame": RENDER_FRAMES[shot - 1],
                     "camera_position": [round(float(v), 3) for v in cam["position"]],
                     "focal_px": cam["focal_px"], "lens_mm": cam["lens_mm"],
                     "shot_visible": bool(block["visible"]),
                     "camera_solve_verdict": cam.get("rms_evidence_verdict", ""),
                     "actors": entries})
    report = {"resolution": [int(W), int(H)], "camera_count": len(rows),
              "all_14_cameras_present": len(rows) == 14,
              "staging_bounds": bounds,
              "note": "Shot 6 is a solve_failed doorway/laser composition with no visible actor; judged on set recess, not silhouette.",
              "rows": rows}
    out = REBUILD / "look/preflight_zero_render.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"cameras": len(rows), "missing": 14 - len(rows),
                      "actors": [{"shot": r["shot"], "visible": r["shot_visible"],
                                  "actors": [(e["actor"], e["in_frame"], e["screen_height_px"],
                                              e["inside_set_bounds"], e["solid_penetrations"])
                                             for e in r["actors"]]} for r in rows]}, indent=2))
    return 0 if len(rows) == 14 else 4


if __name__ == "__main__":
    raise SystemExit(main())
