#!/usr/bin/env python3
"""Render+score a batch of c08 candidates in one Blender pool.

Candidate = partial c08 scene overrides (camera/set/actor_states) merged over
the project's base job with the c08 params entry cleared.  Every candidate
gets the gate's own start/mid/end times; picture_gate.two_time_consistency is
the score (same instrument the gate uses).

Usage: python tmp/t87/batch.py <candidates.json> <label> [workers]
"""
import json
import os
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


def main():
    cands = json.loads(Path(sys.argv[1]).read_text())
    label = sys.argv[2] if len(sys.argv) > 2 else "batch"
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    os.environ.setdefault("TMPDIR", str(ROOT / "tmp" / "t87" / "bpy"))
    Path(os.environ["TMPDIR"]).mkdir(parents=True, exist_ok=True)

    import shot_samples
    import picture_gate
    import blender_render

    import common
    job, params, all_rows = common.build(PROJ, ROOT / "tmp" / "t87" / "params_t87.json")
    times = {r["tag"]: r["time"] for r in all_rows if r["shot"] == "c08"}
    base_sc = [s for s in job["scenes"] if s["id"] == "c08"][0]

    ref = picture_gate.reference_video(PROJ)
    ov = picture_gate.overlay_mask(PROJ, ref)
    refs, boxes = [], []
    for tag in TAGS:
        r = picture_gate.ref_frame(ref, float(times[tag]))
        refs.append(r)
        boxes.append(ov.boxes(float(times[tag]), r) if ov.active() else [])
    dr = [picture_gate.descriptor(r, b) for r, b in zip(refs, boxes)]

    outdir = ROOT / "tmp" / "t87" / label
    outdir.mkdir(parents=True, exist_ok=True)
    shots = []
    for i, ovr in enumerate(cands):
        sc = json.loads(json.dumps(base_sc))
        sc.pop("keys", None)
        sc.get("camera", {}).pop("keys", None)
        for st in (sc.get("actor_states") or {}).values():
            st.pop("keys", None)
        merge(sc, ovr)
        for tag in TAGS:
            out = outdir / ("c%03d_%s.png" % (i, tag))
            shots.append({"out": str(out), "time": round(float(times[tag]), 3),
                          "scene": sc, "w": 720, "h": 1280})
    rc = blender_render.render(PROJ, job, shots, "", stills=True,
                               workers=workers)
    if rc != 0:
        print("RENDER fail", rc)
        return 1

    print("ref desc", ["%.3f,%.3f,%.3f" % d for d in dr])
    rows = []
    for i, ovr in enumerate(cands):
        gen = [picture_gate.load_bgr(str(outdir / ("c%03d_%s.png" % (i, tag))))
               for tag in TAGS]
        dg = [picture_gate.descriptor(g, b) for g, b in zip(gen, boxes)]
        t = picture_gate.two_time_consistency(gen, refs, ref_boxes=boxes)
        ssims = [picture_gate.compare(str(outdir / ("c%03d_%s.png" % (i, tag))),
                                      ref, float(times[tag]))["ssim"]
                 for tag in TAGS]
        rows.append({"i": i, "hits": t["hits"], "score": round(t["score"], 3),
                     "desc": [[round(v, 3) for v in d] for d in dg],
                     "detail": t["detail"], "ssim": [round(v, 3) for v in ssims],
                     "ovr": ovr})
    rows.sort(key=lambda r: (-r["hits"], -sum(r["ssim"])))
    for r in rows:
        print("%03d hits=%d ssim=%s desc=%s" % (r["i"], r["hits"], r["ssim"],
              " ".join("(%.3f,%.3f,%.3f)" % tuple(d) for d in r["desc"])))
        print("     gen-d:", " ".join("%s%s=%+.3f/%+.3f" % (
            "01" if d["interval"] == "0->1" else "12", d["metric"][0],
            d["gen"], d["ref"]) for d in r["detail"]))
    (outdir / "result.json").write_text(json.dumps(rows, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
