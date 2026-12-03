#!/usr/bin/env python3
"""Per-anchor descriptor solve for c08.

Camera keys are anchored at the gate's start/mid/end u, so the descriptor at
one anchor depends only on that anchor's keys.  Each anchor is therefore
solved independently: render a batch of single-frame probes at that anchor's
gate time and keep the framing whose (coverage, cx, cy) is closest to the
reference frame's.

Usage: python tmp/t87/solve.py <seed> <n_per_anchor> [base.json]
"""
import json
import math
import os
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "shorts" / "scripts"))
PROJ = ROOT / "tmp" / "t82" / "proj"
TAGS = ("start", "mid", "end")


def merge(dst, src):
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            merge(dst[k], v)
        else:
            dst[k] = v


def probe(rng, base_cam, tag):
    """One anchor's camera keys; the base framing stays fixed so the three
    anchors can be combined after they are solved independently."""
    idx = TAGS.index(tag)
    yaw = [0.0, 0.0, 0.0]
    lift = [0.0, 0.0, 0.0]
    rad = [0.0, 0.0, 0.0]
    pitch = [0.0, 0.0, 0.0]
    yaw[idx] = round(rng.uniform(-14.0, 14.0), 2)
    pitch[idx] = round(rng.uniform(-9.0, 9.0), 2)
    lift[idx] = round(rng.uniform(-0.45, 0.45), 3)
    rad[idx] = round(rng.uniform(-0.45, 0.35), 3)
    return {"camera": {"keys": {"yaw": yaw, "lift": lift, "rad": rad,
                                "pitch": pitch}}}


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 36
    base = json.loads(Path(sys.argv[3]).read_text()) if len(sys.argv) > 3 else {}
    rng = random.Random(seed)
    outdir = ROOT / "tmp" / "t87" / "solve"
    outdir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("TMPDIR", str(ROOT / "tmp" / "t87" / "bpy"))

    import shot_samples
    import picture_gate
    import blender_render

    job = json.loads((PROJ / "scene" / "blender.json").read_text())
    all_rows = shot_samples.gate_times(PROJ, job)
    params = json.loads((ROOT / "tmp" / "t87" / "params_t87.json").read_text())
    job = shot_samples.apply_params(job, params, all_rows)
    all_rows = shot_samples.gate_times(PROJ, job)
    times = {r["tag"]: r["time"] for r in all_rows if r["shot"] == "c08"}
    base_sc = [s for s in job["scenes"] if s["id"] == "c08"][0]
    ref = picture_gate.reference_video(PROJ)
    ov = picture_gate.overlay_mask(PROJ, ref)
    targets = {}
    for tag in TAGS:
        im = picture_gate.ref_frame(ref, float(times[tag]))
        targets[tag] = (picture_gate.descriptor(
            im, ov.boxes(float(times[tag]), im) if ov.active() else []), im)

    base_cam = json.loads(json.dumps(base.get("camera") or base_sc["camera"]))
    best = {}
    for tag in TAGS:
        cands = [probe(rng, base_cam, tag) for _ in range(n)]
        shots = []
        for i, ovr in enumerate(cands):
            sc = json.loads(json.dumps(base_sc))
            sc.get("camera", {}).pop("keys", None)
            for st in (sc.get("actor_states") or {}).values():
                st.pop("keys", None)
            merge(sc, base)
            merge(sc, ovr)
            shots.append({"out": str(outdir / ("%s_%03d.png" % (tag, i))),
                          "time": round(float(times[tag]), 3),
                          "scene": sc, "w": 720, "h": 1280})
        rc = blender_render.render(PROJ, job, shots, "", stills=True,
                                   workers=6)
        if rc != 0:
            raise SystemExit("render failed")
        tr = targets[tag][0]
        boxes = (ov.boxes(float(times[tag]), targets[tag][1])
                 if ov.active() else [])
        rows = []
        for i, ovr in enumerate(cands):
            im = picture_gate.load_bgr(str(outdir / ("%s_%03d.png"
                                                     % (tag, i))))
            d = picture_gate.descriptor(im, boxes)
            err = abs(d[0] - tr[0]) + abs(d[1] - tr[1]) + abs(d[2] - tr[2])
            rows.append({"i": i, "err": round(err, 4),
                         "desc": [round(v, 3) for v in d], "ovr": ovr})
        rows.sort(key=lambda r: r["err"])
        best[tag] = rows[0]
        print("%s target=(%.3f,%.3f,%.3f) best err=%.3f desc=%s" % (
            tag, tr[0], tr[1], tr[2], rows[0]["err"],
            rows[0]["desc"]), flush=True)

    out = {"camera": best["mid"]["ovr"]["camera"], "anchors": {
        t: best[t]["ovr"]["camera"] for t in TAGS}}
    (outdir / "solved.json").write_text(json.dumps(out, indent=1))
    print("SOLVED anchors", {t: best[t]["desc"] for t in TAGS}, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
