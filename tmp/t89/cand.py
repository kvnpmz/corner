#!/usr/bin/env python3
"""Render+score candidate c13/c14 restagings with the gate's own instrument.

Candidate JSON is a list of entries:
  {"name": "...", "sid": "c14",
   "base": {<camera base overrides for the t84 base merge>},
   "keys": {"camera": {...}, "actors": {...}},   # per-shot gate-anchored keys
   "scene": {<raw scene patch: camera/actor_states/set>}}

Every candidate gets the gate's own start/mid/end times for its shot;
picture_gate.two_time_consistency is the score (same instrument as the gate).
Worktree-local output under tmp/t89.

Usage: python tmp/t89/cand.py <candidates.json> <label> [workers]
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tmp" / "t87"))
sys.path.insert(0, str(ROOT / "shorts" / "scripts"))
PROJ = ROOT / "tmp" / "t82" / "proj"
PARAMS = ROOT / "tmp" / "t87" / "params_t87.json"

TAGS = ("start", "mid", "end")


def merge(dst, src):
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            merge(dst[k], v)
        else:
            dst[k] = v


def main():
    cands = json.loads(Path(sys.argv[1]).read_text())
    label = sys.argv[2] if len(sys.argv) > 2 else "cand"
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    os.environ.setdefault("TMPDIR", str(ROOT / "tmp" / "t89" / "bpy"))
    Path(os.environ["TMPDIR"]).mkdir(parents=True, exist_ok=True)

    import common
    import shot_samples
    import picture_gate as pg

    params = json.loads(PARAMS.read_text())
    ref = pg.reference_video(PROJ)
    ov = pg.overlay_mask(PROJ, ref)

    outdir = ROOT / "tmp" / "t89" / label
    outdir.mkdir(parents=True, exist_ok=True)
    results = []
    for cand in cands:
        sid = cand["sid"]
        p = json.loads(json.dumps(params))
        base = dict(p.get("base") or {})
        merge(base.setdefault(sid, {}), cand.get("base") or {})
        p["base"] = base
        p["shots"][sid] = cand.get("keys") or {}
        job = json.loads((PROJ / "scene" / "blender.json").read_text())
        job = common.merge_base(job, p["base"])
        rows = shot_samples.gate_times(PROJ, job)
        job = shot_samples.apply_params(job, p, rows)
        if cand.get("scene"):
            for sc in job["scenes"]:
                if str(sc.get("id")) == sid:
                    merge(sc, cand["scene"])
        rows = [r for r in shot_samples.gate_times(PROJ, job) if r["shot"] == sid]
        cdir = outdir / cand["name"]
        cdir.mkdir(parents=True, exist_ok=True)
        shots = shot_samples.build_shots(job, rows, cdir)
        rc = __import__("blender_render").render(PROJ, job, shots, stills=True,
                                                 workers=min(workers, 3))
        if rc != 0:
            print("%-28s RENDER fail %s" % (cand["name"], rc))
            continue
        gen, dref, boxes, gmean = [], [], [], []
        for r in rows:
            im = pg.load_bgr(str(cdir / ("%s_%s.png" % (sid, r["tag"]))))
            rf = pg.ref_frame(ref, float(r["time"]))
            b = ov.boxes(float(r["time"]), rf) if ov.active() else []
            gen.append(im)
            dref.append(rf)
            boxes.append(b)
            gmean.append(pg.gradient(im).mean())
        res = pg.two_time_consistency(gen, dref, ref_boxes=boxes)
        dg = [pg.descriptor(x, b) for x, b in zip(gen, boxes)]
        miss = ["%s/%s g%+.3f r%+.3f" % (d["interval"], d["metric"],
                                         d["gen"], d["ref"])
                for d in res["detail"] if not d["ok"]]
        results.append({"name": cand["name"], "sid": sid, **res})
        print("%-28s %s score=%.3f (%d/6) gmean=%.1f  desc=%s"
              % (cand["name"], sid, res["score"], res["hits"],
                 sum(gmean) / 3.0,
                 " ".join("(%.3f %.3f %.3f)" % d for d in dg)))
        for m in miss:
            print("     MISS", m)
    (outdir / "results.json").write_text(json.dumps(results, indent=1))
    best = sorted(results, key=lambda r: -r["score"])[:5]
    print("BEST", [(b["name"], b["score"]) for b in best])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
