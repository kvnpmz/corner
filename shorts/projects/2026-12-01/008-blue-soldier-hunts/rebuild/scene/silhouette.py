"""Render-free projected silhouette check for the 14-shot blocking.

Projects the real soldier GLB vertex hull (rigged by actor.py) through each
shot's camera into 720x1280 image space and compares the projected bounding
box with the reference actor box recorded in blocking.json.  No reference
pixels are read and no render is spent.  Output: silhouette.json beside this
module.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

import actor
from layout_schema import anchor

HERE = Path(__file__).resolve().parent
BLOCKING = HERE / "blocking.json"
LAYOUT = HERE / "layout.json"
OUTPUT = HERE / "silhouette.json"
CAMERA_OVERRIDE = HERE / "camera" / "shots.json"

MEAN_IOU_TARGET = 0.45
MIN_IOU_TARGET = 0.30


def _basis(camera: dict):
    pos = np.asarray(camera["position"], dtype=float)
    look = np.asarray(camera["look_at"], dtype=float)
    fwd = look - pos
    n = float(np.linalg.norm(fwd))
    if n <= 1e-9:
        raise ValueError("degenerate shot camera")
    fwd /= n
    right = np.cross(np.array([0.0, 0.0, 1.0]), fwd)
    rn = float(np.linalg.norm(right))
    if rn < 1e-9:
        right = np.array([1.0, 0.0, 0.0])
    else:
        right /= rn
    up = np.cross(fwd, right)
    return pos, fwd, right, up


def project(points: np.ndarray, camera: dict, resolution) -> np.ndarray:
    """Project world XYZ to pixel XY; returns only points in front of camera."""
    w, h = float(resolution[0]), float(resolution[1])
    pos, fwd, right, up = _basis(camera)
    d = points - pos
    z = d @ fwd
    ok = z > 0.05
    d, z = d[ok], z[ok]
    focal = float(camera.get("focal_px", anchor(_layout(), "source_facts.focal_px")))
    u = w / 2.0 + focal * (d @ right) / z
    v = h / 2.0 - focal * (d @ up) / z
    return np.stack([u, v], axis=1)


def _layout() -> dict:
    return json.loads(LAYOUT.read_text())


def _bbox(px: np.ndarray) -> list[float]:
    if len(px) == 0:
        return [0.0, 0.0, 0.0, 0.0]
    return [round(float(np.min(px[:, 0])), 2), round(float(np.min(px[:, 1])), 2),
            round(float(np.max(px[:, 0])), 2), round(float(np.max(px[:, 1])), 2)]


def _iou(a: list[float], b: list[float]) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    aa = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    bb = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    union = aa + bb - inter
    return round(float(inter / union), 5) if union > 0 else 0.0


def _camera_override(shot: int):
    """Use t5's solved camera if it exposes the same camera fields."""
    if not CAMERA_OVERRIDE.is_file():
        return None, "blocking.json"
    try:
        doc = json.loads(CAMERA_OVERRIDE.read_text())
    except (OSError, ValueError):
        return None, "blocking.json"
    entries = doc.get("shots", []) if isinstance(doc, dict) else []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        if int(entry.get("shot", entry.get("index", -1))) != shot:
            continue
        cam = entry.get("camera", entry)
        if all(k in cam for k in ("position", "look_at")):
            return cam, "camera/shots.json"
    return None, "blocking.json"


