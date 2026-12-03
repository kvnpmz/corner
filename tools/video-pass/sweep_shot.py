#!/usr/bin/env python3
"""Sweep candidate overlays for one shot through one Blender pool and the gate.

The sweep carries no video, shot, project, params or threshold constants of its
own: every input comes from the command line, so the same command works for any
shot in any project that uses the same renderer and gate.

    sweep_shot.py --shot c13 --candidates cands.json --params params.json \\
        --project <proj> --outdir <worktree>/tmp/sweep13 --workers 6

It renders only that shot's gate start/mid/end samples at the exact gate times,
batches every candidate through a single ``blender_render.render`` pool, and
scores the stills with the frozen ``picture_gate.two_time_consistency``
instrument (thresholds and tolerance are read, never set). Ranking is the
gate's own hit count, ties broken by mean SSIM.

Generated stills are cached under ``--outdir/cache`` keyed by
(scene JSON, time, GLB sha, renderer sha), so a rerun of the same command is a
pure cache hit. The reference video is only read by the gate; no reference
frame is ever copied or linked into an output. Every write stays inside the
worktree that holds this script (``TMPDIR`` included).

Candidate file: a JSON list (or ``{"candidates": [...]}``) of shot-scene
overlays, deep-merged into the shot's built scene. ``"$name"`` labels a
candidate and ``"$clear"`` lists dotted paths to drop before the merge, e.g.
``{"$clear": ["camera.keys"], "camera": {"at": [0.2, 1.0, 0.0]}}``.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

TOOL_ROOT = Path(__file__).resolve().parent
WORKTREE = TOOL_ROOT.parents[1]
TAGS = ("start", "mid", "end")
CACHE_VERSION = "v1"


def now() -> float:
    return time.monotonic()


def sha_file(path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_json(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def write_json(path, data) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=1), encoding="utf-8")


def resolve(value: str) -> Path:
    return Path(str(value)).expanduser().resolve()


def inside_worktree(path: Path) -> Path:
    p = Path(path).resolve()
    try:
        p.relative_to(WORKTREE)
    except ValueError:
        raise SystemExit("refusing to write outside the worktree %s: %s"
                         % (WORKTREE, p))
    return p


def deep_merge(dst: dict, src: dict) -> dict:
    for key, value in src.items():
        if isinstance(value, dict) and isinstance(dst.get(key), dict):
            deep_merge(dst[key], value)
        else:
            dst[key] = copy.deepcopy(value)
    return dst


def drop_path(obj: dict, dotted: str) -> None:
    parts = [p for p in str(dotted).split(".") if p]
    cur = obj
    for part in parts[:-1]:
        nxt = cur.get(part)
        if not isinstance(nxt, dict):
            return
        cur = nxt
    if parts:
        cur.pop(parts[-1], None)


def apply_candidate(scene: dict, cand: dict) -> dict:
    out = copy.deepcopy(scene)
    for path in cand.get("$clear") or ():
        drop_path(out, path)
    patch = {k: v for k, v in cand.items() if not str(k).startswith("$")}
    return deep_merge(out, patch)


def candidate_list(data) -> list:
    if isinstance(data, list):
        cands = data
    elif isinstance(data, dict) and isinstance(data.get("candidates"), list):
        cands = data["candidates"]
    else:
        raise SystemExit("candidates file must be a list or {candidates: [...]}")
    return [c if isinstance(c, dict) else {"$name": str(c)} for c in cands]


def import_pipeline(scripts_dir: Path):
    path = str(scripts_dir)
    if path in sys.path:
        sys.path.remove(path)
    sys.path.insert(0, path)
    import picture_gate as pg
    import shot_samples as ss
    import blender_render as br
    return pg, ss, br


BASE_KEYS = ("az", "az1", "rad", "rad1", "dy", "dy1", "fov", "fov1")


def merge_base(job: dict, base: dict) -> dict:
    job = copy.deepcopy(job)
    for sc in job.get("scenes") or []:
        patch = (base or {}).get(str(sc.get("id"))) or {}
        cam = sc.setdefault("camera", {})
        for key in BASE_KEYS:
            if key in patch:
                cam[key] = float(patch[key])
        if "at" in patch:
            cam["at"] = [float(v) for v in patch["at"]]
    return job


def build_job(ss, proj: Path, params_path: Path):
    params = load_json(params_path, None)
    if not isinstance(params, dict):
        raise SystemExit("cannot read params: %s" % params_path)
    job = ss.load_json(proj / "scene" / "blender.json")
    if not job:
        raise SystemExit("no scene/blender.json in %s" % proj)
    job = merge_base(job, params.get("base") or {})
    rows = ss.gate_times(proj, job)
    job = ss.apply_params(job, params, rows)
    rows = ss.gate_times(proj, job)
    return job, params, rows


def shot_rows(rows: list, sid: str) -> dict:
    got = {}
    for row in rows:
        if str(row["shot"]) == sid:
            got[str(row["tag"])] = row
    missing = [t for t in TAGS if t not in got]
    if missing:
        raise SystemExit("shot %s has no gate sample for %s"
                         % (sid, ", ".join(missing)))
    return got


def shot_scene(job: dict, sid: str) -> dict:
    for sc in job.get("scenes") or []:
        if str(sc.get("id")) == sid:
            return sc
    raise SystemExit("shot %s not in scene/blender.json" % sid)


def cache_key(scene: dict, t: float, glb_sha: str, render_sha: str) -> str:
    blob = json.dumps(scene, sort_keys=True, separators=(",", ":")).encode()
    blob += ("|%s|%.3f|%s|%s" % (CACHE_VERSION, float(t), glb_sha,
                                 render_sha)).encode()
    return hashlib.sha256(blob).hexdigest()[:24]


def render_cached(br, proj: Path, job: dict, items: list, cache: Path,
                  workers: int, use_cache: bool = True):
    cache.mkdir(parents=True, exist_ok=True)
    todo, hits = [], 0
    for item in items:
        out = Path(item["out"])
        out.parent.mkdir(parents=True, exist_ok=True)
        hit = cache / (cache_key(item["scene"], item["time"],
                                 item["glb_sha"], item["render_sha"]) + ".png")
        if use_cache and hit.is_file():
            shutil.copy2(hit, out)
            hits += 1
        else:
            todo.append((item, hit))
    t0 = now()
    if todo:
        shots = [{"out": it["out"], "time": round(float(it["time"]), 3),
                  "scene": it["scene"], "w": it["w"], "h": it["h"]}
                 for it, _hit in todo]
        rc = br.render(proj, job, shots, "", stills=True, workers=workers)
        if rc != 0:
            raise SystemExit("blender render failed rc=%d" % rc)
        for item, hit in todo:
            shutil.copy2(item["out"], hit)
    return {"wall_s": round(now() - t0, 2), "cache_hits": hits,
            "cache_misses": len(todo)}


def freeze_info(pg, br, profile_path) -> dict:
    glb = br.glb_identity()
    if not glb.get("sha256"):
        raise SystemExit("actor GLB not found by the renderer; cannot key cache")
    info = {
        "glb_path": str(glb["path"]), "glb_sha": glb["sha256"],
        "renderer_path": str(br.__file__), "renderer_sha": sha_file(br.__file__),
        "gate_path": str(pg.__file__), "gate_sha": sha_file(pg.__file__),
        "tolerance": [float(v) for v in pg.TWO_TIME_TOL],
        "thresholds": {k: float(v) for k, v in pg.thresholds().items()},
        "profile": str(profile_path) if profile_path else "",
    }
    if not profile_path:
        return info
    prof = load_json(profile_path, None)
    if not isinstance(prof, dict):
        raise SystemExit("cannot read profile: %s" % profile_path)
    for key in ("glb_sha", "renderer_sha"):
        want = str(prof.get(key) or "")
        if not want or want != info[key]:
            raise SystemExit("frozen %s drifted: %s != %s"
                             % (key, info[key], want or "<missing>"))
    want_tol = [float(v) for v in (prof.get("tolerance") or [])]
    if want_tol != info["tolerance"]:
        raise SystemExit("gate tolerance drifted: %s != %s"
                         % (info["tolerance"], want_tol))
    for key, want in (prof.get("thresholds") or {}).items():
        got = info["thresholds"].get(key)
        if got is None or abs(float(got) - float(want)) > 1e-9:
            raise SystemExit("threshold %s drifted: %s != %s" % (key, got, want))
    return info


def reference_targets(pg, proj: Path, times: dict):
    ref = pg.reference_video(proj)
    if not ref or not Path(ref).is_file():
        raise SystemExit("no reference video for %s" % proj)
    overlay = pg.overlay_mask(proj, ref)
    refs, boxes = [], []
    for tag in TAGS:
        t = float(times[tag])
        frame = pg.ref_frame(ref, t)
        if frame is None:
            raise SystemExit("cannot decode reference at %.3f s" % t)
        refs.append(frame)
        boxes.append(overlay.boxes(t, frame) if overlay.active() else [])
    return ref, refs, boxes


def score_candidate(pg, files: dict, ref: str, refs: list, boxes: list,
                    times: dict) -> dict:
    gen = []
    for tag in TAGS:
        im = pg.load_bgr(files[tag])
        if im is None:
            raise SystemExit("cannot read generated still " + files[tag])
        gen.append(im)
    desc = [pg.descriptor(im, box) for im, box in zip(gen, boxes)]
    two = pg.two_time_consistency(gen, refs, ref_boxes=boxes)
    ssim = [round(pg.compare(files[tag], ref, float(times[tag]))["ssim"], 4)
            for tag in TAGS]
    return {"hits": two["hits"], "score": round(two["score"], 3),
            "raw_score": float(two["score"]),
            "gen_desc": [[round(float(v), 4) for v in d] for d in desc],
            "deltas": two["detail"], "ssim": ssim}


def determinism(pg, br, proj: Path, job: dict, items: list, files: dict,
                boxes: list, workdir: Path, workers: int) -> dict:
    workdir.mkdir(parents=True, exist_ok=True)
    fresh = []
    for item in items:
        clone = dict(item)
        clone["out"] = str(workdir / "stills" / Path(item["out"]).name)
        fresh.append(clone)
    timing = render_cached(br, proj, job, fresh, workdir / "cache", workers,
                           use_cache=False)
    rows = {"candidate": items[0]["cand"], "render": timing,
            "desc_delta": 0.0, "ssim": [], "bytes_equal": True, "ok": True}
    for tag, item in zip(TAGS, fresh):
        a = pg.load_bgr(files[tag])
        b = pg.load_bgr(item["out"])
        if a is None or b is None:
            raise SystemExit("cannot read determinism pair for " + tag)
        da = pg.descriptor(a, boxes[TAGS.index(tag)])
        db = pg.descriptor(b, boxes[TAGS.index(tag)])
        delta = max(abs(float(x) - float(y)) for x, y in zip(da, db))
        rows["desc_delta"] = max(rows["desc_delta"], round(delta, 9))
        rows["ssim"].append(round(float(pg.ssim(a, b)), 6))
        if sha_file(files[tag]) != sha_file(item["out"]):
            rows["bytes_equal"] = False
    rows["desc_delta"] = round(rows["desc_delta"], 9)
    rows["ok"] = bool(rows["desc_delta"] <= 1e-6
                      and min(rows["ssim"] or [0.0]) >= 0.99999)
    return rows


def rank_rows(rows: list, threshold: float) -> list:
    for row in rows:
        deltas = row.get("deltas") or []
        if "raw_score" in row:
            raw = float(row["raw_score"])
        elif deltas:
            raw = float(row["hits"]) / float(len(deltas))
        else:
            raw = float(row["score"])
        row["pass"] = bool(raw >= float(threshold))
    ordered = sorted(rows, key=lambda r: (-int(r["hits"]), -sum(r["ssim"]),
                                          int(r["index"])))
    for pos, row in enumerate(ordered, 1):
        row["rank"] = pos
    return ordered


def previous_run(outdir: Path, input_sha: str):
    prev = load_json(outdir / "result.json", None)
    if not isinstance(prev, dict) or prev.get("input_sha") != input_sha:
        return None
    timing = prev.get("timing") or {}
    return {"total_s": timing.get("total_s"),
            "cache_hits": timing.get("cache_hits"),
            "cache_misses": timing.get("cache_misses")}


def write_report(path: Path, lines: list) -> None:
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    for line in lines:
        print(line)


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--shot", required=True)
    p.add_argument("--candidates", required=True)
    p.add_argument("--params", required=True)
    p.add_argument("--project", required=True)
    p.add_argument("--outdir", required=True)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--label", default="")
    p.add_argument("--profile", default="",
                   help="optional profile whose frozen shas/thresholds must match")
    p.add_argument("--glb", default="",
                   help="actor GLB for this run (sets BLENDER_SOLDIER_GLB)")
    p.add_argument("--scripts-dir", default=str(WORKTREE / "shorts" / "scripts"))
    p.add_argument("--verify", default="0",
                   help="candidate index to rerun for the determinism proof; -1 skips")
    return p.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    t_start = now()
    cmd = " ".join(sys.argv)
    outdir = inside_worktree(resolve(args.outdir))
    stills = outdir / "stills"
    cache = outdir / "cache"
    os.environ["TMPDIR"] = str(outdir / "tmp")
    (outdir / "tmp").mkdir(parents=True, exist_ok=True)
    stills.mkdir(parents=True, exist_ok=True)
    if args.glb:
        os.environ["BLENDER_SOLDIER_GLB"] = str(resolve(args.glb))

    pg, ss, br = import_pipeline(resolve(args.scripts_dir))
    proj = resolve(args.project)
    params_path = resolve(args.params)
    cands_path = resolve(args.candidates)
    cands = candidate_list(load_json(cands_path, None))
    if not cands:
        raise SystemExit("candidates file is empty: %s" % cands_path)
    verify = int(args.verify)
    if verify >= len(cands):
        raise SystemExit("--verify %d out of range (%d candidates)"
                         % (verify, len(cands)))

    frozen = freeze_info(pg, br, resolve(args.profile) if args.profile else None)
    input_sha = hashlib.sha256(
        (sha_file(cands_path) + sha_file(params_path) + str(args.shot)
         + frozen["glb_sha"] + frozen["renderer_sha"]).encode()).hexdigest()[:24]
    prev = previous_run(outdir, input_sha)

    job, _params, rows = build_job(ss, proj, params_path)
    by_tag = shot_rows(rows, args.shot)
    times = {tag: round(float(by_tag[tag]["time"]), 3) for tag in TAGS}
    base = shot_scene(job, args.shot)
    fmt = job.get("format") or {}
    w, h = int(fmt.get("width") or 720), int(fmt.get("height") or 1280)
    ref, refs, boxes = reference_targets(pg, proj, times)

    items, by_cand = [], {}
    for i, cand in enumerate(cands):
        scene = apply_candidate(base, cand)
        files = {}
        for tag in TAGS:
            out = stills / ("c%03d_%s.png" % (i, tag))
            files[tag] = str(out)
            items.append({"out": str(out), "time": times[tag], "scene": scene,
                          "w": w, "h": h, "glb_sha": frozen["glb_sha"],
                          "render_sha": frozen["renderer_sha"], "cand": i})
        by_cand[i] = files

    t_render = now()
    render = render_cached(br, proj, job, items, cache, args.workers)
    render_s = round(now() - t_render, 2)

    t_score = now()
    ranked = []
    for i, cand in enumerate(cands):
        row = score_candidate(pg, by_cand[i], ref, refs, boxes, times)
        row.update({"index": i,
                    "name": str(cand.get("$name") or "#%d" % i),
                    "override": {k: v for k, v in cand.items()
                                 if not str(k).startswith("$")}})
        ranked.append(row)
    threshold = float(frozen["thresholds"]["two_time"])
    ranked = rank_rows(ranked, threshold)
    score_s = round(now() - t_score, 2)

    det = None
    if verify >= 0:
        det = determinism(pg, br, proj, job,
                          [it for it in items if it["cand"] == verify],
                          by_cand[verify], boxes, outdir / "verify",
                          args.workers)

    passing = [r for r in ranked if r["pass"]]
    timing = {"total_s": round(now() - t_start, 2), "render_s": render_s,
              "score_s": score_s, "cache_hits": render["cache_hits"],
              "cache_misses": render["cache_misses"],
              "stills": len(items)}
    result = {
        "command": cmd, "shot": args.shot,
        "label": args.label or args.shot,
        "project": str(proj), "params": str(params_path),
        "candidates_file": str(cands_path), "input_sha": input_sha,
        "times": times, "freeze": frozen, "threshold": threshold,
        "reference": {"path": str(ref), "read_only": True},
        "timing": timing, "previous": prev, "determinism": det,
        "passing": len(passing), "ranked": ranked,
    }
    write_json(outdir / "result.json", result)

    best = ranked[0]
    det_line = "skipped"
    if det is not None:
        det_line = "#%d desc_delta=%.6f ssim=%s bytes_equal=%s %s" % (
            det["candidate"], det["desc_delta"],
            ",".join("%.4f" % v for v in det["ssim"]),
            "yes" if det["bytes_equal"] else "no",
            "ok" if det["ok"] else "FAIL")
    prev_line = ""
    if prev:
        prev_line = " (prev total %.2fs cache %s/%s)" % (
            float(prev.get("total_s") or 0.0), prev.get("cache_hits"),
            prev.get("cache_misses"))
    lines = [
        "SWEEP shot=%s label=%s candidates=%d workers=%d pass=%d/%d" % (
            args.shot, result["label"], len(cands), args.workers,
            len(passing), len(cands)),
        "GATE two_time best=%.3f (%d/6) threshold=%.3f rank1=%s" % (
            float(best["score"]), best["hits"], threshold, best["name"]),
        "TIMING total=%.2fs render=%.2fs cache hits=%d misses=%d%s" % (
            timing["total_s"], timing["render_s"], timing["cache_hits"],
            timing["cache_misses"], prev_line),
        "DET " + det_line,
        "FREEZE glb=%s renderer=%s tol=%s" % (
            frozen["glb_sha"][:12], frozen["renderer_sha"][:12],
            ",".join("%g" % v for v in frozen["tolerance"])),
        "ARTIFACTS %s (generated stills only; reference read-only)" % outdir,
        "CMD %s" % cmd,
    ]
    write_report(outdir / "REPORT.md", lines)
    return 0 if passing else 1


if __name__ == "__main__":
    sys.exit(main())
