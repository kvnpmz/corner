#!/usr/bin/env python3
"""Deterministic, profile-driven tuning pass for generated-still pipelines.

The driver itself contains no video-specific constants. A JSON profile names
the solver modules, frozen checksums/thresholds, target table, project and
starting params. It runs:

    targets -> probes -> weighted solve -> pruned search -> samples -> gate

and prints at most six summary lines. It adds two things over a manual loop:

  * pruned search: rank candidate knobs with the probe Jacobian already on
    disk, then render only the top-k instead of the full ladder;
  * a worktree-local render cache keyed by (scene JSON, time, GLB sha,
    renderer sha), so repeated generated stills are reused.

It assumes the solver family exposes t82_shot_tracks / t83_shot_solve /
t84_shot_fix and the gate is picture_gate.py. Other renderers need their own
solver modules; the driver, profile and report format stay the same.

Usage:
    /workspace/venv/bin/python tools/video-pass/run_pass.py \
      --profile tools/video-pass/profiles/example-bunker.json \
      --work-root <worktree> --shots <ids> --top-k <n> \
      --outdir <worktree>/tmp/pass5
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import io
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np

TOOL_ROOT = Path(__file__).resolve().parent
PROFILE = {}
GLB_SHA = ""
RENDER_SHA = ""
TOL = ()
WEIGHTS = []
THRESHOLDS = {}
pg = ss = br = t82 = t83 = t84 = None

MODULES = ("picture_gate", "shot_samples", "blender_render",
           "t82_shot_tracks", "t83_shot_solve", "t84_shot_fix")


class BudgetExpired(RuntimeError):
    pass


def now() -> float:
    return time.monotonic()


def check_budget(deadline: float) -> None:
    if deadline and now() >= deadline:
        raise BudgetExpired("render budget exhausted; raise --budget-s")


def resolve(value: str) -> Path:
    p = Path(str(value)).expanduser()
    if p.is_absolute():
        return p.resolve()
    return (Path(PROFILE.get("work_root") or Path.cwd()).resolve() / p).resolve()


def load_profile(path: Path) -> dict:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    required = ("name", "glb_path", "glb_sha", "renderer_path",
                "renderer_sha", "thresholds", "tolerance", "solver_dir",
                "targets", "project", "params")
    missing = [k for k in required if k not in data]
    if missing:
        raise RuntimeError("profile missing: %s" % ", ".join(missing))
    th = data["thresholds"]
    if any(k not in th for k in ("ssim", "edge", "two_time")):
        raise RuntimeError("profile thresholds need ssim/edge/two_time")
    if len(data["tolerance"]) != 3:
        raise RuntimeError("profile tolerance needs 3 values")
    return data


def init_modules(profile: dict) -> None:
    """Import solver modules from the profile, never from this tool dir."""
    global pg, ss, br, t82, t83, t84
    solver = resolve(profile["solver_dir"])
    scripts = resolve(profile.get("scripts_dir") or solver.parent / "scripts")
    for mod in MODULES:
        sys.modules.pop(mod, None)
    for path in (str(scripts), str(solver)):
        if path in sys.path:
            sys.path.remove(path)
        sys.path.insert(0, path)
    import picture_gate as pg_mod
    import shot_samples as ss_mod
    import blender_render as br_mod
    import t82_shot_tracks as t82_mod
    import t83_shot_solve as t83_mod
    import t84_shot_fix as t84_mod
    pg, ss, br = pg_mod, ss_mod, br_mod
    t82, t83, t84 = t82_mod, t83_mod, t84_mod


def set_globals(profile: dict) -> None:
    global PROFILE, GLB_SHA, RENDER_SHA, TOL, WEIGHTS, THRESHOLDS
    PROFILE = profile
    GLB_SHA = str(profile["glb_sha"])
    RENDER_SHA = str(profile["renderer_sha"])
    TOL = tuple(float(x) for x in profile["tolerance"])
    WEIGHTS = [1.0 / x for x in TOL]
    THRESHOLDS = {k: float(v) for k, v in profile["thresholds"].items()}


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def freeze_guard() -> dict:
    """Fail closed before any render if a frozen profile value drifted."""
    th = pg.thresholds()
    if tuple(pg.TWO_TIME_TOL) != TOL:
        raise RuntimeError("gate tolerance changed: %s != %s"
                           % (pg.TWO_TIME_TOL, TOL))
    for key, want in THRESHOLDS.items():
        if abs(float(th.get(key, -1)) - want) > 1e-9:
            raise RuntimeError("threshold %s changed: %s != %s"
                               % (key, th.get(key), want))
    for path, expected, label in (
            (resolve(PROFILE["glb_path"]), GLB_SHA, "glb"),
            (resolve(PROFILE["renderer_path"]), RENDER_SHA, "renderer")):
        if not path.is_file():
            raise RuntimeError("missing frozen %s: %s" % (label, path))
        got = sha_file(path)
        if got != expected:
            raise RuntimeError("frozen %s sha changed: %s != %s"
                               % (label, got, expected))
    return {"profile": PROFILE["name"], "glb": GLB_SHA[:12],
            "renderer": RENDER_SHA[:12], "thresholds": THRESHOLDS,
            "tolerance": list(TOL)}


def capture(label: str, fn, *args, **kwargs):
    """Run one deterministic step, return its value, print one short line."""
    t0 = now()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        value = fn(*args, **kwargs)
    if isinstance(value, int) and value != 0:
        tail = " | ".join(buf.getvalue().splitlines()[-4:])
        raise RuntimeError("%s rc=%d: %s" % (label, value, tail[:300]))
    print("STEP ok %s %.1fs" % (label, now() - t0))
    return value


def cache_key(scene: dict, t: float) -> str:
    blob = json.dumps(scene, sort_keys=True, separators=(",", ":")).encode()
    blob += ("|%.3f|%s|%s" % (float(t), GLB_SHA, RENDER_SHA)).encode()
    return hashlib.sha256(blob).hexdigest()[:24]


def render_cached(proj: Path, job: dict, items: list, outdir: Path,
                  cache: Path, workers: int, label: str,
                  deadline: float) -> None:
    """Render only cache misses; cache holds generated stills, never references."""
    check_budget(deadline)
    outdir.mkdir(parents=True, exist_ok=True)
    cache.mkdir(parents=True, exist_ok=True)
    todo = []
    for item in items:
        out = Path(item["out"])
        out.parent.mkdir(parents=True, exist_ok=True)
        hit = cache / (cache_key(item["scene"], item["time"]) + ".png")
        if hit.is_file():
            shutil.copy2(hit, out)
        else:
            todo.append((item, hit))
    if not todo:
        print("STEP cache %s %d hits" % (label, len(items)))
        return
    check_budget(deadline)
    shots = [{"out": it["out"], "time": round(float(it["time"]), 3),
              "scene": it["scene"], "w": 720, "h": 1280}
             for it, _ in todo]
    rc = br.render(proj, job, shots, label, stills=True, workers=workers)
    if rc != 0:
        raise RuntimeError("%s render rc=%d" % (label, rc))
    for item, hit in todo:
        shutil.copy2(item["out"], hit)


def put_key(cam: dict, actors: dict, tag: str, name: str, value: float) -> None:
    _n, _eps, kind, axis = [k for k in t83.KNOBS if k[0] == name][0]
    ti = t83.TAGS.index(tag)
    if kind == "cam":
        cam[name][ti] = float(value)
    else:
        mv = actors.setdefault(kind, [[0, 0, 0], [0, 0, 0], [0, 0, 0]])
        mv[ti][axis] = float(value)


def rank_knobs(jac: dict, tag: str, base: np.ndarray, target: np.ndarray,
               ladder: list, top_k: int) -> list:
    """Rank knobs by predicted reduction of weighted descriptor distance."""
    scores = []
    d0 = t84.weighted_dist(base, target, WEIGHTS)
    for i, (name, eps, _kind, _axis) in enumerate(t83.KNOBS):
        col = np.asarray(jac[tag][:, i], dtype=float) * float(eps)
        best = 0.0
        for mult in ladder:
            for sign in (1.0, -1.0):
                cand = base + sign * float(mult) * col
                best = max(best, d0 - t84.weighted_dist(cand, target, WEIGHTS))
        scores.append((best, name))
    scores.sort(key=lambda x: (-x[0], x[1]))
    chosen = [n for gain, n in scores[:top_k] if gain > 0] if top_k > 0 else \
        [n for _gain, n in scores]
    return chosen or [n for _gain, n in scores[:max(1, top_k)]]


def pruned_search(proj: Path, params: dict, safe: dict, probe_dir: Path,
                  records: list, shots: list, outdir: Path, cache: Path,
                  ladder: list, top_k: int, rounds: int, workers: int,
                  deadline: float) -> dict:
    """The solver's measured ladder, rendering only the top-k ranked knobs."""
    ref = t83.ref_path(proj)
    overlay = t83.overlay_for(proj)
    report = {}
    out_params = json.loads(json.dumps(params or {}))
    for sid in shots:
        check_budget(deadline)
        job, u, cam, actors, by_tag = t84.shot_context(proj, out_params, sid)
        raw = safe["shots"][sid]
        st = raw["raw"]
        times = {tag: float(by_tag[tag]["time"]) for tag in t83.TAGS}
        sdir = outdir / sid
        base_items = [
            {"name": "base_" + tag, "time": times[tag],
             "out": str(sdir / ("base_" + tag + ".png")),
             "scene": t83.scene_with(by_tag[tag]["scene"], cam, actors, u)}
            for tag in t83.TAGS
        ]
        render_cached(proj, job, base_items, sdir, cache, workers,
                      "search-base", deadline)
        descs = {tag: t84.desc_of(sdir / ("base_" + tag + ".png"), ref,
                                  times[tag], overlay) for tag in t83.TAGS}
        tgt = {"start": descs["mid"] - np.array(st["d01"]),
               "end": descs["mid"] + np.array(st["d12"])}

        def dist(dd):
            return (t84.weighted_dist(dd["start"], tgt["start"], WEIGHTS)
                    + t84.weighted_dist(dd["end"], tgt["end"], WEIGHTS))

        def score(dd):
            d01 = dd["mid"] - dd["start"]
            d12 = dd["end"] - dd["mid"]
            return t84.hits_of(d01, d12, raw), -dist(dd)

        need = []
        for tag, iv in (("start", "d01"), ("end", "d12")):
            gen = descs[tag] - descs["mid"]
            if any(not t84.check_ok(float(gen[k]), float(st[iv][k]), k)
                   for k in range(3)):
                need.append(tag)
        _d0, jac = t83.local_jacobians(probe_dir, records, sid, ref, overlay)
        ranked = {tag: rank_knobs(jac, tag, descs[tag], tgt[tag], ladder, top_k)
                  for tag in need}
        best = score(descs)
        history = [{"round": 0, "hits": best[0], "need": need,
                    "knobs": ranked}]
        for rnd in range(1, rounds + 1):
            if not need or best[0] >= 6:
                break
            items, meta = [], []
            for tag in need:
                ti = t83.TAGS.index(tag)
                for name in ranked[tag]:
                    eps = [k[1] for k in t83.KNOBS if k[0] == name][0]
                    cur = t84.current_keys(cam, actors, ti, name)
                    for mult in ladder:
                        for sign in (1.0, -1.0):
                            val = cur + sign * float(mult) * float(eps)
                            if abs(val) > 4.0 * float(eps):
                                continue
                            nm = "%s_%s_%s%g" % (
                                tag, name, "p" if sign > 0 else "m", mult)
                            items.append({
                                "name": nm, "time": times[tag],
                                "out": str(sdir / (nm + ".png")),
                                "scene": t83.scene_with(
                                    by_tag[tag]["scene"], cam, actors, u,
                                    (ti, name, val)),
                            })
                            meta.append((tag, name, val, nm))
            if not items:
                break
            render_cached(proj, job, items, sdir, cache, workers,
                          "search-cand", deadline)
            picks = []
            for tag, name, val, nm in meta:
                dd = dict(descs)
                dd[tag] = t84.desc_of(sdir / (nm + ".png"), ref,
                                      times[tag], overlay)
                picks.append((score(dd), tag, name, val, nm, dd))
            picks.sort(key=lambda x: (x[0][0], x[0][1]), reverse=True)
            sc, tag, name, val, _nm, dd = picks[0]
            if sc[0] <= best[0] and sc[1] <= best[1] + 1e-9:
                history.append({"round": rnd, "gain": False,
                                "top": [[p[0][0], p[1], p[2]] for p in picks[:3]]})
                break
            put_key(cam, actors, tag, name, val)
            descs, best = dd, sc
            history.append({"round": rnd, "gain": True, "tag": tag,
                            "knob": name, "value": round(float(val), 4),
                            "hits": sc[0]})
        out_params.setdefault("shots", {})[sid] = {
            "camera": cam, "actors": actors}
        report[sid] = {"hits": best[0], "need": need, "knobs": ranked,
                       "history": history}
        print("SEARCH %s hits=%d/6 knobs=%s" % (sid, best[0], ranked))
    t82.write(outdir / "search_report.json",
              {"shots": report, "ladder": ladder, "top_k": top_k,
               "rounds": rounds})
    return out_params