def evaluate(stride: int = 5) -> dict:
    blocking = json.loads(BLOCKING.read_text())
    layout = _layout()
    res = (int(anchor(layout, "frame.width")), int(anchor(layout, "frame.height")))
    hulls = {pose: actor.hull_for_pose(pose, stride=stride) for pose in actor.VALID_POSES}
    rows = []
    for shot in blocking["shots"]:
        n = int(shot["shot"])
        primary = shot.get("primary_actor")
        actor_rec = next((a for a in shot["actors"] if a["id"] == primary), None)
        cam, cam_source = _camera_override(n)
        if cam is None:
            cam = shot.get("camera")
        ref = shot.get("reference_box_px")
        row = {"shot": n, "ref_t0": shot["ref_t0"], "ref_t1": shot["ref_t1"],
               "visible": shot["visible"], "primary_actor": primary,
               "pose": actor_rec["pose"] if actor_rec else None,
               "camera_source": cam_source if cam else None,
               "reference_box_px": ref, "projected_box_px": None,
               "iou": None, "residual_px": None, "frame_visibility": None,
               "status": "no_actor"}
        if cam and actor_rec:
            px = project(actor.world_points(hulls[actor_rec["pose"]],
                                            actor_rec["position_mid"], actor_rec["yaw_deg"]),
                         cam, res)
            proj = _bbox(px)
            inside = 0 if len(px) == 0 else float(np.mean((px[:, 0] >= 0) & (px[:, 0] <= res[0]) &
                                                         (px[:, 1] >= 0) & (px[:, 1] <= res[1])))
            row["projected_box_px"] = proj
            row["frame_visibility"] = round(inside, 4)
            if ref and shot["visible"]:
                row["iou"] = _iou(ref, proj)
                row["residual_px"] = [round((proj[i] + proj[i + 2] - ref[i] - ref[i + 2]) / 2, 2)
                                      for i in (0, 1)] + [
                    round((proj[2] - proj[0]) - (ref[2] - ref[0]), 2),
                    round((proj[3] - proj[1]) - (ref[3] - ref[1]), 2)]
                row["status"] = "measured"
            else:
                row["status"] = "excluded_transition_or_no_reference_actor"
        rows.append(row)
    measured = [r["iou"] for r in rows if r["iou"] is not None]
    mean = round(float(np.mean(measured)), 5) if measured else 0.0
    minimum = round(float(np.min(measured)), 5) if measured else 0.0
    return {
        "schema": "bunker-rebuild/silhouette@1",
        "generated_by": "rebuild/scene/silhouette.py (render-free projection)",
        "frame": {"width": res[0], "height": res[1]},
        "hull_stride": stride,
        "source_hashes": {
            "blocking": hashlib.sha256(BLOCKING.read_bytes()).hexdigest(),
            "layout": hashlib.sha256(LAYOUT.read_bytes()).hexdigest(),
            "soldier_glb": actor.GLB_SHA256,
        },
        "targets": {"mean_iou": MEAN_IOU_TARGET, "min_iou": MIN_IOU_TARGET},
        "measured_shots": len(measured),
        "mean_iou": mean,
        "min_iou": minimum,
        "target_met": bool(measured and mean >= MEAN_IOU_TARGET and minimum >= MIN_IOU_TARGET),
        "honest_note": ("Only shots whose reference explicitly shows a soldier are scored; "
                        "shot 2/6/9 transitions and shot 4 set-only close-up are reported with "
                        "null IoU. Reference boxes are estimates derived from layout.json's "
                        "measured 2.15 s bbox plus breakdown.json framing measurements; t82 "
                        "coverage/cx/cy are full-frame gradient descriptors, used only as a "
                        "weak size prior. IMPORTANT: the provisional shot cameras were inverse-"
                        "fitted to the same reference box centre/height, so IoU validates that "
                        "the rigged hull, staging and camera agree with each other; it is NOT "
                        "an independent camera-solve or render-quality score. t5's independent "
                        "camera solve can replace camera/shots.json and this check re-runs. "
                        "No reference pixels were read."),
        "shots": rows,
    }


def main() -> int:
    report = evaluate()
    OUTPUT.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"output": str(OUTPUT), "mean_iou": report["mean_iou"],
                      "min_iou": report["min_iou"], "measured_shots": report["measured_shots"],
                      "target_met": report["target_met"]}, indent=1))
    for r in report["shots"]:
        print(f"shot {r['shot']:02d} pose={str(r['pose']):14s} iou={r['iou']} "
              f"ref={r['reference_box_px']} proj={r['projected_box_px']} "
              f"res={r['residual_px']} status={r['status']}")
    return 0 if report["target_met"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
