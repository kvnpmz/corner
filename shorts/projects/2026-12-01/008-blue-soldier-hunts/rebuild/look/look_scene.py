"""Production look-still scene module for the existing render_chunks.py driver.

No reference pixels are read: geometry comes from layout.json + t3 blocking.json
(with t5 overrides applied) + t5 camera/shots.json.  One camera per shot, sampled
at the frozen mid frame.  Kept free of media/image strings so measure.py guard
can scan it as a render-input scene module.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

REBUILD = Path(__file__).resolve().parents[1]
SCENE = REBUILD / "scene"
CAMERA = REBUILD / "camera"
for path in (SCENE, CAMERA):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import actor  # noqa: E402
import bunker_set  # noqa: E402
import solve  # noqa: E402

CAMS = json.loads((CAMERA / "shots.json").read_text())
BLOCKING = json.loads((SCENE / "blocking.json").read_text())
FRAMES = sorted((int(s["ref_t0"] * 30 + 0.5), int(s["ref_t1"] * 30 + 0.5), int(s["shot"]))
                for s in BLOCKING["shots"])


def shot_for_frame(frame: int) -> int:
    for lo, hi, shot in FRAMES:
        if lo <= frame < hi:
            return shot
    return 14 if frame >= FRAMES[-1][1] else 1


def build_scene(layout: dict, frame: int, settings: dict) -> dict:
    import bpy

    shot = shot_for_frame(int(frame))
    camdoc = next(c for c in CAMS["shots"] if int(c["shot"]) == shot)
    block = next(s for s in BLOCKING["shots"] if int(s["shot"]) == shot)
    report = bunker_set.build_set(layout, settings)

    for entry in block["actors"]:
        pose = entry.get("pose_mid", entry["pose"])
        actor.build_actor_bpy(colour=entry["colour"], pose=pose,
                              location=entry["position_mid"],
                              yaw_deg=float(entry.get("yaw_deg", 0.0)))

    q = camdoc["quaternion"]
    euler = solve.mat_to_euler_xyz(solve.quat_to_matrix(q))
    cam_data = bpy.data.cameras.new(f"CAM_Shot_{shot:02d}")
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.sensor_width = 36.0
    cam_data.lens = float(camdoc["focal_px"]) * 36.0 / float(layout["frame"]["width"]["value"])
    cam = bpy.data.objects.new(cam_data.name, cam_data)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = [float(v) for v in camdoc["position"]]
    cam.rotation_mode = "XYZ"
    cam.rotation_euler = [float(v) for v in euler]
    bpy.context.scene.camera = cam
    bpy.context.scene.view_settings.view_transform = "AgX"
    bpy.context.scene.view_settings.look = "AgX - Medium High Contrast"
    bpy.context.scene["look_shot"] = shot
    bpy.context.scene["look_camera_sha"] = camdoc.get("digest", "t5-camera")
    report.update({"shot": shot, "frame": int(frame),
                   "camera_position": cam.location[:],
                   "camera_euler_xyz": [float(v) for v in euler],
                   "camera_lens_mm": cam_data.lens,
                   "actors": [{"id": a["id"], "pose": a.get("pose_mid", a["pose"]),
                               "position": a["position_mid"]} for a in block["actors"]]})
    return report
