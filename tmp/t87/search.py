#!/usr/bin/env python3
"""Random + local search for a c08 structural framing that meets the gate.

Only c08 scene fields are varied (camera base + per-anchor keys, actor z lift,
foreground cover blocks).  Score is the gate's own two_time_consistency plus a
continuous margin term used only to steer the search.

Usage: python tmp/t87/search.py <rounds> <seed>
Writes tmp/t87/search/round_<n>.json and tmp/t87/search/best.json.
"""
import json
import os
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "shorts" / "scripts"))
PROJ = ROOT / "tmp" / "t82" / "proj"
TAGS = ("start", "mid", "end")
TOL = (0.01, 0.02, 0.02)


def merge(dst, src):
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            merge(dst[k], v)
        else:
            dst[k] = v


def candidate(rng, base=None):
    """A candidate override dict.  Keys are anchored at the gate's u."""
    r = rng.uniform
    if base is None:
        c = {
            "camera": {
                "at": [round(r(-0.2, 0.6), 2), round(r(0.1, 1.2), 2),
                       round(r(0.5, 1.05), 2)],
                "az": round(r(1.25, 1.75), 3),
                "rad": round(r(3.2, 4.8), 3),
                "dy": round(r(1.2, 2.0), 3),
                "fov": round(r(32, 38), 1),
                "keys": {
                    "yaw": [round(r(-8, 8), 2), 0.0, round(r(-8, 8), 2)],
                    "lift": [round(r(-0.35, 0.35), 3), 0.0,
                             round(r(-0.35, 0.35), 3)],
                    "rad": [round(r(-0.25, 0.25), 3), 0.0,
                            round(r(-0.25, 0.25), 3)],
                },
            },
            "actor_states": {
                "blue": {"at": [-0.825, -0.438, round(r(-0.5, 0.0), 3)]},
                "red": {"at": [1.075, -0.438, round(r(-1.2, -0.7), 3)]},
            },
        }
    else:
        c = json.loads(json.dumps(base))
        cam = c["camera"]
        for k, step in (("az", 0.08), ("rad", 0.25), ("dy", 0.12),
                        ("fov", 1.5)):
            cam[k] = round(cam[k] + rng.uniform(-step, step), 3)
        for i in range(3):
            cam["at"][i] = round(cam["at"][i] + rng.uniform(-0.15, 0.15), 3)
        k = cam["keys"]
        for name, step in (("yaw", 3.0), ("lift", 0.12), ("rad", 0.1)):
            for i in (0, 2):
                k[name][i] = round(k[name][i] + rng.uniform(-step, step), 3)
        for aid, step in (("blue", 0.15), ("red", 0.15)):
            c["actor_states"][aid]["at"][2] = round(
                c["actor_states"][aid]["at"][2] + rng.uniform(-step, step), 3)
    # keep authored base motion constant so the keys own the track
    for name in ("az1", "rad1", "dy1", "fov1"):
        c["camera"].pop(name, None)
    return c


def score(gen_desc, ref_desc):
    """hits (sign+magnitude per two_time rule) and a continuous margin."""
    hits, margin = 0, 0.0
    for i in range(2):
        for k in range(3):
            a = gen_desc[i + 1][k] - gen_desc[i][k]
            b = ref_desc[i + 1][k] - ref_desc[i][k]
            tol = TOL[k]
            ok = ((abs(a) <= tol and abs(b) <= tol)
                  or (a > tol and b > tol) or (a < -tol and b < -tol))
            hits += 1 if ok else 0
            if b > tol:
                margin += max(-1.0, min(1.0, a / (3 * tol)))
            elif b < -tol:
                margin += max(-1.0, min(1.0, -a / (3 * tol)))
            else:
                margin += max(-1.0, min(1.0, 1 - abs(a) / (3 * tol)))
    return hits, margin


