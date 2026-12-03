#!/usr/bin/env python3
"""Sweep the c08 start anchor's keys only (mid/end already meet d12).

Usage: python tmp/t87/start_sweep.py <base.json> <tag=start>
"""
import itertools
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
    base = json.loads(Path(sys.argv[1]).read_text())
    tag = sys.argv[2] if len(sys.argv) > 2 else "start"
    outdir = ROOT / "tmp" / "t87" / "sweep5"
    outdir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("TMPDIR", str(ROOT / "tmp" / "t87" / "bpy"))
    import shot_samples
    import picture_gate
    import blender_render

    import common
    job, _, all_rows = common.build(PROJ, ROOT / "tmp" / "t87" / "params_t87.json")
    times = {r["tag"]: r["time"] for r in all_rows if r["shot"] == "c08"}
    base_sc = [s for s in job["scenes"] if s["id"] == "c08"][0]
    ref = picture_gate.reference_video(PROJ)
    ov = picture_gate.overlay_mask(PROJ, ref)
    idx = ("start", "mid", "end").index(tag)
    im = picture_gate.ref_frame(ref, float(times[tag]))
    box = ov.boxes(float(times[tag]), im) if ov.active() else []
    tgt = picture_gate.descriptor(im, box)
    print("target", ["%.3f" % v for v in tgt], flush=True)

    grid = []
    for yaw, lift, rad in itertools.product(
            (65, 75, 85, 95), (0.0, 0.15, 0.3), (0.35, 0.55, 0.75, 0.95)):
        grid.append((yaw, lift, rad))
    shots, cands = [], []
    for i, (yaw, lift, rad) in enumerate(grid):
        sc = json.loads(json.dumps(base_sc))
        sc.get("camera", {}).pop("keys", None)
        for st in (sc.get("actor_states") or {}).values():
            st.pop("keys", None)
        merge(sc, json.loads(json.dumps(base)))
        cam = sc["camera"].setdefault("keys", {})
        for name in ("yaw", "lift", "rad", "pitch"):
            cam.setdefault(name, [0.0, 0.0, 0.0])
        cam["yaw"][idx] = float(yaw)
        cam["lift"][idx] = float(lift)
        cam["rad"][idx] = float(rad)
        cam["pitch"][idx] = 0.0
        cands.append((yaw, lift, rad))
        shots.append({"out": str(outdir / ("s%03d.png" % i)),
                      "time": round(float(times[tag]), 3), "scene": sc,
                      "w": 720, "h": 1280})
    rc = blender_render.render(PROJ, job, shots, "", stills=True, workers=6)
    if rc != 0:
        raise SystemExit("render failed")
    rows = []
    for i, (yaw, lift, rad) in enumerate(cands):
        d = picture_gate.descriptor(
            picture_gate.load_bgr(str(outdir / ("s%03d.png" % i))), box)
        err = abs(d[0] - tgt[0]) + abs(d[1] - tgt[1]) + abs(d[2] - tgt[2])
        rows.append({"yaw": yaw, "lift": lift, "rad": rad,
                     "desc": [round(v, 3) for v in d], "err": round(err, 3)})
    rows.sort(key=lambda r: r["err"])
    for r in rows[:12]:
        print("yaw=%4d lift=%+.2f rad=%+.2f desc=%.3f,%.3f,%.3f err=%.3f"
              % (r["yaw"], r["lift"], r["rad"], *r["desc"], r["err"]),
              flush=True)
    (outdir / "result_%s.json" % tag).write_text(json.dumps(rows, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
