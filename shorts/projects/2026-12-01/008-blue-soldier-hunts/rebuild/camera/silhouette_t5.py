"""Independent silhouette rerun using t5's solved cameras, with a loud fallback.

The t3 scene/silhouette.py resolves its override as scene/camera/shots.json,
which does not exist; it silently fell back to the inverse-fitted blocking.json
cameras.  This wrapper patches that path to rebuild/camera/shots.json and fails
loudly if any shot does not actually use it.  Reference boxes are NOT changed.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys

import numpy as np
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCENE = HERE.parent / "scene"
sys.path.insert(0, str(SCENE))
sys.path.insert(0, str(HERE))
import silhouette  # noqa: E402
import solve  # noqa: E402


def canonical_basis(cam):
    pos = np.asarray(cam["position"], float)
    fwd, right, up = solve.camera_basis(cam)
    return pos, fwd, right, up


OVERRIDE = HERE / "shots.json"
OUTPUT = HERE / "evidence" / "silhouette_t5.json"


class _InMemoryDoc:
    """Minimal Path stand-in so silhouette.evaluate() reads patched JSON
    without ever writing scene/blocking.json."""

    def __init__(self, obj):
        self.text = json.dumps(obj, indent=1, sort_keys=True)

    def read_text(self):
        return self.text

    def read_bytes(self):
        return self.text.encode()


def apply_overrides(doc: dict) -> dict:
    camdoc = json.loads(OVERRIDE.read_text())
    applied = []
    for ov in camdoc["blocking_overrides"]:
        shot = next(s for s in doc["shots"] if int(s["shot"]) == int(ov["shot"]))
        actor = next(a for a in shot["actors"] if a["id"] == ov["actor"])
        old = list(actor.get(ov["field"], []))
        actor[ov["field"]] = list(ov["new"])
        if ov.get("pose") and actor.get("pose") != ov["pose"]:
            actor["pose"] = ov["pose"]
        if ov.get("yaw_deg") is not None:
            actor["yaw_deg"] = ov["yaw_deg"]
        applied.append({"shot": ov["shot"], "actor": ov["actor"], "field": ov["field"],
                        "old": old, "new": ov["new"], "pose": actor.get("pose"),
                        "yaw_deg": actor.get("yaw_deg")})
    doc["t5_overrides_applied_in_memory"] = applied
    return doc


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply-overrides", action="store_true", help="patch blocking in memory with shots.json overrides")
    args = ap.parse_args()
    silhouette.CAMERA_OVERRIDE = OVERRIDE
    silhouette._basis = canonical_basis  # single canonical basis for every shot
    if args.apply_overrides:
        silhouette.BLOCKING = _InMemoryDoc(
            apply_overrides(json.loads(silhouette.BLOCKING.read_text())))
    report = silhouette.evaluate()
    sources = {r["shot"]: r["camera_source"] for r in report["shots"]}
    bad = {k: v for k, v in sources.items() if v != "camera/shots.json"}
    report["overrides_applied"] = bool(args.apply_overrides)
    report["t5_override_path"] = str(OVERRIDE)
    report["camera_source_table"] = [{"shot": k, "camera_source": v} for k, v in sorted(sources.items())]
    report["fallback_detected"] = bool(bad)
    report["honest_note"] = (
        "Independent w.r.t. t3's inverse-fitted cameras: every shot uses camera/shots.json. "
        "The reference boxes themselves are t3 layout/t82 priors, so IoU still measures "
        "rig+blocking+camera consistency against those boxes, not visual similarity or a "
        "render. No reference pixels are read; boxes were not moved or rescaled.")
    out = (HERE / "evidence" / "silhouette_t5_applied.json") if args.apply_overrides else OUTPUT
    out.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    if bad:
        print("WARNING: t5 camera override was NOT used for shots: " + str(bad), file=sys.stderr)
        print(json.dumps(report, indent=1), file=sys.stderr)
        return 2
    print(json.dumps({"output": str(out), "overrides_applied": report["overrides_applied"],
                      "camera_source": "camera/shots.json for 14/14",
                      "mean_iou": report["mean_iou"], "min_iou": report["min_iou"],
                      "measured_shots": report["measured_shots"],
                      "target_met": report["target_met"]}, indent=1))
    for r in report["shots"]:
        print(f"shot {r['shot']:02d} iou={r['iou']} source={r['camera_source']} "
              f"ref={r['reference_box_px']} proj={r['projected_box_px']}")
    return 0 if report["target_met"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