def run_round(round_i, cands, outdir, job, base_sc, times, refs, boxes, dr):
    import picture_gate
    import blender_render

    shots = []
    for i, ovr in enumerate(cands):
        sc = json.loads(json.dumps(base_sc))
        sc.get("camera", {}).pop("keys", None)
        for st in (sc.get("actor_states") or {}).values():
            st.pop("keys", None)
        merge(sc, ovr)
        for tag in TAGS:
            shots.append({"out": str(outdir / ("r%02d_%03d_%s.png"
                                               % (round_i, i, tag))),
                          "time": round(float(times[tag]), 3),
                          "scene": sc, "w": 720, "h": 1280})
    rc = blender_render.render(PROJ, job, shots, "", stills=True, workers=6)
    if rc != 0:
        raise SystemExit("render failed")
    rows = []
    for i, ovr in enumerate(cands):
        gen = [picture_gate.load_bgr(str(outdir / ("r%02d_%03d_%s.png"
                                                   % (round_i, i, tag))))
               for tag in TAGS]
        dg = [picture_gate.descriptor(g, b) for g, b in zip(gen, boxes)]
        t = picture_gate.two_time_consistency(gen, refs, ref_boxes=boxes)
        h, m = score(dg, dr)
        rows.append({"i": i, "hits": h, "margin": round(m, 3),
                     "score": t["score"],
                     "desc": [[round(v, 3) for v in d] for d in dg],
                     "ovr": ovr})
    rows.sort(key=lambda r: (-r["hits"], -r["margin"]))
    return rows


def main():
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 24
    rng = random.Random(seed)
    outdir = ROOT / "tmp" / "t87" / "search"
    outdir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("TMPDIR", str(ROOT / "tmp" / "t87" / "bpy"))

    import shot_samples
    import picture_gate

    job = json.loads((PROJ / "scene" / "blender.json").read_text())
    all_rows = shot_samples.gate_times(PROJ, job)
    params = json.loads((ROOT / "tmp" / "t87" / "params_t87.json").read_text())
    job = shot_samples.apply_params(job, params, all_rows)
    all_rows = shot_samples.gate_times(PROJ, job)
    times = {r["tag"]: r["time"] for r in all_rows if r["shot"] == "c08"}
    base_sc = [s for s in job["scenes"] if s["id"] == "c08"][0]
    ref = picture_gate.reference_video(PROJ)
    ov = picture_gate.overlay_mask(PROJ, ref)
    refs, boxes = [], []
    for tag in TAGS:
        im = picture_gate.ref_frame(ref, float(times[tag]))
        refs.append(im)
        boxes.append(ov.boxes(float(times[tag]), im) if ov.active() else [])
    dr = [picture_gate.descriptor(im, b) for im, b in zip(refs, boxes)]
    print("REF", ["%.3f,%.3f,%.3f" % d for d in dr], flush=True)

    best = None
    cands = [candidate(rng) for _ in range(n)]
    for r in range(rounds):
        rows = run_round(r, cands, outdir, job, base_sc, times, refs, boxes,
                         dr)
        (outdir / ("round_%02d.json" % r)).write_text(
            json.dumps(rows, indent=1))
        for row in rows[:4]:
            print("R%d %03d hits=%d margin=%.3f desc=%s" % (
                r, row["i"], row["hits"], row["margin"],
                " ".join("(%.3f,%.3f,%.3f)" % tuple(d)
                         for d in row["desc"])), flush=True)
        if best is None or (rows[0]["hits"], rows[0]["margin"]) > (
                best["hits"], best["margin"]):
            best = rows[0]
        (outdir / "best.json").write_text(json.dumps(best, indent=1))
        print("BEST hits=%d margin=%.3f" % (best["hits"], best["margin"]),
              flush=True)
        if best["hits"] >= 5:
            break
        # next round: local perturbations around the top rows
        cands = [candidate(rng, rows[j]["ovr"])
                 for j in range(min(4, len(rows))) for _ in range(n // 4)]
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
