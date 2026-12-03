#!/usr/bin/env python3
"""t82: per-shot camera/actor tracks solved from the reference motion.

The gate's instrument is reused unchanged: ``picture_gate.descriptor`` gives
(coverage, cx, cy) on gradient magnitude with the overlay mask excluded, and
start/mid/end are ``picture_gate``'s own t67 sample times.  Per shot the
reference deltas are the target; the generated deltas are matched by a numeric
Jacobian measured with real probe renders of that shot (not a hand-set table).

Model (t82 renderer keys, zero at the shot mid):
    camera  yaw [deg], pitch [deg], radius [fraction], lift [world units]
    actor   move [metres in set coords] applied to the hero soldier
A per-shot probe grid at the start and end times gives d(delta)/d(param);
a ridge-regularised least-squares solve picks the start and end keys for the
three targets (coverage, cx, cy) per interval.  Pass 1 = that solve.  Pass 2
re-solves with the measured residual and the same Jacobian, then stops.

Commands (run through /workspace/venv/bin/python):
    t82_shot_tracks.py targets  --project P --out tmp/t82
    t82_shot_tracks.py probes   --project P --out tmp/t82/probe0
    t82_shot_tracks.py solve    --probe tmp/t82/probe0/probes.json \\
                                --out tmp/t82/params_pass1.json
    t82_shot_tracks.py refine   --probe ... --measure ... --params ... \\
                                --out tmp/t82/params_pass2.json
    t82_shot_tracks.py samples  --project P --params ... --outdir D \\
                                --manifest M
    t82_shot_tracks.py measure  --project P --manifest M --ref ... \\
                                --targets ... --out report.json
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))

import numpy as np  # noqa: E402
import picture_gate as pg  # noqa: E402
import shot_samples as ss  # noqa: E402

TAGS = ("start", "mid", "end")
HERO = "blue"
# (name, epsilon, kind): one epsilon of each knob, per shot, per end.
BASIS = (
    ("yaw", 6.0, "cam"),
    ("pitch", 4.0, "cam"),
    ("rad", 0.08, "cam"),
    ("lift", 0.6, "cam"),
    ("ax", 0.8, "actor"),
    ("ay", 0.8, "actor"),
    ("az", 0.5, "actor"),
)
MAX_UNITS = 3.0
RIDGE = 0.05


def load(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def write(path, data):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=1, sort_keys=True))


def ref_path(proj):
    return str((load(Path(proj) / "reference.json", {}) or {}).get("source") or "")


def describe(im, boxes):
    return np.array(pg.descriptor(im, boxes), dtype=float)


def ref_desc(ref, t, overlay):
    im = pg.ref_frame(ref, t)
    boxes = overlay.boxes(t, im) if (overlay.active() and im is not None) else []
    return describe(im, boxes)


def gen_desc(path, ref, t, overlay):
    im = pg.load_bgr(path)
    if im is None:
        raise SystemExit("cannot read " + str(path))
    r = pg.ref_frame(ref, t)
    boxes = overlay.boxes(t, r) if (overlay.active() and r is not None) else []
    return describe(im, boxes)


# ---------------------------------------------------------------- targets
def cmd_targets(proj, out):
    job = ss.load_json(Path(proj) / "scene" / "blender.json")
    ref = ref_path(proj)
    overlay = pg.overlay_mask(proj, ref)
    rows = ss.gate_times(Path(proj), job, ref)
    by_shot = {}
    for row in rows:
        by_shot.setdefault(row["shot"], {})[row["tag"]] = row
    shots = {}
    for sid, tags in by_shot.items():
        t = {tag: float(tags[tag]["time"]) for tag in TAGS}
        d = {tag: ref_desc(ref, t[tag], overlay) for tag in TAGS}
        shots[sid] = {
            "times": {tag: round(t[tag], 3) for tag in TAGS},
            "window": tags["start"]["window"],
            "desc": {tag: [round(float(v), 4) for v in d[tag]] for tag in TAGS},
            "d01": [round(float(d["mid"][k] - d["start"][k]), 4) for k in range(3)],
            "d12": [round(float(d["end"][k] - d["mid"][k]), 4) for k in range(3)],
        }
    data = {"reference": ref, "metric": ["coverage", "cx", "cy"],
            "tolerance": list(pg.TWO_TIME_TOL),
            "overlay": overlay.summary(), "shots": shots}
    write(Path(out) / "ref_targets.json", data)
    print("TARGETS " + json.dumps({sid: {"d01": s["d01"], "d12": s["d12"]}
                                   for sid, s in shots.items()}))
    return data


# ----------------------------------------------------------------- probes
def keyed_scene(sc, end, name, value, u=(0.0, 0.5, 1.0)):
    """Scene copy with one keyed knob set at one end (start=0, end=1)."""
    sc = json.loads(json.dumps(sc))
    cam = sc.setdefault("camera", {})
    keys = cam.setdefault("keys", {"yaw": [0, 0, 0], "pitch": [0, 0, 0],
                                   "rad": [0, 0, 0], "lift": [0, 0, 0]})
    for k in ("yaw", "pitch", "rad", "lift"):
        keys.setdefault(k, [0, 0, 0])
    keys["u"] = [float(v) for v in u]
    states = sc.setdefault("actor_states", {})
    for aid in (HERO, "red"):
        st = states.setdefault(aid, {})
        st["keys"] = {"move": [[0, 0, 0], [0, 0, 0], [0, 0, 0]],
                      "u": [float(v) for v in u]}
    if name in ("yaw", "pitch", "rad", "lift"):
        keys[name][2 if end else 0] = float(value)
    else:
        move = states.setdefault(HERO, {}).setdefault(
            "keys", {"move": [[0, 0, 0], [0, 0, 0], [0, 0, 0]]})["move"]
        axis = {"ax": 0, "ay": 1, "az": 2}[name]
        move[2 if end else 0][axis] = float(value)
    return sc


def probe_rows(proj, outdir):
    job = ss.load_json(Path(proj) / "scene" / "blender.json")
    rows = ss.gate_times(Path(proj), job, ref_path(proj))
    by_shot = {}
    for row in rows:
        by_shot.setdefault(row["shot"], {})[row["tag"]] = row
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    shots, records = [], []
    base_rows = [tags[t] for t in TAGS for tags in by_shot.values()]
    for sid, tags in by_shot.items():
        u = ss.sample_u(sid, base_rows, tags["start"]["scene"])
        for tag in TAGS:
            sc = keyed_scene(tags[tag]["scene"], 0, "yaw", 0, u)
            name = "%s_%s_base" % (sid, tag)
            shots.append({"out": str(outdir / (name + ".png")),
                          "time": float(tags[tag]["time"]), "scene": sc,
                          "w": 720, "h": 1280})
            records.append({"shot": sid, "tag": tag, "probe": "base",
                            "eps": 0.0, "time": float(tags[tag]["time"])})
        for end, tag in ((0, "start"), (1, "end")):
            for name, eps, _kind in BASIS:
                sc = keyed_scene(tags[tag]["scene"], end, name, eps, u)
                pname = "%s_%s_%s" % (sid, tag, name)
                shots.append({"out": str(outdir / (pname + ".png")),
                              "time": float(tags[tag]["time"]), "scene": sc,
                              "w": 720, "h": 1280})
                records.append({"shot": sid, "tag": tag, "probe": name,
                                "eps": eps, "time": float(tags[tag]["time"])})
    return shots, records, job


def cmd_probes(proj, out):
    import blender_render
    out = Path(out)
    shots, records, job = probe_rows(proj, out)
    rc = blender_render.render(Path(proj), job, shots, "t82-probe",
                               stills=True, workers=0)
    if rc != 0:
        return rc
    write(out / "probes.json", {"dir": str(out), "records": records,
                                "basis": [[n, e, k] for n, e, k in BASIS]})
    print("STEP ok probes %d -> %s" % (len(shots), out))
    return 0


# ------------------------------------------------------------------ solve
def jacobian(probe_dir, records, shot, interval, ref, overlay):
    """d(delta)/d(param) in normalised units (one unit = one epsilon).

    The generated probes are measured with the same overlay boxes the gate
    excludes on the reference frame; using an unmasked descriptor here would
    put subtitle pixels in the Jacobian and invert signs.
    """
    tag = "start" if interval == "d01" else "end"
    sign = -1.0 if interval == "d01" else 1.0
    base = next(r for r in records
                if r["shot"] == shot and r["tag"] == tag and r["probe"] == "base")
    d0 = gen_desc(Path(probe_dir) / ("%s_%s_base.png" % (shot, tag)),
                  ref, base["time"], overlay)
    cols, eps = [], []
    for name, e, _kind in BASIS:
        rec = next(r for r in records if r["shot"] == shot and r["tag"] == tag
                   and r["probe"] == name)
        d1 = gen_desc(Path(probe_dir) / ("%s_%s_%s.png" % (shot, tag, name)),
                      ref, rec["time"], overlay)
        cols.append(sign * (d1 - d0))  # per one normalised unit (= one epsilon)
        eps.append(e)
    return np.array(cols).T, np.array(eps)  # J (3 x k) per normalised unit


def solve_interval(j, target, eps, x0=None):
    """Ridge LSQ in normalised units, bounded to +/- MAX_UNITS."""
    w = np.ones(3)
    a = j * w[:, None]
    b = np.array(target) * w
    lam = RIDGE * max(1e-9, float(np.trace(a.T @ a)) / max(1, a.shape[1]))
    x = np.linalg.solve(a.T @ a + lam * np.eye(a.shape[1]), a.T @ b)
    if x0 is not None:
        x = np.array(x0) + x
    x = np.clip(x, -MAX_UNITS, MAX_UNITS)
    return x


def params_from_x(x_start, x_end):
    cam = {"yaw": [0, 0, 0], "pitch": [0, 0, 0], "rad": [0, 0, 0],
           "lift": [0, 0, 0]}
    move = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    for i, (name, eps, kind) in enumerate(BASIS):
        v = x_start[i] * eps
        if kind == "cam":
            cam[name][0] = round(float(v), 4)
        else:
            move[0][{"ax": 0, "ay": 1, "az": 2}[name]] = round(float(v), 4)
        v = x_end[i] * eps
        if kind == "cam":
            cam[name][2] = round(float(v), 4)
        else:
            move[2][{"ax": 0, "ay": 1, "az": 2}[name]] = round(float(v), 4)
    for k in cam:
        cam[k][1] = 0.0
    return {"camera": cam, "actors": {HERO: move,
                                     "red": [[0, 0, 0], [0, 0, 0], [0, 0, 0]]}}


def cmd_solve(proj, probe, targets, out):
    probe = Path(probe)
    rec = load(probe / "probes.json")
    tg = load(targets)
    ref = ref_path(proj)
    overlay = pg.overlay_mask(Path(proj), ref)
    shots = {}
    for sid in sorted(tg["shots"]):
        xs, xe = [], []
        for interval, store in (("d01", xs), ("d12", xe)):
            j, eps = jacobian(probe, rec["records"], sid, interval, ref, overlay)
            x = solve_interval(j, tg["shots"][sid][interval], eps)
            store.extend(list(x))
            print("SOLVE %s %s x=%s" % (sid, interval,
                                        [round(v, 2) for v in x]))
        shots[sid] = params_from_x(xs, xe)
    data = {"pass": 1, "basis": [[n, e] for n, e, _k in BASIS],
            "shots": shots}
    write(out, data)
    print("STEP ok pass1 params " + str(out))
    return data


def cmd_refine(proj, probe, targets, params, measure, out):
    probe = Path(probe)
    rec = load(probe / "probes.json")
    tg = load(targets)
    ref = ref_path(proj)
    overlay = pg.overlay_mask(Path(proj), ref)
    p1 = load(params)
    meas = load(measure)
    shots = {}
    for sid in sorted(tg["shots"]):
        base = p1["shots"][sid]
        x_start, x_end = [], []
        # current normalised position
        for name, eps, kind in BASIS:
            if kind == "cam":
                x_start.append(base["camera"][name][0] / eps)
                x_end.append(base["camera"][name][2] / eps)
            else:
                axis = {"ax": 0, "ay": 1, "az": 2}[name]
                x_start.append(base["actors"][HERO][0][axis] / eps)
                x_end.append(base["actors"][HERO][2][axis] / eps)
        for interval, store in (("d01", x_start), ("d12", x_end)):
            j, eps = jacobian(probe, rec["records"], sid, interval, ref, overlay)
            got = meas["shots"][sid]["d_" + interval]
            resid = np.array(tg["shots"][sid][interval]) - np.array(got)
            # one Gauss-Newton step from the current point
            lam = 1e-6 * np.eye(j.shape[1])
            step = np.linalg.solve(j.T @ j + lam, j.T @ resid)
            store[:] = [float(v) for v in
                        np.clip(np.array(store) + step, -MAX_UNITS, MAX_UNITS)]
        shots[sid] = params_from_x(x_start, x_end)
    data = {"pass": 2, "basis": [[n, e] for n, e, _k in BASIS],
            "shots": shots}
    write(out, data)
    print("STEP ok pass2 params " + str(out))
    return data


# --------------------------------------------------------------- samples
def cmd_samples(proj, params, outdir, manifest):
    job = ss.load_json(Path(proj) / "scene" / "blender.json")
    rows = ss.gate_times(Path(proj), job, ref_path(proj))
    job = ss.apply_params(job, load(params) if params else None, rows)
    # Rebuild the rows so they carry the keyed scene copies (apply_params
    # returns a new job; the first rows still point at the unkeyed scenes).
    rows = ss.gate_times(Path(proj), job, ref_path(proj))
    rc = ss.render(Path(proj), job, rows, Path(outdir))
    if rc != 0:
        return rc
    ss.write_manifest(rows, Path(outdir), Path(manifest))
    print("STEP ok samples %d" % len(rows))
    return 0


def cmd_measure(proj, manifest, targets, out):
    ref = ref_path(proj)
    overlay = pg.overlay_mask(Path(proj), ref)
    tg = load(targets)
    man = load(manifest)
    entries = (man.get("samples") or []) if isinstance(man, dict) else man
    by_shot = {}
    for e in entries:
        by_shot.setdefault(e["shot"], {})[e["tag"]] = e
    shots, diag = {}, []
    for sid, tags in sorted(by_shot.items()):
        d = {tag: gen_desc(tags[tag]["still"], ref, float(tags[tag]["ref_t"]),
                           overlay) for tag in TAGS}
        d01 = [float(d["mid"][k] - d["start"][k]) for k in range(3)]
        d12 = [float(d["end"][k] - d["mid"][k]) for k in range(3)]
        refd = tg["shots"][sid]
        checks, detail = [], []
        for interval, got in (("d01", d01), ("d12", d12)):
            for k, name in enumerate(("coverage", "cx", "cy")):
                tol = pg.TWO_TIME_TOL[k]
                a, b = got[k], float(refd[interval][k])
                ok = ((abs(a) <= tol and abs(b) <= tol)
                      or (a > tol and b > tol) or (a < -tol and b < -tol))
                checks.append(bool(ok))
                detail.append({"interval": interval, "metric": name,
                               "gen": round(a, 4), "ref": round(b, 4),
                               "ok": bool(ok)})
        rows = []
        for tag in TAGS:
            c = pg.compare(tags[tag]["still"], ref, float(tags[tag]["ref_t"]))
            rows.append({"tag": tag, "ref_t": tags[tag]["ref_t"],
                         "ssim": c.get("ssim"), "edge": c.get("edge")})
        shots[sid] = {"score": sum(checks) / 6.0,
                      "hits": int(sum(checks)), "checks": 6,
                      "d_d01": [round(v, 4) for v in d01],
                      "d_d12": [round(v, 4) for v in d12],
                      "ref_d01": refd["d01"], "ref_d12": refd["d12"],
                      "detail": detail, "samples": rows}
        print("MEASURE %s score=%.3f (%d/6) d01=%s d12=%s"
              % (sid, shots[sid]["score"], shots[sid]["hits"],
                 shots[sid]["d_d01"], shots[sid]["d_d12"]))
    data = {"threshold": pg.T_TWO_TIME, "tolerance": list(pg.TWO_TIME_TOL),
            "passing": sorted(s for s, v in shots.items()
                              if v["score"] >= pg.T_TWO_TIME),
            "shots": shots}
    write(out, data)
    print("STEP ok measure %d/%d shots pass" %
          (len(data["passing"]), len(shots)))
    return data


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)

    def arg(name, default=None):
        if name in argv:
            i = argv.index(name)
            if i + 1 < len(argv):
                return argv[i + 1]
        return default

    cmd = argv[0] if argv else ""
    proj = arg("--project", ".")
    if cmd == "targets":
        cmd_targets(proj, arg("--out", "tmp/t82"))
    elif cmd == "probes":
        return cmd_probes(proj, arg("--out", "tmp/t82/probe"))
    elif cmd == "solve":
        cmd_solve(proj, arg("--probe"), arg("--targets"), arg("--out"))
    elif cmd == "refine":
        cmd_refine(proj, arg("--probe"), arg("--targets"), arg("--params"),
                   arg("--measure"), arg("--out"))
    elif cmd == "samples":
        return cmd_samples(proj, arg("--params"), arg("--outdir"),
                           arg("--manifest"))
    elif cmd == "measure":
        cmd_measure(proj, arg("--manifest"), arg("--targets"),
                    arg("--out"))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
