#!/usr/bin/env python3
"""c08-only measurement loop (worktree-local, gate instrument unmodified).

Renders the gate's own start/mid/end times for c08 through blender_render and
scores them with picture_gate.evaluate(acceptance="two_time").  A trial file
holds only the c08 scene overrides: {"camera": {...}, "set": {...},
"actor_states": {...}} -- nothing else in the job is touched.

Usage: /workspace/venv/bin/python tmp/t87/c08_try.py <trial.json> <label>
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "shorts" / "scripts"))

PROJ = ROOT / "tmp" / "t82" / "proj"


def merge(dst, src):
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            merge(dst[k], v)
        else:
            dst[k] = v


def main():
    trial = Path(sys.argv[1]).resolve()
    label = sys.argv[2] if len(sys.argv) > 2 else trial.stem
    os.environ.setdefault("TMPDIR", str(ROOT / "tmp" / "t87" / "bpy"))
    Path(os.environ["TMPDIR"]).mkdir(parents=True, exist_ok=True)

    import shot_samples
    import picture_gate
    import blender_render

    job = json.loads((PROJ / "scene" / "blender.json").read_text())
    ov = json.loads(trial.read_text())
    for sc in job["scenes"]:
        if sc["id"] == "c08":
            merge(sc, ov)
    import common
    job, params, all_rows = common.build(PROJ, os.environ.get(
        "C08_PARAMS", str(ROOT / "tmp" / "t87" / "params_t87.json")))
    rows = [r for r in all_rows if r["shot"] == "c08"]
    outdir = ROOT / "tmp" / "t87" / label
    outdir.mkdir(parents=True, exist_ok=True)
    rc = shot_samples.render(PROJ, job, rows, outdir)
    if rc != 0:
        print("RENDER fail rc", rc)
        return 1
    shot_samples.write_manifest(rows, outdir, outdir / "samples.json")
    manifest = json.loads((outdir / "samples.json").read_text())
    ref = picture_gate.reference_video(PROJ)
    rep = picture_gate.evaluate(manifest["samples"], ref,
                                overlay=picture_gate.overlay_mask(PROJ, ref),
                                acceptance=picture_gate.ACCEPTANCE_TWO_TIME)
    print("TRIAL", label)
    for s in rep["samples"]:
        print("  %-5s t=%.2f ssim=%.4f edge=%.4f" %
              (s["tag"], s["ref_t"], s["ssim"], s["edge"]))
    t = rep["two_time"][0]
    print("  two_time %.3f (%d/%d)" % (t["score"], t["hits"], t["checks"]))
    for d in t["detail"]:
        print("   %s %-8s gen=%+.4f ref=%+.4f %s" %
              (d["interval"], d["metric"], d["gen"], d["ref"],
               "ok" if d["ok"] else "MISS"))
    # descriptors for orientation
    boxes = []
    refs = []
    gens = []
    for s in rep["samples"]:
        gens.append(picture_gate.load_bgr(s["still"]))
        r = picture_gate.ref_frame(ref, float(s["ref_t"]))
        refs.append(r)
        boxes.append(picture_gate.overlay_mask(PROJ, ref).boxes(
            float(s["ref_t"]), r))
    for tag, g, r, b in zip(("start", "mid", "end"), gens, refs, boxes):
        dg = picture_gate.descriptor(g, b)
        dr = picture_gate.descriptor(r, b)
        print("  desc %-5s gen=(%.3f, %.3f, %.3f) ref=(%.3f, %.3f, %.3f)"
              % (tag, *dg, *dr))
    print("  gating:", rep["gating"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
