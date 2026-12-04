#!/usr/bin/env python3
"""t13 bounded g2 still renderer: ONE generated PNG per shot.

Reads only the t10 frozen PolyFork world builder/inputs, the t11 solved cameras
and staging, and g1's read-only actor rig.  No reference frame, extracted video
frame or image texture is ever loaded as a render input.  Every invocation is a
bounded, resumable chunk (default <= 300 s) and writes only under rebuild2/look.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path

LOOK = Path(__file__).resolve().parent
REBUILD2 = LOOK.parent
PROJECT = REBUILD2.parent
REBUILD1 = PROJECT / "rebuild"
SCENE = REBUILD2 / "scene"
CAMERA = REBUILD2 / "camera"
for extra in (SCENE, CAMERA, REBUILD1 / "scene"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

FRAME_BY_SHOT = {
    1: 6, 2: 130, 3: 174, 4: 230, 5: 293, 6: 362, 7: 521,
    8: 708, 9: 762, 10: 803, 11: 882, 12: 1013, 13: 1104, 14: 1161,
}
CONTRACT = REBUILD2 / "visual_contract.json"
BUDGET = REBUILD2 / "visual_budget.json"
PRE_STILL_EVIDENCE = LOOK / "evidence/pre_still_contract_check.json"
SHOTS = CAMERA / "shots2.json"
STAGING = CAMERA / "staging2.json"
WORLD_AUDIT = CAMERA / "evidence/build_audit2.json"
LAYOUT = REBUILD1 / "scene/layout.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_frozen_inputs() -> dict:
    """Fail closed if the g2 freeze changed after the pre-still check."""
    pre = json.loads(PRE_STILL_EVIDENCE.read_text())
    if int(pre["exit_code"]) != 0 or not pre["stdout"].strip():
        raise RuntimeError("pre-still contract check did not exit 0")
    stdout = json.loads(pre["stdout"])
    if not stdout.get("ok") or stdout.get("status") != "OK":
        raise RuntimeError("pre-still contract check status is not OK")
    for path, key in ((CONTRACT, "contract"), (BUDGET, "budget")):
        expected = pre["pre_check_file_sha256"][key]
        actual = sha256(path)
        if actual != expected:
            raise RuntimeError(f"frozen {path.name} changed: {actual} != {expected}")
    if stdout.get("changed_paths") or stdout.get("missing_paths"):
        raise RuntimeError("frozen contract paths changed or missing")
    return {
        "contract_sha256": sha256(CONTRACT),
        "budget_sha256": sha256(BUDGET),
        "pre_still_evidence_sha256": sha256(PRE_STILL_EVIDENCE),
        "shots2_sha256": sha256(SHOTS),
        "staging2_sha256": sha256(STAGING),
        "build_audit2_sha256": sha256(WORLD_AUDIT),
        "layout_sha256": sha256(LAYOUT),
    }


def parse_range(text: str) -> list[int]:
    result: list[int] = []
    for item in text.split(","):
        item = item.strip()
        if not item:
            continue
        if "-" in item:
            lo, hi = (int(x) for x in item.split("-", 1))
            result.extend(range(lo, hi + 1))
        else:
            result.append(int(item))
    shots = sorted(set(result))
    if not shots or any(s < 1 or s > 14 for s in shots):
        raise ValueError(f"shots must be within 1..14: {text}")
    return shots


def remove_new_objects(before: set) -> None:
    import bpy
    for ob in set(bpy.data.objects) - before:
        bpy.data.objects.remove(ob, do_unlink=True)


def make_camera(shot: dict, scene):
    import bpy
    from mathutils import Quaternion, Vector

    forward = Vector(shot["forward"]).normalized()
    solved = Vector(shot["look_at"]) - Vector(shot["position"])
    solved.normalize()
    if forward.dot(solved) < 0.999:
        raise RuntimeError(f"shot {shot['shot']}: stored forward != look_at")
    quat = forward.to_track_quat("-Z", "Y")
    if abs(float(shot.get("roll", 0.0))) > 1e-12:
        quat = quat @ Quaternion((0.0, 0.0, 1.0), math.radians(float(shot["roll"])))
    data = bpy.data.cameras.new(f"CAM_Shot_{shot['shot']:02d}")
    data.sensor_fit = "HORIZONTAL"
    data.sensor_width = 36.0
    data.lens = float(shot["lens_mm"])
    data.clip_start = 0.1
    data.clip_end = 1000.0
    cam = bpy.data.objects.new(data.name, data)
    scene.collection.objects.link(cam)
    cam.location = [float(v) for v in shot["position"]]
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = quat
    scene.camera = cam
    bpy.context.view_layer.update()
    actual = (cam.matrix_world.to_quaternion() @ Vector((0.0, 0.0, -1.0))).normalized()
    dot = float(actual.dot(solved))
    if dot < 0.999:
        raise RuntimeError(f"shot {shot['shot']}: Blender camera dot={dot:.6f}")
    return cam, dot


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--render-pass", dest="render_pass", type=int, required=True,
                        choices=(1, 2, 3))
    parser.add_argument("--shots", default="1-14")
    parser.add_argument("--out", default=str(LOOK / "stills"))
    parser.add_argument("--checkpoint", default=None)
    parser.add_argument("--max-seconds", type=float, default=300.0)
    if argv is None and "--" in sys.argv:
        argv = sys.argv[sys.argv.index("--") + 1:]
    args = parser.parse_args(argv)

    started = time.monotonic()
    deadline = started + min(float(args.max_seconds), 300.0)
    inputs = verify_frozen_inputs()
    import bpy
    import actor
    import build_real_set

    shots_doc = json.loads(SHOTS.read_text())
    staging_doc = json.loads(STAGING.read_text())
    by_shot = {int(s["shot"]): s for s in shots_doc["shots"]}
    staged = {int(s["shot"]): s for s in staging_doc["shots"]}
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    checkpoint = (Path(args.checkpoint).resolve() if args.checkpoint
                  else LOOK / "evidence" / f"render_pass_{args.render_pass:02d}.json")
    checkpoint.parent.mkdir(parents=True, exist_ok=True)
    record = {"pass": args.render_pass, "inputs": inputs, "shots": {}, "done": [],
              "resolution": [720, 1280], "engine": "BLENDER_EEVEE",
              "samples": 16, "shot_range": args.shots, "limit_seconds": args.max_seconds}
    if checkpoint.exists():
        record = json.loads(checkpoint.read_text())
        if record.get("inputs") != inputs:
            raise RuntimeError("checkpoint inputs changed; refusing to mix frozen states")

    bundle, raw_layout = build_real_set.load_inputs()
    audit = {"layout_sha256": inputs["layout_sha256"],
             "manifest_sha256": bundle["manifest_sha256"],
             "manifest_assets": bundle["manifest"]["assets"]}
    world = build_real_set.build_world(bundle["by_id"], json.loads(LAYOUT.read_text()), audit)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 720, 1280
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 16

    cam, dot = make_camera(by_shot[1], scene)  # keep one camera object for the chunk
    selected = parse_range(args.shots)
    print("RENDER_CHUNK", json.dumps({"pass": args.render_pass, "shots": selected,
                                      "world_placements": world["placement_count"],
                                      "world_sha256": sha256(SHOTS),
                                      "deadline_s": round(args.max_seconds, 1)},
                                     sort_keys=True), flush=True)

    for shot_id in selected:
        if time.monotonic() >= deadline:
            print("BOUNDED_STOP", json.dumps({"after_shot": shot_id,
                                              "done": len(record["done"])}), flush=True)
            checkpoint.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
            return 3
        frame = FRAME_BY_SHOT[shot_id]
        target = out_dir / f"f_{frame:05d}.png"
        prior = record["shots"].get(str(shot_id))
        if target.is_file() and prior and prior.get("exit_code") == 0 \
                and prior.get("png_sha256") == sha256(target):
            print("SKIP_DONE", json.dumps({"shot": shot_id, "path": str(target),
                                           "sha256": prior["png_sha256"]}), flush=True)
            continue
        before = set(bpy.data.objects)
        shot = by_shot[shot_id]
        camera_dot = make_camera(shot, scene)[1]
        placed = []
        for stage in staged[shot_id].get("actors", []):
            built = actor.build_actor_bpy(colour=stage["id"], pose=stage["pose"],
                                          location=stage["position_mid"], yaw_deg=0.0)
            placed.append({"id": stage["id"], "pose": stage["pose"],
                           "position_mid": stage["position_mid"],
                           "height_m": stage["height_m"],
                           "meshes": len(built["meshes"])})
        scene.render.filepath = str(target)
        t0 = time.monotonic()
        bpy.ops.render.render(write_still=True)
        elapsed = time.monotonic() - t0
        ok = target.is_file() and target.stat().st_size > 1000
        entry = {"shot": shot_id, "frame": frame, "path": str(target),
                 "bytes": target.stat().st_size if target.is_file() else 0,
                 "png_sha256": sha256(target) if ok else None,
                 "camera_position": shot["position"], "lens_mm": shot["lens_mm"],
                 "roll_deg": shot.get("roll_deg"),
                 "camera_dot_solved": camera_dot,
                 "landmark_rms_px": shot.get("landmark_rms_px"),
                 "actors": placed, "seconds": round(elapsed, 3),
                 "exit_code": 0 if ok else 1}
        record["shots"][str(shot_id)] = entry
        if ok:
            if shot_id not in record["done"]:
                record["done"].append(shot_id)
            record["done"] = sorted(record["done"])
        checkpoint.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        print("STILL", json.dumps(entry, sort_keys=True), flush=True)
        remove_new_objects(before)
        # make_camera created a camera after `before`; restore a fresh one for next shot.
        cam, _ = make_camera(by_shot[min(shot_id + 1, 14)], scene)

    done = {s for s in selected if str(s) in record["shots"]
            and record["shots"][str(s)].get("exit_code") == 0}
    return 0 if selected and done == set(selected) else 1


if __name__ == "__main__":
    raise SystemExit(main())