def gate(proj: Path, manifest: Path, outdir: Path) -> dict:
    report = pg.gate_project(proj, manifest=str(manifest),
                             acceptance=pg.ACCEPTANCE_TWO_TIME)
    t82.write(outdir / "gate.json", report)
    return report


def write_report(path: Path, cmd: str, frozen: dict, passes: list) -> int:
    last = passes[-1]
    rows = last["report"]["two_time"]
    ordered = sorted(rows, key=lambda r: float(r.get("score") or 0))
    worst = ", ".join("%s %.3f" % (r["shot"], float(r["score"]))
                      for r in ordered[:4]) or "none"
    passing = [r["shot"] for r in rows
               if float(r.get("score") or 0) >= THRESHOLDS["two_time"]]
    rc = 0 if last["report"].get("ok") else 1
    lines = [
        "PASS profile=%s passes=%d shots=%d rc=%d blocker=%s" % (
            PROFILE["name"], len(passes), len(rows), rc,
            last.get("blocker") or "none"),
        "GATE two_time=%d/%d threshold=%.3f (ssim/edge diagnostics only)" % (
            len(passing), len(rows), THRESHOLDS["two_time"]),
        "WORST %s" % worst,
        "CMD %s" % cmd,
        "FREEZE glb=%s renderer=%s tol=%s" % (
            frozen["glb"], frozen["renderer"], frozen["tolerance"]),
        "ARTIFACTS %s (generated stills only, no reference frames copied)" % last["dir"],
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    for line in lines:
        print(line)
    return rc


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profile", required=True, help="JSON profile for this video/session")
    p.add_argument("--work-root", help="override profile.work_root (e.g. another task worktree)")
    p.add_argument("--project", help="override profile.project")
    p.add_argument("--params", help="override profile.params")
    p.add_argument("--targets", help="override profile.targets")
    p.add_argument("--shots", default="", help="comma-separated shot ids; default all")
    p.add_argument("--passes", type=int, default=1)
    p.add_argument("--rounds", type=int, default=2)
    p.add_argument("--ladder", default="1,2")
    p.add_argument("--top-k", type=int, default=3,
                   help="0 means the full solver ladder (no pruning)")
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--outdir", required=True)
    p.add_argument("--budget-s", type=int, default=None,
                   help="seconds; defaults to profile.budget_s or 1800")
    p.add_argument("--validate-profile", action="store_true",
                   help="check the profile and frozen files only; no render")
    return p.parse_args(argv)


def main(argv=None) -> int:
    a = parse_args(argv)
    cmd = " ".join(sys.argv)
    outdir = Path(a.outdir).resolve()
    profile = load_profile(Path(a.profile).resolve())
    if a.work_root:
        profile["work_root"] = str(Path(a.work_root).resolve())
    set_globals(profile)
    if a.validate_profile:
        init_modules(profile)  # read-only import; no renders, no AgentCraft calls
        frozen = freeze_guard()
        print("STEP ok profile %s glb=%s renderer=%s" % (
            frozen["profile"], frozen["glb"], frozen["renderer"]))
        return 0
    init_modules(profile)
    outdir.mkdir(parents=True, exist_ok=True)
    proj = resolve(a.project or profile["project"])
    budget_s = int(a.budget_s or profile.get("budget_s") or 1800)
    deadline = now() + max(1, budget_s)
    targets_p = resolve(a.targets or profile["targets"])
    passes = []
    blocker = None
    try:
        frozen = freeze_guard()
        targets = t82.load(str(targets_p)) or {}
        shots = [s.strip() for s in a.shots.split(",") if s.strip()] or \
            sorted(targets.get("shots") or {})
        if not shots:
            raise RuntimeError("no shots in target table")
        ladder = [float(x) for x in a.ladder.split(",") if x]
        params = str(resolve(a.params or profile["params"]))
        for pnum in range(1, int(a.passes) + 1):
            d = outdir / ("p%d" % pnum)
            d.mkdir(parents=True, exist_ok=True)
            safe = d / "safe_targets.json"
            capture("targets", t84.cmd_targets, str(targets_p), str(safe))
            probe = d / "probe"
            record = d / "probe_records.json"
            capture("probes", t83.cmd_probes, str(proj), params, str(probe),
                    str(record), int(a.workers), ",".join(shots))
            recs = t82.load(str(record), {}).get("records") or []
            solved = d / "params_solved.json"
            capture("solve", t84.cmd_solve, str(proj), str(probe),
                    str(record), str(safe), params, str(solved),
                    0.02, 3.0, 2.0, ",".join(shots))
            final = d / "params_final.json"
            out_params = pruned_search(
                proj, t82.load(str(solved), {}) or {},
                t82.load(str(safe), {}), probe, recs, shots, d,
                d / "cache", ladder, int(a.top_k), int(a.rounds),
                int(a.workers), deadline)
            t82.write(final, out_params)
            samples = d / "samples"
            manifest = d / "manifest.json"
            capture("samples", t83.cmd_samples, str(proj), str(final),
                    str(samples), str(manifest), ",".join(shots),
                    int(a.workers))
            report = gate(proj, manifest, d)
            passes.append({"dir": str(d), "report": report})
            rc = 0 if report.get("ok") else 1
            print("GATE p%d rc=%d two_time=%d/%d" % (
                pnum, rc,
                sum(1 for r in report["two_time"]
                    if float(r.get("score") or 0) >= THRESHOLDS["two_time"]),
                len(report["two_time"])))
            params = str(final)
            if not rc:
                break
    except BudgetExpired as exc:
        blocker = str(exc)
    except Exception as exc:  # keep the compact report even on a hard failure
        blocker = "%s: %s" % (type(exc).__name__, exc)
    if not passes:
        print("STEP fail run_pass %s" % (blocker or "no pass completed"))
        return 1
    passes[-1]["blocker"] = blocker
    return write_report(outdir / "REPORT.md", cmd, frozen, passes)


if __name__ == "__main__":
    sys.exit(main())
